-- Runs in the window of Golly: takes the commands of Window in golly.py, and shows what they do.

local g = golly()
-- Both are filled in when a copy of this file is made.
local directory = [[DIRECTORY]]
local pattern = [[PATTERN]]

-- Generations from one picture to the next one. Signals are mostly 4 or 6 apart, so with more they would seem to stand still.
local STEP = 2
-- Seconds without a word after which the other side would take Golly for dead.
local PATIENCE = 2

local commands = io.open(directory .. "/commands", "r")
local answers = io.open(directory .. "/answers", "a")
local spoken = os.time()

local function answer(text)
    answers:write(text, "\n")
    answers:flush()
    spoken = os.time()
end

-- Generations since the last picture.
local unseen = 0

local function look()
    g.update()
    unseen = 0
end

local function listen()
    -- Zooming and scrolling work while the script runs only when it hands them over.
    g.doevent(g.getevent())
    if os.time() - spoken >= PATIENCE then answer("alive") end
end

local function run()
    g.open(directory .. "/" .. pattern)
    g.fit()
    look()
    answer("ready " .. g.getrule())

    local states = {}
    local line = ""
    while true do
        line = line .. (commands:read("L") or "")
        -- A command may be read before all of it is written.
        if line:sub(-1) == "\n" then
            local verb, x, y = line:match("^(%a+) ?(%S*) ?(%S*)")
            line = ""
            if verb == "step" then
                local left = tonumber(x)
                while left > 0 do
                    -- The commands stop where a signal comes or goes, but the pictures keep their pace.
                    local some = math.min(left, STEP - unseen)
                    g.run(some)
                    left = left - some
                    unseen = unseen + some
                    if unseen >= STEP then
                        look()
                        listen()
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
            listen()
            g.sleep(1)
        end
    end
end

-- The key Esc stops a script with an error, and so does closing the window.
local fine, problem = pcall(run)
answer("closed " .. (fine and "" or tostring(problem):gsub("%s+", " ")))
if not fine then error(problem, 0) end
