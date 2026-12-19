-- Headless Mesen. Send controller input only. No save states or memory pokes.
-- CPU hooks refer to FD2FSMB v2.48 NP, WRAM offsets are relative to $7E:0000.
local out = assert(os.getenv("FD2_OUT")) .. "/"
local phase = assert(os.getenv("FD2_PHASE"))
local english = os.getenv("FD2_PILOT") == "1"
local trace = assert(io.open(out .. "trace.tsv", "w"))
local frame, stopped = 0, false
local function log(kind, value)
  trace:write(frame, "\t", kind, "\t", tostring(value), "\n")
  trace:flush()
end
local function write(name, data)
  local file = assert(io.open(out .. name, "wb"))
  assert(file:write(data))
  assert(file:close())
end
local function fail(message)
  if stopped then return end
  stopped = true
  log("FAIL", message)
  write("failure.png", emu.takeScreenshot())
  emu.stop(1)
end
local function ram(addr) return emu.read(addr, emu.memType.snesWorkRam) end
local function word(addr) return ram(addr) + ram(addr + 1) * 256 end
local function hook(pc, callback)
  emu.addMemoryCallback(callback, emu.callbackType.exec, pc, pc,
                        emu.cpuType.snes, emu.memType.snesMemory)
end

-- Adapted from mesen_textid_trace, mesen_message_trace and mesen_overflow_watch.
local id, sawSeed
hook(0xC60086, function() sawSeed = true end)
hook(0xC4B94F, function() log("text", word(0)) end)
hook(0xC62525, function() log("message", word(0)) end)
hook(0xC62B7E, function() log("dialogue", word(0)) end)
hook(0xC5CC1E, function() log("area", ram(0xD5F9)) end)
hook(0xC4A6E9, function() log("command", ram(0)) end)
hook(0xC4B999, function() id = word(0) end)
-- After STY $D8, $D6..$D8 contain the resolved text pointer.
hook(0xC4B9BA, function()
  if id then log("lookup", string.format("%d %02X:%04X", id, ram(0xD8), word(0xD6))) end
end)
hook(0xC5E928, function() fail("line overflow near text " .. tostring(id)) end)
hook(0xC5E95B, function() fail("page overflow near text " .. tostring(id)) end)

local inputs, shots = {}, {}
local function press(start, key, duration)
  for i = start, start + (duration or 4) - 1 do inputs[i] = key end
end
local function shot(at, name, x, y, width, height)
  shots[at] = {name, x, y, width, height}
