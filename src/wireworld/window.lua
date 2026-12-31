-- Runs in the window of Golly: takes the commands of Window in golly.py, and shows what they do.

local g = golly()
-- All of them are filled in when a copy of this file is made.
local directory = [[DIRECTORY]]
local pattern = [[PATTERN]]
local speed = tonumber([[START]])

-- Generations from one picture to the next one, and milliseconds to wait between them. Signals are mostly 4 or 6 apart, so with other steps
-- they would seem to stand still or to go backwards. With one more than a multiple of 12 they seem to go on by a single cell.
local SPEEDS = {
    { 1, 400 }, { 1, 150 }, { 1, 50 }, { 1, 0 }, { 2, 0 }, { 13, 50 }, { 13, 0 }, { 25, 0 }, { 49, 0 }, { 97, 0 },
}
local paused = false
-- Milliseconds without a word after which the other side would take Golly for dead.
local PATIENCE = 2000
-- Milliseconds without a command after which the world stands still. Between the steps of a row there are only a few.
local IDLE = 100

local commands = io.open(directory .. "/commands", "r")
local answers = io.open(directory .. "/answers", "a")
local spoken = g.millisecs()

local function answer(text)
    answers:write(text, "\n")
    answers:flush()
    spoken = g.millisecs()
end

-- Generations since the last picture, and when it was drawn.
local unseen = 0
local drawn = 0

local function look()
    g.update()
    unseen = 0
    drawn = g.millisecs()
end

local function tell()
    local state = paused and "Paused" or "Speed " .. speed .. " of " .. #SPEEDS
    g.show(state .. ".  Keys: + faster, - slower, space to pause and to go on, Esc to stop")
end

-- The keys for the speed are taken here, as they are for the clock of Golly, which does not run. All others are handed over, or one could
-- not zoom and scroll while the script runs.
local function listen()
    local event = g.getevent()
    local key, with = event:match("^key (%S+) (%S+)$")
    if with ~= "none" and with ~= "shift" then key = nil end
    if key == "+" or key == "=" then
        speed = math.min(speed + 1, #SPEEDS)
        tell()
    elseif key == "-" or key == "_" then
        speed = math.max(speed - 1, 1)
        tell()
    elseif key == "space" then
        paused = not paused
        tell()
    else
        g.doevent(event)
    end
    if g.millisecs() - spoken >= PATIENCE then answer("alive") end
end

-- The other side may give up in the middle of a step, which takes for ever in a pause.
local function given_up()
    local place = commands:seek()
    local rest = commands:read("a")
    commands:seek("set", place)
    return ("\n" .. rest):find("\nquit\n", 1, true) ~= nil
end

-- Waits until it is time for the next picture. False when nobody waits for it any more.
local function wait()
    listen()
    while paused or g.millisecs() - drawn < SPEEDS[speed][2] do
        if given_up() then return false end
        g.sleep(10)
        listen()
    end
    return true
end

local function run()
    g.open(directory .. "/" .. pattern)
    g.fit()
    tell()
    look()
    answer("ready " .. g.getrule())

    local states = {}
    local line = ""
    local heard = g.millisecs()
    while true do
        line = line .. (commands:read("L") or "")
        -- A command may be read before all of it is written.
        if line:sub(-1) == "\n" then
            local verb, x, y = line:match("^(%a+) ?(%S*) ?(%S*)")
            line = ""
            heard = g.millisecs()
            if verb == "step" then
                local left = tonumber(x)
                while left > 0 do
                    -- The commands stop where a signal comes or goes, but the pictures keep their pace.
                    local some = math.min(left, math.max(SPEEDS[speed][1] - unseen, 1))
                    g.run(some)
                    left = left - some
                    unseen = unseen + some
                    if unseen >= SPEEDS[speed][1] then
                        look()
                        if not wait() then return end
                    end
                end
            elseif verb == "set" then
                g.setcell(tonumber(x), tonumber(y), 1)
            elseif verb == "get" then
                states[#states + 1] = g.getcell(tonumber(x), tonumber(y))
            elseif verb == "end" then
                answer("states " .. table.concat(states, " "))
                states = {}
            elseif verb == "quit" then
                return
            end
        else
            -- At the end of the file: this lets the next read find what has been added since.
            commands:seek("cur", 0)
            -- The picture that stays has to be the one of this moment.
            if unseen > 0 and g.millisecs() - heard >= IDLE then look() end
            listen()
            g.sleep(1)
        end
    end
end

-- The key Esc stops a script with an error, and so does closing the window.
local fine, problem = pcall(run)
answer("closed " .. (fine and "" or tostring(problem):gsub("%s+", " ")))
if not fine then error(problem, 0) end
