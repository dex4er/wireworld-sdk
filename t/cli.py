import contextlib
import io

from Pyjo.File import curfile, tempdir
from Pyjo.Test import *

from wireworld import Entity, load_element
from wireworld.cli import main
from wireworld.library import Xor

XOR = curfile().dirname().sibling("src", "wireworld", "library", "xor.yaml")
xor = Entity(Xor).element.variants[0]


def run(*args):
    output = io.StringIO()
    with contextlib.redirect_stdout(output), contextlib.redirect_stderr(output):
        code = main([str(arg) for arg in args])
    return code, output.getvalue()


with subtest("check"):
    code, output = run("check", XOR)
    is_ok(code, 0, "exit code")
    like_ok(output, r"ok    Xor variant 0 \(python\)", "result")

with subtest("export and import"), tempdir() as directory:
    code, _ = run("export", XOR, "-o", directory, "--orientations")
    is_ok(code, 0, "exit code of export")
    is_ok(len(directory.list()), 8, "all orientations")

    target = directory.child("xor.yaml")
    command = ["import", directory.child("Xor-r0.rle"), "--name", "Xor", "-o", target]
    command += ["--in", "A=1,0", "--in", "B=1,4", "--out", "Y=5,2"]
    code, output = run(*command)
    is_ok(code, 0, "exit code of import")
    like_ok(output, r"A=1 B=0  ->  Y=1", "truth table")
    imported = load_element(target).variants[0]
    ok((imported.cells, imported.ports) == (xor.cells, xor.ports), "same shape")
    is_ok((imported.delay, imported.period), (xor.delay, xor.period), "same timing")
    is_ok(run(*command)[0], 1, "a definition is never overwritten")

with subtest("usage"):
    code, output = run("--help")
    is_ok(code, 0, "exit code of --help")
    like_ok(output, r"^Usage: wireworld COMMAND", "usage")
    for args in ([], ["nope"], ["check"], ["check", XOR, "--nope"], ["import", "a", "b"]):
        code, output = run(*args)
        is_ok(code, 2, f"exit code of {args}")
        like_ok(output, r"Usage: wireworld", f"usage of {args}")
    like_ok(run("check", XOR, "--engine", "x")[1], r"invalid for option engine", "choices")
    is_ok(run("check", "nope.yaml")[0], 1, "exit code of a missing file")

done_testing()
