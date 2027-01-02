import json
import shutil
import subprocess

from Pyjo.File import curfile, tempdir
from Pyjo.Test import *

from wirematrix.golly import Window

WINDOW = curfile().dirname().sibling('src', 'wirematrix', 'window.lua')

# What the script needs of Golly, with a clock of its own: a picture takes 16 milliseconds, and nothing else but sleep takes any. A cell has
# the generation in it, so an answer tells when it was read.
GOLLY = """
local now, generation = 0, 0
local events, later = {EVENTS}, {LATER}
local g = {}
function golly() return g end
function g.open() end
function g.fit() end
function g.getrule() return "WireWorld" end
function g.millisecs() return now end
function g.show(text) print("message", now, text) end
function g.run(some) generation = generation + some end
function g.setcell() end
function g.getcell() return generation end
function g.update() print("picture", now, generation) now = now + 16 end
function g.getevent()
    if events[1] and events[1][1] <= now then return table.remove(events, 1)[2] end
    return ""
end
function g.doevent(event) if event ~= "" then print("event", now, event) end end
local idle = 0
local function command(text)
    local file = io.open("DIRECTORY/commands", "a")
    file:write(text)
    file:close()
end
function g.sleep(some)
    now = now + some
    assert(now < 1000000, "it goes on for ever")
    if later[1] then
        if later[1][1] <= now then command(table.remove(later, 1)[2]) end
    elseif some == 1 then
        -- There is nothing more to do, so the other side says goodbye.
        idle = idle + 1
        if idle == 200 then command("quit\\n") end
    end
end
"""


class Watched:
    """What the script does with these commands and keys, each with its time in milliseconds."""

    def __init__(
        self, commands: str, keys: list[tuple[int, str]], later: list[tuple[int, str]] | None = None, speed: int = 5
    ) -> None:
        def table(items: list[tuple[int, str]]) -> str:
            return ''.join(f'{{{time}, {json.dumps(text)}}},' for time, text in items)

        with tempdir() as directory:
            directory.child('commands').spew(commands, 'UTF-8')
            golly = GOLLY.replace('{EVENTS}', f'{{{table(keys)}}}').replace('{LATER}', f'{{{table(later or [])}}}')
            script = directory.child('script.lua')
            script.spew(
                (golly + (WINDOW.slurp('UTF-8') or ''))
                .replace('DIRECTORY', str(directory))
                .replace('START', str(speed)),
                'UTF-8',
            )
            done = subprocess.run(['lua', str(script)], capture_output=True, text=True, check=False)
            self.errors = done.stderr
            self.answers = (directory.child('answers').slurp('UTF-8') or '').splitlines()
        lines = [line.split('\t') for line in done.stdout.splitlines()]
        self.pictures = [(float(time), int(what)) for kind, time, what in lines if kind == 'picture']
        self.messages = [what for kind, _, what in lines if kind == 'message']
        self.events = [what for kind, _, what in lines if kind == 'event']

    def steps(self) -> list[int]:
        """Generations between the pictures."""
        return [b - a for (_, a), (_, b) in zip(self.pictures, self.pictures[1:], strict=False)]

    def states(self) -> list[str]:
        return [answer for answer in self.answers if answer.startswith('states')]


if not shutil.which('lua'):
    plan(skip_all='no lua')

# A signal comes in the generation 5 already, and is read in 1000.
COMMANDS = 'step 5\nset 0 0\nend\nstep 995\nget 0 0\nend\n'
ANSWERS = ['states ', 'states 1000']

with subtest('The usual speed'):
    watched = Watched(COMMANDS, [])
    is_ok(watched.errors, '', 'no errors')
    is_deeply_ok(
        watched.answers[0 :: len(watched.answers) - 1], ['ready WireWorld', 'closed '], 'from the start to the end'
    )
    ok('alive' in watched.answers, 'a sign of life on the way')
    is_deeply_ok(watched.states(), ANSWERS, 'the answers')
    is_deeply_ok(set(watched.steps()), {2}, 'each second generation')

with subtest('Faster and slower'):
    for key, times, step, pause in (
        ('+ none', 1, 13, 50),
        ('= none', 2, 13, 0),
        ('+ shift', 3, 25, 0),
        ('+ none', 4, 49, 0),
        ('+ none', 9, 97, 0),
        ('- none', 1, 1, 0),
        ('_ shift', 2, 1, 50),
        ('- none', 3, 1, 150),
        ('- none', 9, 1, 400),
    ):
        watched = Watched(COMMANDS.replace('995', '495'), [(0, f'key {key}')] * times)
        is_deeply_ok(watched.states(), ['states ', 'states 500'], f'{key}, {times} times: the same answers')
        is_ok(watched.steps()[-3], step, 'generations')
        (before, _), (after, _) = watched.pictures[-4:-2]
        ok(16 + pause <= after - before <= 26 + pause, 'time')
        is_deeply_ok(watched.events, [], 'Golly does not get the key')
        ok(
            max(b - a for (a, _), (b, _) in zip(watched.pictures, watched.pictures[1:], strict=False)) < 430,
            'no long break',
        )

with subtest('Back again'):
    watched = Watched(COMMANDS, [(0, 'key + none')] * 5 + [(100, 'key - none')] * 5)
    is_deeply_ok(watched.states(), ANSWERS, 'the answers')
    is_ok(watched.steps()[-3], 2, 'the usual speed')

with subtest('Another speed at the start'):
    for speed, step in ((1, 1), (8, 25), (Window.SPEEDS, 97)):
        watched = Watched(COMMANDS.replace('995', '495'), [], speed=speed)
        is_deeply_ok(watched.states(), ['states ', 'states 500'], f'{speed}: the answers')
        is_ok(watched.steps()[-3], step, 'generations')
        like_ok(watched.messages[0], f'^Speed {speed} of {Window.SPEEDS}\\.', 'what Golly tells')

with subtest('A pause'):
    watched = Watched(COMMANDS, [(1000, 'key space none'), (9000, 'key space none')])
    is_deeply_ok(watched.states(), ANSWERS, 'the answers')
    ok(not [time for time, _ in watched.pictures if 1100 < time < 9000], 'nothing moves')
    ok(watched.answers.count('alive') >= 5, 'but it is alive')
    # In the middle of it the other side gives up.
    watched = Watched('step 1000\nget 0 0\nend\n', [(1000, 'key space none')], [(5000, 'quit\n')])
    is_deeply_ok(watched.states(), [], 'no answer any more')
    is_ok(watched.answers[-1], 'closed ', 'the end in a pause')

with subtest('Between two lines'):
    # The next one comes after a second.
    watched = Watched('step 100\nend\n', [(0, 'key + none')] * 9, [(1000, 'step 50\nget 0 0\nend\n')])
    is_deeply_ok(watched.states(), ['states ', 'states 150'], 'the answers')
    is_ok(
        [generation for time, generation in watched.pictures if time < 1000][-1],
        100,
        'the picture is the one of the moment',
    )

with subtest('Other keys'):
    others = ['key g none', 'zoomin 10 20', 'key = cmd', 'key space ctrl', 'kup space']
    is_deeply_ok(Watched(COMMANDS, [(50, other) for other in others]).events, others, 'Golly gets them')

done_testing()