end
-- Use the native 256 x 239 buffer, including overscan. Isolate bright
-- lettering inside each window from the scrolling or animated backdrop.
local function capture(info)
  local name, x, y, w, h = table.unpack(info)
  log("screen", name)
  write(name .. ".png", emu.takeScreenshot())
  local screen = emu.getScreenBuffer()
  if #screen ~= 256 * 239 then return fail("unexpected screen dimensions") end
  local mask = {}
  for row = y, y + h - 1 do
    for col = x, x + w - 1 do
      local p = screen[1 + row * 256 + col]
      local r, g, b = (p >> 16) & 255, (p >> 8) & 255, p & 255
      local bright = math.min(r,g,b) >= 175
      if name == "bestiary" and math.min(r,g) >= 175 and b < 100 then
        mask[#mask + 1] = "2" -- yellow names
      else
        mask[#mask + 1] = bright and "1" or "0"
      end
    end
  end
  write(name .. ".mask", table.concat(mask))
end

local last
press(410, "start")
press(510, "a")
press(730, "a")
press(850, "a")
if phase == "new" then
  shot(680, "diary", 24, 45, 102, 82)
  shot(810, "new_game", 122, 45, 78, 34)
  shot(905, "name_entry", 20, 71, 216, 136)
  if english then
    -- Enter ACE using the first row, then wrap from the top row to Done.
    press(915, "down")
    press(932, "a")
    press(953, "right")
    press(966, "right")
    press(980, "a")
    press(1000, "right")
    press(1013, "right")
    press(1026, "a")
    press(1050, "up")
    press(1065, "left")
    press(1080, "left")
    shot(1095, "typed_name", 72, 45, 110, 18)
    press(1100, "a")
  else
    press(940, "left") -- wrap to Done, keep the default name
    press(1000, "a")
  end
  if not english then press(1080, "a") end
  press(1200, "a")
  press(1300, "a")
  shot(1360, "village_title", 60, 67, 129, 30)
  press(1560, "x")
  shot(1610, "village_menu", 25, 45, 32, 52)
  press(1660, "a")
  shot(1710, "empty_inventory", 46, 108, 155, 19)
  press(1740, "a")
  press(1850, "b")
  press(1920, "right")
  press(1980, "up")
  press(2040, "a")
  shot(2140, "sign", 16, 182, 224, 33)
  press(2180, "a")
  press(2240, "left")
  press(2320, "road", 490)
  press(2880, "a")
  shot(2990, "villager", 15, 150, 225, 54)
  press(3010, "a")
  shot(3100, "answer", 15, 150, 225, 54)
  press(3140, "a")
  press(3210, "swap", 30)
  press(3290, "right", 30)
  shot(3380, "exit", 28, 46, 47, 34)
  press(3410, "a")
  if english then shot(3530, "floor_title", 20, 65, 225, 35)
  else shot(3530, "floor_title", 38, 67, 178, 30) end
  shot(3860, "floor", 20, 14, 221, 23)
  press(3960, "x")
  shot(4000, "dungeon_menu", 25, 45, 66, 35)
  press(4010, "right")
  press(4040, "down")
  press(4080, "a")
  press(4160, "up")
  shot(4200, "other", 35, 46, 189, 85)
  press(4230, "a")
  shot(4450, "suspended", 15, 182, 225, 28)
  last = 4460
elseif phase == "resume" then
  shot(950, "saved_diary", 24, 45, 106, 162)
  press(1000, "a")
  shot(1120, "save_details", 38, 62, 195, 81) -- exclude the playtime counter
  press(1170, "a")
  shot(1270, "continue", 60, 119, 178, 50)
  press(1340, "a")
  shot(1570, "restored", 20, 14, 221, 23)
  press(1640, "x")
  shot(1740, "restored_menu", 25, 45, 66, 35)
  last = 1750
  if english then
    press(1770, "b")
    press(1840, "up")
    shot(1910, "scroll", 15, 182, 225, 27)
    press(2200, "up")
    press(2280, "right")
    shot(2360, "pickup", 15, 182, 225, 27)
    press(2440, "x")
    press(2500, "a")
    shot(2570, "bag", 31, 45, 150, 50)
    press(2600, "b")
    press(2680, "right")
    press(2720, "down")
    press(2760, "a")
    shot(2820, "submenu", 35, 46, 189, 85)
    press(2850, "down")
    press(2890, "down")
    press(2940, "a")
    shot(3080, "bestiary", 25, 46, 209, 161)
    last = 3090
  end
else error("unexpected phase") end

emu.addEventCallback(function()
  local key = inputs[frame]
  if not key then return end
  if key == "road" then
    -- Follow the north bridge to row 18, then the road to the east gate.
    key = ram(0x85DC) > 18 and "up" or "right"
  end
  emu.setInput(key == "swap" and {b=true, right=true} or {[key]=true}, 0)
end, emu.eventType.inputPolled)

emu.addEventCallback(function()
  if stopped then return end
  frame = frame + 1
  if frame == 1 then
    local bytes = ""
    for addr = 0xB36000, 0xB36005 do
      bytes = bytes .. string.format("%02x", emu.read(addr, emu.memType.snesMemory, false))
    end
    if bytes ~= os.getenv("FD2_SAMPLE") then return fail("incorrect initial SRAM") end
  end
  if shots[frame] then capture(shots[frame]) end
  if (phase == "new" and frame == 3860) or (phase == "resume" and frame == 1570) then
    -- Area, floor, X/Y, HP, hunger, 20 item amounts and the floor tile types.
    local state = {ram(0xD5F9), ram(0xD5F2), ram(0x85C8), ram(0x85DC),
                   ram(0x8604), word(0x8943)}
    log("player", table.concat(state, " "))
    if state[1] ~= 9 or state[2] ~= 1 or state[5] == 0 then return fail("expected live dungeon 1F") end
    local bytes = {}
    for i = 0, 19 do bytes[#bytes+1] = string.char(ram(0x894F+i)) end
    for i = 0, 2687 do bytes[#bytes+1] = string.char(ram(0xA95F+i)) end
    write("floor.bin", table.concat(bytes))
  end
  if frame == last then
    if not sawSeed then return fail("missing seed return") end
    log("done", phase)
    trace:close()
    emu.stop(0)
  end
end, emu.eventType.endFrame)
