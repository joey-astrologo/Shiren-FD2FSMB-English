-- Headless Mesen. Controller replays and explicitly marked item, name
-- and equipment fixtures use isolated copies of test saves.
-- CPU hooks refer to FD2FSMB v2.48 NP, WRAM offsets are relative to $7E:0000.
local out = assert(os.getenv("FD2_OUT")) .. "/"
local phase = assert(os.getenv("FD2_PHASE"))
local scenario = os.getenv("FD2_FUSION") or os.getenv("FD2_ABILITIES")
                 or os.getenv("FD2_TRAPS") or os.getenv("FD2_JOKES")
                 or os.getenv("FD2_RECORDS") or os.getenv("FD2_RESULTS")
                 or os.getenv("FD2_KRON")
local potRun = phase == "take_out" or phase == "storage" or phase == "send_pot" or phase == "keep_pot"
local shopRun = phase == "shop" or phase == "shop_return"
local trade = phase == "retrieve_pot" or phase == "alias" or phase == "alias_resume" or shopRun or phase == "warehouse"
local english = os.getenv("FD2_PILOT") == "1"
local extended = os.getenv("FD2_NAMES") == "1"
local menu = os.getenv("FD2_MENU")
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
if os.getenv("FD2_GLYPHS") then
  dofile(os.getenv("FD2_GLYPHS"))(hook, out, function() return frame end)
end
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
local function shot(at, name, x, y, width, height, scrollHeight)
  shots[at] = {name, x, y, width, height, scrollHeight}
end
-- Use the native 256 x 239 buffer, including overscan. Isolate bright
-- lettering inside each window from the scrolling or animated backdrop.
local function capture(info)
  local name, x, y, w, h, scrollHeight = table.unpack(info)
  log("screen", name)
  write(name .. ".png", emu.takeScreenshot())
  local screen = emu.getScreenBuffer()
  local scale = (phase == "prologue" and #screen == 512*478) and 2 or 1
  if #screen ~= 256*239*scale*scale then return fail("unexpected screen dimensions") end
  if name == "map" then
    -- Light reveals a large blue room well above the starting position.
    local blue = 0
    for row = y, y + h - 1 do
      for col = x, x + w - 1 do
        local p = screen[1 + row * 256 + col]
        local r, g, b = (p >> 16) & 255, (p >> 8) & 255, p & 255
        if b > g and g > r and b-r >= 24 then blue = blue+1 end
      end
    end
    log("blue", blue)
    if blue < 500 then fail("missing revealed room") end
    return
  end
  local mask = {}
  local staff = name:match("^staff")
  for row = y, y + h - 1 do
    for col = x, x + w - 1 do
      local p = screen[1 + row * 256 * scale * scale + col * scale]
      local r, g, b = (p >> 16) & 255, (p >> 8) & 255, p & 255
      local bright = math.min(r,g,b) >= 175
      if name == "high_scores" or name == "ranks" or name == "score" then
        mask[#mask+1] = math.max(r,g,b) < 96 and "1" or (r > 100 and g < 65 and b < 65) and "2" or "0"
      elseif name == "warehouse_sign" or name == "inn_sign" then
        -- The curtain lettering uses off-white and grey-green ink.
        mask[#mask+1] = r >= 175 and "1" or r >= 100 and "2" or "0"
      elseif staff then
        -- Gold roles and silver names have green 198. The sun reaches 181.
        mask[#mask+1] = math.min(r,g) >= 190 and "1" or "0"
      elseif name == "logo" then
        -- Dark heading and outlines, gold lettering and the blue numeral.
        local ink = math.max(r,g,b) < 72
        mask[#mask+1] = ink and "1" or r > b+30 and "2" or b > g+60 and "3" or "0"
      elseif (phase == "seals" or phase == "cracked" or trade or scenario)
             and g >= 175 and b < 100 and r < 175 then
        mask[#mask + 1] = "3" -- green equipment and seal names
      elseif (phase == "cracked" or trade or scenario or name == "bestiary" or name == "guide" or phase == "book"
              or phase == "records" or phase == "markers")
             and math.min(r,g) >= 175 and b < 100 then
        mask[#mask + 1] = "2" -- yellow names
      elseif name == "result_list" then
        mask[#mask + 1] = r > 100 and math.max(g,b) < 65 and "1" or "0"
      else
        mask[#mask + 1] = bright and "1" or "0"
      end
    end
  end
  local pixels = table.concat(mask)
  -- Keep every column while allowing the first row of scrolling text
  -- to move within the capture window. Credits have one-pixel margins.
  if staff then scrollHeight = h-2 end
  if scrollHeight then
    local first = pixels:find("1")
    if not first or first > (h-scrollHeight+1)*w then return fail("missing text in " .. name) end
    local offset = ((first-1) // w) * w
    pixels = pixels:sub(offset+1, offset+scrollHeight*w)
  end
  write(name .. ".mask", pixels)
end

local function typeCustom(start)
  -- Press down from the command row, enter ABCDEF and accept Done.
  press(start, "down")
  for i = 0, 5 do
    if i > 0 then press(start + 5 + 28*i, "right") end
    press(start + 17 + 28*i, "a")
  end
  shot(start + 180, "typed_name", 72, 45, 110, 18)
  press(start + 185, "a")
end

local function approachWarehouse()
  press(940,"left")
  for _,t in ipairs({1100,1200,1300}) do press(t,"a") end
  press(1800,"up",300)
  press(2290,"left",55)
  shot(2420,"warehouse_sign",24,79,16,16)
  shot(2421,"inn_sign",216,79,16,16)
end

-- Exercise both the pot command and the actual courier handoff. The
-- encounter setup below places the courier one square east on 8F.
local function exercisePot(set)
  local storage = phase == "storage"
  local kind = storage and 186 or 180
  local deliver = phase == "send_pot" or phase == "keep_pot"
  hook(0xC30295,function()
    if frame > 3410 and ram(0) == 116 then
      set(0,kind)
      set(1,4)
      log("fixture",kind)
    end
  end)
  emu.addEventCallback(function()
    if stopped then return end
    if frame == 3860 then
      -- Move one generated, identified four-space pot to the second
      -- bag slot. The first item is the normal starting Big Rice Ball.
      if ram(0x9EDF+491) ~= 110 or ram(0x8B8C+110) ~= kind
          or ram(0x894F) ~= 94 or ram(0x8B8C+94) ~= 175
          or ram(0x8950) ~= 255 then return fail("unexpected pot floor") end
      set(0x9EDF+491,128)
      set(0x8950,110)
      emu.write(0xB16800+kind,1,emu.memType.snesMemory)
    elseif frame == 4720 and deliver then
      -- The courier moved away during Put In. Bring him back beside
      -- Shiren and update the collision map before the conversation.
      local x,y = ram(0x85C8)+1,ram(0x85DC)
      local slot = 6
      local origin = 0x945F+ram(0x85B5+slot)+64*ram(0x85C9+slot)
      local dest = 0x945F+x+64*y
      if ram(0x85A1+slot) ~= 102 or ram(origin) ~= slot or ram(dest) ~= 128 then
        return fail("unexpected courier move")
      end
      set(origin,128)
      set(dest,slot)
      set(0x85B5+slot,x)
      set(0x85C9+slot,y)
    elseif frame == 3980 or frame == 4335 or (phase == "take_out" and frame == 4970)
        or (deliver and frame == 5740) then
      -- Bag slots, free capacity and first nested item slot (255 empty).
      log("pot",table.concat({ram(0x894F),ram(0x8950),ram(0x8C8C+110),ram(0x8E0C+110)}," "))
    end
    if storage and frame == 6000 then
      local bytes = {}
      for i=0,299*32-1 do bytes[i+1] = string.char(emu.read(i,emu.memType.snesVideoRam)) end
      write("parchment.bin",table.concat(bytes))
    end
  end,emu.eventType.endFrame)
  press(3900,"x")
  press(3950,"a")
  press(4000,"down")
  press(4050,"a")
  shot(4100,"actions",199,45,45,82)
  press(4110,"down")
  press(4170,"a")
  shot(4230,"which",18,45,220,34)
  press(4270,"a")
  shot(4335,"put_in",15,177,225,35)
  shot(4520,"remaining",33,45,150,18)
  if phase == "take_out" then
    press(4590,"a")
    shot(4660,"inside",33,45,150,18)
    press(4700,"a")
    press(4780,"down")
    press(4840,"down")
    shot(4900,"take",199,45,45,82)
    press(4910,"a")
    shot(4970,"removed",15,177,225,35)
    return 4980
  end
  press(4590,"b")
  press(4660,"b")
  press(4730,"right")
  press(4810,"a")
  press(4970,"a")
  press(5130,"a")
  if storage then
    -- A nearby Debuta ends the run. Check black and red rank suffixes.
    shot(6000,"high_scores",64,22,128,33)
    shot(6001,"ranks",19,55,43,145)
    return 6100
  end
  shot(4930,"greeting",16,145,224,63)
  shot(5100,"select",16,45,220,18)
  shot(5340,"offer",16,145,224,63)
  press(5400,"a")
  if phase == "keep_pot" then press(5500,"right") end
  shot(5550,"warning",16,145,224,63)
  shot(5551,"decision",155,40,84,18)
  press(5590,"a")
  shot(5740,"reply",16,145,224,63)
  press(5770,"a")
  shot(7400,"score",19,119,216,17)
  return 7420
end

local last
press(410, "start")
press(510, "a")
press(730, "a")
press(850, "a")
if phase == "wide" or phase == "kid_4_wide" then
  -- Substitute 99-pixel display names in melee and Poison Arrow hits.
  -- The actors, projectiles and damage calculations stay unchanged.
  local start = phase == "wide" and 2000 or 1950
  local names = phase == "wide" and {[451]=612, [508]=2891} or {[451]=2891}
  hook(0xC4B999, function()
    if frame < start then return end
    local name = names[word(0)]
    if name then
      id = name
      emu.write(0,name%256,emu.memType.snesWorkRam)
      emu.write(1,name//256,emu.memType.snesWorkRam)
    end
  end)
end
if scenario then
  last = dofile(scenario)(phase, press, shot, hook, ram, log, fail, function() return frame end)
elseif phase == "opening" or phase == "unused" or phase == "prologue" or phase == "ending" then
  inputs = {}
  if phase == "opening" then
    shot(420,"copyright",0,63,256,100)
    for i,at in ipairs({800,1100,1460,1700}) do
      shot(at,"card"..i,0,54,256,108)
    end
    shot(4200,"logo",8,48,240,112)
    shot(5400,"journal",24,45,102,82)
  end
  if phase == "prologue" or phase == "ending" then
    -- Direct movie entry bypasses journal selection. Point the name
    -- reader at the private Shiren journal before it reads the prefix.
    hook(0xC3E782,function()
      emu.write(0xB2,0x58,emu.memType.snesWorkRam)
      emu.write(0xB3,0x7B,emu.memType.snesWorkRam)
      emu.write(0xB4,0xB0,emu.memType.snesWorkRam)
    end)
  end
  if phase == "ending" then
    -- Row upload, first line relative to the visible scene, height.
    -- Overlapping captures keep partially scrolled lines out of the masks.
    local rows = {
      {11,103,40}, {26,80,64}, {40,15,112}, {54,48,88}, {64,15,112},
      {74,7,112}, {89,32,104}, {98,24,112}, {107,23,112}, {117,40,88},
      {131,48,64}, {146,56,40}, {169,63,32}
    }
    local index = 1
    hook(0xC42E3C,function()
      local row = ram(1) -- first upload in the loop, before the row clear
      log("credit",row)
      local target = rows[index]
      if target and row == target[1] then
        shot(frame+3,"staff"..index,0,31+target[2]-1,256,target[3]+2)
        index = index + 1
      end
    end)
  end
  -- Capture a completed subtitle after the tile upload. A fixed delay
  -- from lookup can miss the second row of a longer line.
  hook(0xC46336,function()
    if not id or id < 1592 or id > 1655 then return end
    log("complete",id)
    if id ~= 1617 and id ~= 1619 and id ~= 1625 and id ~= 1627 then
      shot(frame+8,"caption"..id,0,184,256,39)
    end
  end)
  last = ({opening=5450,unused=2600,prologue=12600,ending=22700})[phase]
elseif phase:match("^banner%d+$") or phase:match("^banner%d+_%d+$") then
  local area = tonumber(phase:match("^banner(%d+)"))
  local floor = tonumber(phase:match("_(%d+)$"))
  press(940,"left")
  for at=1100,1300,100 do press(at,"a") end
  if area == 72 then
    -- Enter Fei's dungeon through the native floor table. Both the title
    -- and the persistent status display must get the same puzzle number.
    hook(0xC60AB1,function()
      if frame >= 1000 and ram(0xD5EE) == 10 then
        emu.write(0xD5EE,8,emu.memType.snesWorkRam)
        emu.write(0xD5EC,floor,emu.memType.snesWorkRam)
        emu.write(0xD5FE,floor,emu.memType.snesWorkRam)
      end
    end)
    hook(0xC60B04,function() log("floor",ram(0xD5F2)) end)
    shot(1750,"hud",0,12,46,21)
    last=1800
  else
    -- Other cards substitute the area only at the Valley Inn renderer.
    hook(0xC5CC90,function() emu.write(0,area,emu.memType.snesWorkRam) end)
    last=1400
  end
  if floor then
    hook(0xC5CCA5,function()
      log("banner",emu.getState()["cpu.x"] // 10)
      if area == 72 then
        shot(frame+90,"title",0,65,256,32)
      else
        emu.write(0,1,emu.memType.snesWorkRam)
      end
    end)
    if area ~= 72 then
      hook(0xC5CCC1,function() emu.write(0,floor,emu.memType.snesWorkRam) end)
      shot(1360,"title",0,65,256,32)
    end
    -- Check actual digit tiles from units to hundreds.
    hook(0xC5CDB0,function() log("digit",emu.getState()["cpu.a"]) end)
  else
    shot(1360,"title",20,65,220,26)
  end
elseif phase == "new" then
  shot(680, "diary", 24, 45, 102, 82)
  shot(810, "new_game", 122, 45, 78, 34)
  shot(905, "name_entry", 20, 71, 216, 136)
  if extended and os.getenv("FD2_CUSTOM") == "1" then
    typeCustom(915)
  elseif extended then
    -- Keep the six-letter default and wrap left to Done.
    press(940, "left")
    shot(1095, "typed_name", 72, 45, 110, 18)
    press(1100, "a")
  elseif english then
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
elseif phase == "retrieve_pot" or phase == "retrieve_rice" or phase == "no_delivery" then
  -- Fresh process after defeat. No item, map, identification or save edits.
  for _,t in ipairs({1000,1170,1340}) do press(t,"a") end
  press(1800,"down",210)
  press(2120,"down")
  press(2160,"left",105)
  press(2290,"up",24)
  press(2360,"wait",66)
  press(2470,"up",140)
  press(2660,"left",36)
  emu.addEventCallback(function()
    if frame == 2450 or frame == 2760 then
      local slot = ram(0x894F)
      local item = slot == 255 and 255 or ram(0x8B8C+slot)
      local ground = ram(0x9EDF+4*64+4)
      log("collection",table.concat({ram(0xD5F9),ram(0x85C8),ram(0x85DC),
          ground,slot,item,ram(0x8950)}," "))
      if slot < 128 and item == 180 then
        log("contents",ram(0x8C8C+slot).." "..ram(0x8E0C+slot))
      end
    end
  end,emu.eventType.endFrame)
  last = 2800
  if phase ~= "no_delivery" then
    shot(2760,"pickup",15,177,225,35)
    press(2840,"x")
    press(2930,"a")
    shot(3040,"retrieved",33,45,150,18)
    last = 3060
    if phase == "retrieve_pot" then
      press(3090,"a")
      shot(3170,"actions",199,45,45,98)
      press(3240,"a")
      shot(3320,"empty",24,45,150,18)
      last = 3340
    end
  end
elseif phase == "alias" or phase == "alias_resume" then
  -- As with Blank Scrolls, the game generates the starting item again
  -- on resume. Supply only its type. Never write the name or ID flags.
  hook(0xC30295,function()
    if ram(0) == 175 then
      log("fixture","bracer")
      emu.write(0,158,emu.memType.snesWorkRam)
    end
  end)
  for _,t in ipairs({1000,1170,1340,1770,1860}) do press(t,"a") end
  press(1640,"x")
  if phase == "alias" then
    shot(1820,"appearance",33,46,140,16)
    shot(1910,"actions",200,46,44,81)
    press(1940,"up")
    press(1980,"up")
    press(2020,"a")
    shot(2110,"keyboard",15,44,226,160)
    typeCustom(2150)
    shot(2410,"named",33,46,140,16)
    press(2460,"b")
    press(2520,"right")
    press(2550,"down")
    press(2590,"a")
    press(2670,"up")
    press(2750,"a")
    shot(2970,"suspended",15,182,225,28)
    last = 3000
  else
    shot(1810,"restored",33,46,140,16)
    press(1950,"a")
    shot(2040,"put_on",15,182,225,31)
    press(2150,"x")
    press(2220,"a")
    shot(2300,"equipped",24,46,149,16)
    last = 2350
  end
elseif phase == "curtains" then
  approachWarehouse()
  last = 2440
elseif phase == "warehouse" then
  -- Walk from the Valley Inn bridge to the guard. Try the same Club
  -- before registration, without points, then with three points.
  approachWarehouse()
  press(2470,"up")
  shot(2670,"welcome",16,145,224,63)
  shot(2830,"storage",16,145,224,63)
  shot(3150,"services",87,45,150,80)
  for i,label in ipairs({"unregistered","no_points","trade"}) do
    local t = 2530 + (i-1)*1260
    press(t,"a")
    for j=1,3 do press(t+10+j*160,"a") end
    press(t+650,"down")
    press(t+700,"a")
    shot(t+790,label.."_list",26,45,214,160)
    press(t+860,"a")
    shot(t+990,label,16,145,224,63)
    press(t+1040,"a")
  end
  shot(6041,"confirm",159,39,77,19)
  shot(6220,"received",16,145,224,63)
  -- Enter the warehouse, put down the Club, walk outside and come back.
  for _,t in ipairs({6440,6490,6540}) do press(t,"left") end
  press(6600,"up",26)
  press(6690,"up",54)
  press(6820,"x")
  press(6900,"a")
  shot(6990,"club",33,46,140,16)
  press(7040,"a")
  shot(7120,"actions",200,46,44,65)
  press(7180,"down")
  press(7240,"down")
  press(7300,"a")
  shot(7420,"put",15,182,225,31)
  press(7540,"down",90)
  press(7840,"up")
  press(8070,"up",100)
  shot(8220,"pickup",15,182,225,31)
  press(8300,"a")
  press(8540,"x")
  press(8620,"a")
  shot(8700,"returned",33,46,140,16)
  local sample = {[3530]=true,[4780]=true,[6040]=true,[6220]=true,
                  [7420]=true,[7770]=true,[7990]=true,[8700]=true}
  emu.addEventCallback(function()
    if frame == 3740 then
      emu.write(0xD500,ram(0xD500) | 1,emu.memType.snesWorkRam)
    elseif frame == 5000 then
      emu.write(0xD520,3,emu.memType.snesWorkRam)
    elseif sample[frame] then
      local slot = ram(0x894F)
      local item = slot == 255 and 255 or ram(0x8B8C+slot)
      log("warehouse",table.concat({ram(0xD520),item,ram(0x85C8),ram(0x85DC)}," "))
    end
  end,emu.eventType.endFrame)
  last = 8740
elseif potRun or shopRun or phase == "signs" or phase == "mugura" or phase == "villagers" or phase == "tips"
    or phase == "companions" or phase == "bamboo" or phase == "pekeji" or phase == "meals"
    or phase == "fusion" or phase == "pass" or phase == "pottery" or phase == "togeya"
    or phase == "boulder" or phase == "cave" or phase == "rescue" or phase == "courier" or phase == "residents"
    or phase == "condor" or phase == "sun" or phase == "puzzle" then
  press(940,"left")
  press(1100,"a")
  press(1200,"a")
  press(1300,"a")
  press(1920,"right")
  press(1980,"up")
  -- For fixtures only, change the requested ID before the game looks it up.
  local function substitute(target)
    emu.write(0,target%256,emu.memType.snesWorkRam)
    emu.write(1,target//256,emu.memType.snesWorkRam)
  end
  if phase == "signs" then
    local target = 2340
    hook(0xC62525,function()
      if word(0) ~= 2354 then return end
      substitute(target)
      target = target+1
    end)
    for i = 2340,2365 do
      local t = 2040+(i-2340)*140
      press(t,"a")
      shot(t+90,"sign"..i,16,177,224,30)
      press(t+100,"a")
    end
    last = 5680
  elseif potRun or shopRun or phase == "sun" or phase == "bamboo" or phase == "pass" or phase == "pottery" or phase == "togeya"
      or phase == "boulder" or phase == "cave" or phase == "rescue" or phase == "courier" then
    -- Follow the usual Valley Inn route to the exit.
    press(2040,"a")
    press(2180,"a")
    press(2240,"left")
    press(2320,"road",490)
    press(2880,"a")
    press(3010,"a")
    press(3140,"a")
    press(3210,"swap",30)
    press(3290,"right",30)
    press(3410,"a")
    -- Enter through the normal floor table and take the stairs into town.
    local floors = {bamboo=5, pass=7, pottery=13, togeya=13, boulder=7, cave=12, rescue=1, courier=1, sun=17}
    local encounter = potRun or phase == "rescue" or phase == "courier"
    local late = encounter or phase == "boulder" or phase == "cave"
    local route = potRun and "courier" or shopRun and "bamboo" or phase
    local floor = floors[route]
    hook(0xC60AB1,function()
      if frame >= 3410 and ram(0xD5EE) == 10 and ram(0xD5EC) == 2 then
        if phase == "sun" then
          -- Use the entrance coordinates in the transition at file 0x455320.
          emu.write(0xD5F0,8,emu.memType.snesWorkRam)
          emu.write(0xD5F1,14,emu.memType.snesWorkRam)
        end
        if late then emu.write(0xD5EE,1,emu.memType.snesWorkRam) end
        emu.write(0xD5EC,floor,emu.memType.snesWorkRam)
        emu.write(0xD5FE,floor,emu.memType.snesWorkRam)
      end
    end)
    local function set(addr, value)
      emu.write(addr,value,emu.memType.snesWorkRam)
    end
    if encounter then
      -- Force the native 8F encounter roll and place the NPC next to
      -- Shiren. The game registers the original square after spawning.
      local actor = phase == "rescue" and 96 or 102
      if phase == "rescue" then
        hook(0xC163A6,function() set(0,0) end)
      else
        hook(0xC164EA,function() set(0,0) end)
        hook(0xC164FD,function() set(0,2) end)
      end
      local origin, target
      hook(0xC200E1,function()
        if frame < 3410 or ram(3) ~= actor then return end
        local x,y = ram(0x85C8)+1,ram(0x85DC)
        origin = 0x945F+ram(0)+64*ram(1)
        target = 0x945F+x+64*y
        set(0,x)
        set(1,y)
      end)
      emu.addEventCallback(function()
        if frame == 3850 then
          if not origin or ram(target) ~= 128 or ram(origin) >= 19
              or ram(0x85A1+ram(origin)) ~= actor then return fail("bad NPC placement") end
          set(target,ram(origin))
          set(origin,128)
        elseif frame == 4530 and phase == "rescue" then
          -- Skip the intervening floors. The normal stair transition
          -- must convert the follower into the Boulder Valley reunion.
          local left = ram(0x85C8)+64*ram(0x85DC)-1
          if ram(0x945F+left) ~= 128 then return fail("blocked stair") end
          set(0x9EDF+left,0x83)
          set(0xD5EC,7)
          set(0xD5FE,7)
        elseif frame == 6100 and phase == "rescue" then
          log("rescue",ram(0xD2A0).." "..ram(0xD31D))
        end
      end,emu.eventType.endFrame)
      if not potRun then
        press(3900,"right")
        press(3970,"a")
        shot(4100,"greeting",16,145,224,63)
        press(4130,"a")
        press(4290,"a")
        shot(4420,"answer",16,145,224,63)
      end
    end
    local paths = {
      sun = {{7,11}},
      bamboo = {{13,19},{13,17},{15,17},{15,16},{48,8},{48,7}},
      pottery = {{8,22},{8,28},{6,28},{6,34},{8,34},{8,36},{21,36},{21,37},{28,37},{28,33},{40,36}},
      togeya = {{13,22},{13,20},{14,11},{14,10}},
      boulder = {{14,24},{14,25},{18,25}},
      rescue = {{14,24},{14,25},{16,25}},
      cave = {{5,37},{5,36},{10,36},{10,35},{16,35}}
    }
    local waypoints = paths[route]
    local names = {bamboo="river",pass="pass",pottery="forest",togeya="forest",
                   boulder="spirit",cave="mountain",rescue="mine",courier="mine"}
    if phase ~= "sun" then shot(3530,names[route],20,65,220,26) end
    if waypoints and not encounter and phase ~= "sun" then
      shot(4000,"stairs",28,46,late and 56 or 47,34)
      press(4030,"a")
      local towns = {bamboo="bamboo",boulder="boulder",cave="river_town"}
      shot(4160,towns[route] or "summit",50,65,156,26)
    end
    local step = 1
    emu.addEventCallback(function()
      if frame == 3880 and not encounter and phase ~= "sun" then
        -- Put a stair on a free adjacent tile in the same room.
        local pos = ram(0x85C8) + ram(0x85DC)*64
        for _,pair in ipairs({{-64,"up"},{1,"right"},{64,"down"},{-1,"left"}}) do
          local p = pos + pair[1]
          if ram(0xA95F+p) == ram(0xA95F+pos) and ram(0x945F+p) == 128 then
            emu.write(0x9EDF+p,0x83,emu.memType.snesWorkRam)
            press(3900,pair[2])
            return
          end
        end
        return fail("no adjacent stair tile")
      end
      if not waypoints or frame < (phase == "rescue" and 6050 or phase == "sun" and 5530 or 4600)
          or step > #waypoints then return end
      local x,y = ram(0x85C8),ram(0x85DC)
      local target = waypoints[step]
      if x == target[1] and y == target[2] then
        step = step+1
        return
      end
      local dir = x ~= target[1] and (x < target[1] and "right" or "left")
                  or (y < target[2] and "down" or "up")
      press(frame+1,dir,1)
    end,emu.eventType.endFrame)
    if phase == "sun" then
      shot(3550,"land",36,65,184,26)
      shot(3800,"summit",16,145,224,63)
      shot(3980,"quiet",16,145,224,63)
      shot(4188,"this_way",16,145,224,63)
      for i = 0,7 do press(3830+180*i,"a") end
      shot(4840,"city",0,184,256,39)
      shot(5060,"look",0,184,256,39)
      shot(5240,"amteca",40,65,176,26)
      shot(5860,"writing",16,145,224,63)
      press(5880,"a")
      shot(6020,"read",16,145,224,63)
      press(6040,"a")
      press(6110,"up",22)
      -- Exercise each actual inscription through the city sign handler.
      -- Replace the sign under the cursor, leaving every text ID intact.
      local markers = {}
      local t = 6200
      for n, pages in ipairs({1,2,3,1,1,3}) do
        markers[t-20] = 0xA0+n
        press(t,"a")
        for j=1,pages do
          t=t+190
          shot(t-12,"tablet"..n.."_"..j,16,145,224,63)
          press(t,"a")
        end
        t=t+120
      end
      emu.addEventCallback(function()
        if markers[frame] then
          local addr=0x9EDF+10*64+7
          if ram(addr) ~= markers[frame]-1 then return fail("wrong city sign") end
          emu.write(addr,markers[frame],emu.memType.snesWorkRam)
        end
      end,emu.eventType.endFrame)
      last=t
    elseif phase == "pass" then
      last = 3600
    elseif phase == "cave" then
      press(5020,"up")
      press(5090,"a")
      shot(5240,"inn",16,177,224,30)
      last = 5290
    elseif phase == "boulder" then
      press(5090,"a")
      shot(5240,"missing",16,145,224,63)
      last = 5290
    elseif potRun then
      last = exercisePot(set)
    elseif phase == "courier" then
      shot(4101,"send",158,39,86,35)
      shot(4260,"choose",16,39,220,20)
      last = 4440
    elseif phase == "rescue" then
      shot(4260,"lost",16,145,224,63)
      shot(4261,"take",164,39,80,35)
      press(4450,"a")
      press(4560,"left")
      shot(4720,"descend",26,42,54,32)
      press(4750,"a")
      shot(4900,"boulder",50,65,156,26)
      shot(5020,"home",16,145,224,63)
      for i = 0,3 do
        shot(5260+180*i,"parents"..i,16,145,224,63)
        press(5290+180*i,"a")
      end
      press(6530,"a")
      shot(6680,"thanks",16,145,224,63)
      press(6710,"a")
      press(6820,"swap",25)
      press(6900,"right")
      press(6960,"a")
      for i = 0,2 do
        shot(7110+180*i,"depot"..i,16,145,224,63)
        press(7140+180*i,"a")
      end
      last = 7530
    elseif phase == "togeya" then
      press(5130,"a")
      shot(5280,"toshio",16,145,224,63)
      last = 5300
    elseif phase == "pottery" then
      press(6030,"a")
      shot(6218,"failure",16,145,224,63)
      shot(6336,"smash",16,145,224,63)
      shot(6540,"count",16,145,224,63)
      press(6570,"a")
      shot(6690,"apprentice",16,145,224,63)
      shot(6900,"visitor",16,145,224,63)
      press(6930,"a")
      shot(7080,"shoes",16,145,224,63)
      press(7110,"a")
      shot(7260,"treasure",16,145,224,63)
      press(7290,"a")
      shot(7380,"out",16,145,224,63)
      last = 7560
    else
      shot(4980,"welcome",16,145,224,63)
      shot(5280,"clerk",16,145,224,63)
      press(5310,"a")
      shot(5450,"helper",16,145,224,63)
      press(5480,"a")
      -- Approach the clerk after his mishap, confirm Shiren's name, then
      -- talk to him again to check that the story advanced.
      press(5700,"right")
      press(5760,"up")
      press(5820,"a")
      for i = 0,5 do
        shot(5960+170*i,"intro"..i,16,145,224,63)
        press(5990+170*i,"a")
      end
      shot(6131,"yes_no",159,39,77,19)
      press(7010,"a")
      shot(7150,"pavilion",16,145,224,63)
      last = 7200
      if shopRun then
        -- Continue after Pekeji. Take the Big Rice Ball, try paying
        -- without money, then buy it and sell a rice ball back.
        shots = {}
        press(7200,"a")
        press(7350,"right")
        press(7410,"up")
        shot(7530,"price",24,45,162,18)
        shot(7531,"take",199,45,45,82)
        press(7560,"a")
        shot(7640,"pickup",15,182,225,31)
        press(7690,"down")
        press(7780,"left",46)
        press(7940,"a")
        shot(8050,"bill",16,145,224,63)
        press(8080,"a")
        shot(8200,"short",16,145,224,63)
        if phase=="shop_return" then
          -- Follow the customer's advice in 2284. Step inside the shop,
          -- select the priced item and put it down without funding the bill.
          shots = {}
          press(8230,"b") press(8380,"right")
          press(8500,"x") press(8620,"a") press(8840,"a")
          press(8950,"down") press(9040,"down")
          shot(9100,"unpaid",21,45,224,66)
          press(9130,"a") shot(9250,"returned",15,182,225,31)
          press(9360,"left",80) press(9620,"a")
          shot(9760,"thanks",16,145,224,63)
          emu.addEventCallback(function()
            if frame==8200 or frame==9250 or frame==9780 then
              log("goods",table.concat({ram(0x894F),ram(0x8950),ram(0x8E8C+120),
                  ram(0x85C8),ram(0x85DC),word(0x893F)+65536*ram(0x8941)}," "))
            end
          end,emu.eventType.endFrame)
          last=9910
        else
          press(8230,"a")
          shot(8350,"pay",159,39,77,19)
          press(8380,"a")
          shot(8500,"bought",16,145,224,63)
          press(8540,"right")
          press(8610,"x")
          press(8680,"a")
          shot(8740,"both",31,45,150,33)
          press(8800,"a")
          press(8900,"down")
          press(8960,"down")
          press(9020,"a")
          shot(9110,"put",15,182,225,31)
          press(9180,"left",35)
          press(9320,"a")
          shot(9460,"offer",16,145,224,63)
          shot(9461,"sell",159,39,77,19)
          press(9500,"a")
          shot(9640,"proceeds",194,14,48,16)
          local sample = {[8200]=true,[8500]=true,[9640]=true}
          emu.addEventCallback(function()
            if frame == 8220 then
              -- Fund the retry only. The game sets the prices and balances.
              emu.write(0x893F,232,emu.memType.snesWorkRam)
              emu.write(0x8940,3,emu.memType.snesWorkRam)
            elseif sample[frame] then
              log("balance",word(0x893F) + 65536*ram(0x8941))
              log("stock",ram(0x8E8C+120))
            end
          end,emu.eventType.endFrame)
          last = 9680
        end
      end
    end
  else
    press(2040,"a")
    press(2180,"a")
    press(2240,"left")
    press(2320,"road",490)
    -- Mugura's No branch is controller-only. Repeat that interaction
    -- in a separate run for longer conversations with the other speakers.
    local talks = {{2221,5}}
    if phase ~= "mugura" then
      local routes = {
        tips = {{2236,3},{3166,2},{2284,3}},
        villagers = {{1679,4},{2123,13},{2227,8},{2124,8}},
        companions = {{1795,3},{2317,1},{1870,3},{2015,8},{1745,5},{2288,4},{1836,9}},
        meals = {{1917,1},{1928,3},{1949,4},{1952,4},{1985,4}},
        fusion = {{1721,5},{1788,2},{2163,12}},
        puzzle = {{2473,1}},
        condor = {{2200,1},{1905,1},{1906,1},{1907,2},{1908,5}},
        residents = {{1884,3},{1885,3},{2189,5},{2208,4},{2252,3},{2275,2}},
        pekeji = {{1852,5},{1869,4},{1874,1},{1875,1}}
      }
      talks = routes[phase]
      local n = 0
      hook(0xC62525,function()
        if word(0) ~= 2221 then return end
        n = n+1
        if not talks[n] then return fail("unexpected conversation") end
        substitute(talks[n][1])
        if phase == "puzzle" then
          -- strvar:00 takes the actor index, relative to ID 451.
          emu.write(2,585-451,emu.memType.snesWorkRam)
        end
      end)
    end
    local t = 2880
    for _,talk in ipairs(talks) do
      press(t,"a")
      press(t+130,"right")
      press(t+170,"a")
      t = t+170
      -- Capture only settled pages. The guard's first line scrolls
      -- automatically and its position varies by a frame across runs.
      for page = 1,talk[2] do
        t = t+170
        shot(t-12,talk[1].."_"..page,16,145,224,63)
        press(t,"a")
      end
      t = t+100
    end
    if phase == "mugura" then
      press(t,"swap",30)
      press(t+80,"right",30)
      shot(t+170,"exit",28,46,47,34)
      press(t+200,"a")
      t = t+600
    end
    last = t
  end
elseif phase == "resume" or phase == "defeat" then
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
  if phase == "defeat" then
    -- A+B waits in place. A nearby enemy defeats the player on this floor.
    press(1770, "b")
    press(1820, "wait", 830)
    hook(0xC6309E, function() log("insert", word(0)) end)
    shot(2990, "result_list", 133, 184, 65, 17)
    last = 3010
  elseif english then
    press(1770, "b")
    press(1840, "up")
    shot(1910, "scroll", 15, 182, 225, 27)
    press(2200, "up")
    press(2280, "right")
    shot(2360, "pickup", 15, 182, 225, 27)
    press(2440, "x")
    press(2500, "a")
    shot(2570, "bag", 31, 45, 150, 50)
    if menu == "items" then
      for i, name in ipairs({"rice", "scroll", "arrows"}) do
        local at = 2600 + 600 * (i - 1)
        if i > 1 then press(at-50, "down") end
        press(at+10, "a")
        shot(at+50, name.."_actions", 199, 45, 46, 68)
        press(at+100, "up") -- wrap to Info
        press(at+200, "a")
        shot(at+250, name.."_info", 14, 86, 226, 66)
        press(at+390, "b")
      end
      press(4320, "a")
      press(4450, "a")
      shot(4550, "equipped", 15, 182, 225, 27)
      press(4790, "x")
      press(4880, "a")
      press(5030, "down")
      press(5110, "down")
      press(5200, "a")
      shot(5250, "remove_action", 199, 45, 46, 68)
      press(5320, "a")
      shot(5450, "removed", 15, 182, 225, 27)
      last = 5500
    else
      press(2600, "b")
      press(2680, "right")
      press(2720, "down")
      press(2760, "a")
      shot(2820, "submenu", 35, 46, 189, 85)
      if menu == "info" then
        -- After each selection the cursor returns to the first tab.
        press(2880, "a")
        shot(2950, "status", 17, 45, 218, 154)
        press(3030, "right")
        press(3100, "a")
        shot(3150, "floor_info", 17, 45, 218, 154)
        press(3250, "right")
        press(3290, "right")
        press(3340, "a")
        shot(3450, "combos", 17, 45, 218, 154)
        -- Open the normal Dungeon tab first, then exercise both sides
        -- of the bank split and the following description.
        local descriptions = {3946,3943,3944,3945}
        local visits = 0
        hook(0xC4B999,function()
          if word(0) ~= 3946 then return end
          visits = visits + 1
          if visits > 1 and descriptions[visits] then
            id = descriptions[visits]
            emu.write(0,id & 255,emu.memType.snesWorkRam)
          end
        end)
        for i,number in ipairs(descriptions) do
          local name = i == 1 and "dungeon_info" or "dungeon_"..number
          local t = 3470 + (i-1)*330
          press(t, "right")
          press(t+40, "right")
          press(t+80, "right")
          press(t+130, "a")
          shot(t+280, name, 17, 45, 218, 154)
        end
        local close = 3440 + #descriptions*330
        press(close, "b")
        press(close+180, "x")
        press(close+260, "right")
        press(close+320, "down")
        press(close+380, "a")
        press(close+530, "down")
        press(close+630, "a")
        shot(close+780, "guide", 24, 46, 218, 161)
        last = close+830
      elseif menu == "give_up" then
        press(2850, "up")
        press(2920, "right")
        press(2990, "a")
        shot(3100, "choices", 83, 46, 158, 53)
        shot(3110, "question", 15, 182, 225, 27)
        last = 3150
      else
        press(2850, "down")
        press(2890, "down")
        press(2940, "a")
        shot(3080, "bestiary", 25, 46, 209, 161)
        last = 3090
      end
    end
  end
elseif phase == "fight" or phase == "wide" or phase == "fallen" then
  for _, t in ipairs({1000,1170,1340}) do press(t,"a") end
  press(1640,"x")
  press(1770,"b")
  if phase == "fallen" then
    press(1820,"wait",830)
    shot(2130,"dodge",15,177,225,31)
    shot(2420,"fell",15,177,225,31)
    last = 2500
  else
    press(1820,"wait",130)
    shot(1988,"received",15,177,225,31)
    press(2000,"a",200)
    shot(2031,"dealt",15,177,225,31)
    press(2230,"a")
    shot(2270,"victory",15,177,225,31)
    last = 2310
  end
elseif phase == "bitmaps" then
  -- Reopen the same rice ball menu. Substitute the four display indices
  -- after LDA $ABFE,X without changing any action or invoking it.
  for _,t in ipairs({1000,1170,1340,1770}) do press(t,"a") end
  press(1640,"x")
  local index = 0
  hook(0xC49F38,function()
    emu.write(0,math.min(index,53),emu.memType.snesWorkRam)
    index = index + 1
  end)
  for page = 0,13 do
    local at = 1860 + page*100
    press(at,"a")
    shot(at+36,string.format("cmd%02d",page*4),199,41,46,66)
    press(at+50,"b")
  end
  last = 3240
elseif phase == "trap" or phase == "set_trap" or phase == "sleep" then
  -- Supply one identified item on a private replay. All actions, effects,
  -- trap selection and message arguments use the normal game code.
  local trap = phase ~= "sleep"
  local item = trap and 198 or 63
  hook(0xC30295, function()
    if ram(0)==0xAF then emu.write(0,item,emu.memType.snesWorkRam) end
  end)
  emu.addEventCallback(function()
    if frame == 1610 then
      if ram(0x8B8C+119) ~= item then return fail("unexpected starting item") end
      emu.write(0xB16800+item,1,emu.memType.snesMemory)
      if trap then emu.write(0x8C8C+119,5,emu.memType.snesWorkRam) end
    end
  end,emu.eventType.endFrame)
  for _, t in ipairs({1000,1170,1340,1770,1860,1960}) do press(t,"a") end
  press(1640,"x")
  if trap then
    press(1910,"down")
    if phase == "trap" then shot(2060,"created",15,177,225,31) end
    press(2220,"x")
    press(2300,"down")
    press(2360,"a")
    shot(2460,"choices",52,69,76,14)
    if phase == "set_trap" then
      -- Supply the alternate trap mode for one LDA at a time. Leave
      -- the command dispatch and renderer intact and stop before acting.
      local original
      hook(0x46330B,function()
        if frame < 2220 then return end
        original = ram(0xD52E)
        emu.write(0xD52E,1,emu.memType.snesWorkRam)
      end)
      hook(0x46330F,function()
        if original then
          emu.write(0xD52E,original,emu.memType.snesWorkRam)
          original = nil
        end
      end)
      last = 2480
    else
      press(2620,"a")
      shot(2700,"triggered",15,177,225,31)
      last = 2740
    end
  else
    shot(2060,"drowsy",15,177,225,31)
    shot(2110,"asleep",15,177,225,31)
    shot(2160,"awake",15,177,225,31)
    last = 2200
  end
elseif phase == "history" then
  -- Visit the player's normal history first. The second display uses
  -- distinct full-width counters in this disposable process.
  local function number(offset, value, bytes)
    for n = 0, bytes-1 do
      emu.write(0xB17E00+offset+n, (value >> (8*n)) & 255, emu.memType.snesMemory)
    end
  end
  for _, t in ipairs({925,960,995}) do press(t,"up") end
  press(1060,"a")
  shot(1230,"history",40,41,192,160)
  press(1290,"b")
  press(1380,"a")
  hook(0x49995C,function()
    if frame < 1350 then return end
    number(0x84,65535,2)
    number(0xB7,255,1)
    number(0x86,0xFFFFFF,3)
    number(0x8A,0xFFFFFFFF,4)
    number(0x8E,54321,2)
    number(0x96,3210987654,4)
    number(0x90,2345678901,4)
    number(0x9C,43210,2)
    number(0x9E,34567,2)
  end)
  shot(1510,"full",40,41,192,160)
  press(1550,"b")
  for _, t in ipairs({1640,1690,1740}) do press(t,"down") end
  press(1830,"a")
  hook(0x49B807,function()
    number(0xB5,2,1)   -- Apprentice
    number(0xB6,17,1)  -- Feather Hunter
  end)
  -- Supply the eleven completion flags only while drawing text 3083.
  local marks
  hook(0x49B8C0,function()
    local mem = emu.memType.snesMemory
    marks = {emu.read(0xB06899,mem),emu.read(0xB17ED0,mem),emu.read(0xB17ED1,mem)}
    emu.write(0xB06899,marks[1] | 9,mem)
    number(0xD0,0x01FF,2)
  end)
  hook(0x49B8C9,function()
    local mem = emu.memType.snesMemory
    emu.write(0xB06899,marks[1],mem)
    emu.write(0xB17ED0,marks[2],mem)
    emu.write(0xB17ED1,marks[3],mem)
    marks = nil
  end)
  shot(1990,"title",40,121,192,15)
  shot(1991,"badges",40,153,192,13)
  press(2050,"b")
  press(2160,"up")
  press(2240,"a")
  shot(2350,"debug",121,185,94,14)
  press(2410,"b")
  for _, t in ipairs({2520,2560,2600}) do press(t,"up") end
  press(2680,"a")
  shot(2810,"difficulty",121,137,86,14)
  last = 2860
elseif phase == "transformed" then
  -- Force the transformed stats and 10K Road display branches on 1F.
  for _, t in ipairs({1000,1170,1340}) do press(t,"a") end
  hook(0x49E0A0,function()
    emu.write(0x87BC,1,emu.memType.snesWorkRam)
    emu.write(0x8690,123,emu.memType.snesWorkRam)
  end)
  hook(0x49E080,function() emu.write(0x86A4,234,emu.memType.snesWorkRam) end)
  hook(0x4A5480,function()
    emu.write(0xD5EE,7,emu.memType.snesWorkRam)
    emu.write(0xB17EE0,0x34,emu.memType.snesMemory)
    emu.write(0xB17EE1,0x12,emu.memType.snesMemory)
  end)
  press(1640,"x")
  shot(1740,"stats",23,141,210,50)
  shot(1741,"commands",24,41,65,32)
  last = 1800
elseif phase == "editors" then
  -- Substitute the Other dialogue key before the debug editor dispatch.
  -- Leave the window, input handling and all nested text lookups native.
  for _,t in ipairs({1000,1170,1340}) do press(t,"a") end
  local mem = emu.memType.snesMemory
  hook(0xC3ED99,function()
    if word(0) ~= 3393 then return end
    local key = frame < 2000 and 3265 or 2377
    log("choice",key)
    emu.write(0,key%256,emu.memType.snesWorkRam)
    emu.write(1,key//256,emu.memType.snesWorkRam)
    if key == 3265 then
      -- Initialize the trap index as at $4A:5280. Include the two
      -- widest names and every range marker in the eleven cells.
      emu.write(0xB17FF0,0,mem)
      emu.write(0xB17FF1,0,mem)
      for i,n in ipairs({30,10,9,4,22,8,16,7,14,1,20}) do
        emu.write(0x7EC195+i,n,mem)
      end
    else
      -- The signed editor checks the debug flag on the private save.
      emu.write(0xB36000,0,mem)
    end
  end)
  hook(0xC3EDE5,function() log("signed",ram(0)) end)
  for _,t in ipairs({1640,2070}) do
    press(t,"x")
    press(t+54,"right")
    press(t+86,"down")
    press(t+120,"a")
  end
  shot(1820,"traps",4,48,246,94)
  press(1830,"right")
  press(1850,"up")
  shot(1880,"break_trap",124,128,124,16)
  press(1890,"b")
  press(1950,"b")
  shot(2310,"zero",104,148,62,18)
  press(2340,"up")
  press(2380,"left")
  press(2420,"up")
  shot(2450,"positive",104,148,62,18)
  press(2480,"left")
  press(2520,"up")
  shot(2570,"negative",104,148,62,18)
  press(2590,"a")
  last = 2630
elseif phase == "destinations" or phase == "town" or phase == "debug_items" then
  -- Substitute only the dialogue key at the native choice table search.
  -- The game loads the descriptor, builds the window, and draws its cursor.
  local routes = {
    destinations = {3232,3234,3236,3238,3240,3242,3244,2509,2510,2550,3216,2545,3253,3175,3182,2276},
    town = {1677,2027,1746,1795,1835,1849,2325,2330,2334,1899,1917,1949,1962,2000,1995,2120,2114,2060,1725,2148},
    debug_items = {2366,2367,2368,2369,2370,2371,2372,2373,2374,2375,2376}
  }
  local windows, idx = routes[phase], 0
  hook(0xC3EDF7,function()
    if word(0) ~= 3393 then return end
    idx = idx + 1
    local key = windows[idx]
    if not key then return fail("extra choice window") end
    log("choice",key)
    emu.write(0,key%256,emu.memType.snesWorkRam)
    emu.write(1,key//256,emu.memType.snesWorkRam)
    -- Give the completion flags a mix of marked and unmarked cells.
    local mem = emu.memType.snesMemory
    if key == 2510 or key == 2550 then
      emu.write(0xB17F8A,key == 2510 and 0 or 50,mem)
      for i = 0,12 do emu.write(0xB17E70+i,0xA5,mem) end
    elseif key == 3216 then
      emu.write(0xB17FA1,0,mem)
    elseif key >= 3234 and key <= 3244 then
      emu.write(0xB17F89,0x55,mem)
      emu.write(0xB67F03,1,mem)
    end
  end)
  for _, t in ipairs({1000,1170,1340}) do press(t,"a") end
  for i, key in ipairs(windows) do
    local t = 1640 + 330*(i-1)
    press(t,"x")
    press(t+54,"right")
    press(t+86,"down")
    press(t+120,"a")
    local function read(addr) return emu.read(addr,emu.memType.snesMemory) end
    local base = 0x4BF800
    while base < 0x4BFC1B and read(base)+256*read(base+1) ~= key do base = base+13 end
    assert(base < 0x4BFC1B, "missing choice descriptor")
    shot(t+215,"choice"..key,8*read(base+4),40,8*read(base+6),8*read(base+7))
    press(t+240,"b")
    press(t+280,"b")
    last = t+320
  end
elseif phase == "book" or phase == "sound" then
  -- Open Other from the restored 1F save. No injected items or memory edits.
  for _,t in ipairs({1000,1170,1340,1820}) do press(t,"a") end
  press(1640,"x")
  press(1720,"right")
  press(1760,"down")
  press(1860,"down")
  press(1900,"down")
  if phase == "sound" then
    press(1940,"down")
    press(1990,"a")
    shot(2050,"digits",104,162,65,21)
    press(2080,"right")
    press(2140,"down")
    shot(2200,"wrap",104,162,65,21)
    press(2250,"b")
    last = 2350
  else
    press(1940,"a")
    local t, level = 2010, 1
    local function page(n)
      shot(t,"page"..n.."_lv"..level,25,46,138,161)
      t = t+12
    end
    -- R advances ten rows. Alternate level order so each new page
    -- starts at the level where the preceding one ended.
    for n=0,21 do
      if n>0 then press(t,"r") t=t+42 end
      page(n)
      if n<6 or n>=19 then
        local step = level==1 and 1 or -1
        for j=1,3 do
          press(t,step==1 and "right" or "left")
          level=level+step
          t=t+42
          page(n)
        end
      end
      if n==0 then
        press(t,"a") -- Gitan Mamul
        shot(t+125,"stats",15,182,225,33)
        press(t+155,"a")
        t=t+275
      end
    end
    press(t,"start")
    shot(t+80,"special",174,186,60,21)
    last=t+110
  end
elseif phase == "cracked" then
  -- Reproduce the equipped, fused Bargain Bracer from the playtest.
  -- Include the widest identified and unidentified names and an intact control.
  hook(0xC30295, function()
    if ram(0) == 0xAF then emu.write(0,148,emu.memType.snesWorkRam) end
  end)
  emu.addEventCallback(function()
    if frame ~= 1600 then return end
    local function put(a,v) emu.write(a,v,emu.memType.snesWorkRam) end
    if ram(0x894F) ~= 119 or ram(0x8950) ~= 255 or
       ram(0x8B8C) ~= 255 or ram(0x8B8D) ~= 255 or ram(0x8B8E) ~= 255 then
      return fail("unexpected bag")
    end
    if ram(0x8B8C+119) ~= 148 or ram(0x8F0C+119) ~= 2 then
      return fail("Bargain Bracer missing its built-in seal")
    end
    local function bracer(row,slot,item,cracks,known)
      put(0x894F+row,slot)
      put(0x8B8C+slot,item)
      if row ~= 0 then put(0x8F0C+slot,item-146) end
      put(0x8C0C+slot,row == 0 and 0x22 or 1)
      put(0x8C8C+slot,cracks)
      put(0x8D8C+slot,known)
      emu.write(0xB16800+item,known,emu.memType.snesMemory)
    end
    bracer(0,119,148,1,1) -- Bargain
    put(0x8F8C+119,3)
    bracer(1,0,172,1,1)   -- Drainproof
    bracer(2,1,160,1,0)
    emu.write(0xB16900+160,124,emu.memType.snesMemory) -- Aquamarine
    bracer(3,2,148,0,1)   -- intact Bargain
    put(0x8972,119)
  end,emu.eventType.endFrame)
  for _,t in ipairs({1000,1170,1340,1770}) do press(t,"a") end
  press(1640,"x")
  shot(1830,"inventory",24,46,166,64)
  press(1860,"a")
  press(1920,"up")
  press(1980,"a")
  shot(2100,"info",15,46,225,32)
  last = 2130
elseif phase == "seals" then
  local item = assert(tonumber(os.getenv("FD2_GEAR")))
  local unseal = os.getenv("FD2_UNSEAL") == "1"
  local groups = assert(os.getenv("FD2_GROUPS"))
  local slot = 119 -- starting Big Rice Ball on this replay
  local function put(addr, value)
    emu.write(addr, value, emu.memType.snesWorkRam)
  end
  hook(0xC30295, function()
    if ram(0) == 0xAF then put(0, item)
    elseif unseal and ram(0) == 0x61 then put(0, 0x75) end
  end)
  local function slots()
    local result = ""
    for i=0,7 do
      result = result .. string.format("%02x", ram(0x8F0C+slot+i*128))
    end
    return result
  end
  emu.addEventCallback(function()
    if stopped then return end
    local elapsed = frame - (unseal and 1600 or 1740)
    if elapsed >= 0 and elapsed%240 == 0 then
      local start = 1 + (elapsed//240)*16
      local group = groups:sub(start,start+15)
      if #group == 16 then
        if ram(0x8B8C+slot) ~= item then return fail("unexpected starting item") end
        if item == 158 then
          -- This dungeon randomizes bracer names. Identify the item type
          -- so the real name is used instead of an unidentified appearance.
          emu.write(0xB16800+item,1,emu.memType.snesMemory)
        end
        put(0x8D8C+slot,1)
        put(0x8C0C+slot,0x28) -- fused, eight slots
        if item == 15 then put(0x8C8C+slot,25) end -- max upgrade
        for i=0,7 do
          put(0x8F0C+slot+i*128,tonumber(group:sub(2*i+1,2*i+2),16))
        end
        log("slots",slots())
      end
    end
    if unseal and frame == 3500 then log("remaining",slots()) end
  end,emu.eventType.endFrame)
  for _,t in ipairs({1000,1170,1340}) do press(t,"a") end
  if item == 15 then
    -- Exercise long decorated names and the equipped marker.
    press(1640,"x")
    press(2320,"x")
    press(2520,"up")
    for _,t in ipairs({1770,1860,1960,2400,2480,2580}) do press(t,"a") end
    shot(2440,"equipped",24,46,160,17)
    shot(2550,"actions",200,46,44,68)
    shot(2700,"detail",15,46,225,161)
    last = 2730
  elseif unseal then
    -- Pick up the scroll, read it on the gear, select the last seal,
    -- then reopen Info. Only the game changes the item after frame 1600.
    press(1640,"up")
    press(1970,"x")
    press(2100,"down")
    press(2570,"up")
    press(3130,"x")
    press(3340,"up")
    for _,t in ipairs({2040,2180,2280,2430,2630,3200,3280,3400}) do press(t,"a") end
    shot(2610,"choose",3,46,242,130)
    shot(2740,"removed",15,182,225,33)
    shot(3520,"after",15,46,225,159)
    last = 3570
  else
    press(1640,"x")
    press(1770,"a")
    for i=0,#groups//16-1 do
      local t = 1820 + 240*i
      press(t,"a")
      press(t+25,"up")
      press(t+50,"a")
      shot(t+140,"group"..(i+1),15,46,225,161)
      press(t+170,"b")
      last = t+200
    end
  end
elseif phase == "scribe" or phase == "read_scroll" or
       phase == "unwritten" or phase == "bad_spell" then
  -- The game regenerates 1F on resume, then replays saved actions. Supply
  -- a fresh unwritten Blank Scroll instead of the initial Big Rice Ball
  -- each time. The editor, stored letters and replay remain untouched.
  hook(0xC30295, function()
    if ram(0) == 0xAF then
      log("fixture", "blank")
      emu.write(0, 0x68, emu.memType.snesWorkRam)
    end
  end)
  hook(0xC308C5, function() log("effect", ram(0)) end)
  for _, t in ipairs({1000,1170,1340,1770,1860,2000}) do press(t,"a") end
  press(1640,"x")
  shot(1820, "bag", 30, 46, 141, 17)
  shot(1890, "actions", 200, 46, 44, 81)
  if phase == "unwritten" then
    shot(2150, "blank", 15, 182, 225, 33)
    last = 2200
  elseif phase == "bad_spell" then
    press(1900,"up")
    press(1940,"up")
    typeCustom(2150) -- ABCDEF fills all six cells and moves to Done.
    shot(2430, "invalid", 30, 46, 141, 17)
    press(2500,"a")
    press(2600,"a")
    press(2900,"a")
    shot(3020, "echo", 15, 182, 225, 50)
    last = 3090
  elseif phase == "scribe" then
    press(1900,"up")
    press(1940,"up")
    -- Select Scribe and type LIGHT on the upper-case keyboard.
    shot(2120, "keyboard", 15, 44, 226, 160)
    for _,t in ipairs({2150,2170,2490}) do press(t,"down") end
    for _,t in ipairs({2190,2440,2510,2530}) do press(t,"right") end
    for _,t in ipairs({2260,2580,2600}) do press(t,"up") end
    for _,t in ipairs({2280,2300,2320,2370,2390}) do press(t,"left") end
    for _,t in ipairs({2220,2340,2410,2460,2550,2640}) do press(t,"a") end
    shot(2630, "typed", 72, 45, 110, 18)
    shot(2700, "written", 30, 46, 141, 17)
    press(2920,"b")
    press(2980,"b")
    press(3060,"x")
    press(3120,"right")
    press(3160,"down")
    press(3200,"a")
    press(3280,"up")
    press(3350,"a")
    last = 3620
  else
    shot(2270, "effect", 15, 182, 225, 33)
    shot(2350, "map", 136, 55, 40, 28)
    last = 2500
  end
elseif phase == "rename" then
  press(925, "down")
  press(960, "down")
  press(1000, "a")
  press(1100, "a")
  typeCustom(1315)
  last = 2010
elseif phase == "markers" then
  -- Substitute only the status bits as the ranking renderer reads its
  -- temporary equipment copies. Restore each byte immediately after LDA.
  local function marker(pc, addr, first, second, tile)
    local saved
    hook(pc, function()
      saved = ram(addr)
      local flag = frame < 1500 and first or second
      emu.write(addr, (saved & 0x3F) | flag, emu.memType.snesWorkRam)
    end)
    hook(pc+4, function() emu.write(addr, saved, emu.memType.snesWorkRam) end)
    hook(pc+8, function() log("marker", string.format("%04X", word(tile))) end)
  end
  marker(0xC668E8, 0xD639, 0x80, 0x40, 0x1F552)
  marker(0xC66A15, 0xD63C, 0x40, 0x80, 0x1F5D2)
  press(680, "down")
  press(920, "a")
  press(1170, "a")
  shot(1345, "weapon", 15, 182, 225, 32)
  press(1380, "b")
  press(1600, "a")
  shot(1775, "shield", 15, 182, 225, 32)
  last = 1830
elseif phase == "records" then
  press(680, "down")
  press(920, "a")
  shot(1100, "list", 18, 15, 212, 191)
  for i = 0, 5 do
    local t = 1170 + i*430
    if i > 0 then press(t-40, "down") end
    press(t, "a")
    shot(t+175, "detail"..i, 15, 119, 225, 95)
    press(t+210, "b")
  end
  last = 3760
elseif phase == "rankings" then
  press(680, "down")
  press(920, "a")
  shot(1100, "rank_list", 133, 46, 65, 163)
  press(1200, "a")
  shot(1400, "rank_detail", 101, 14, 62, 19)
  last = 1430
elseif phase == "erase" then
  press(650, "down")
  press(680, "down")
  shot(810, "confirm", 16, 30, 212, 135)
  press(820, "left") -- select Yes in the temporary save
  shot(1040, "result", 16, 30, 212, 135)
  last = 1100
else error("unexpected phase") end

emu.addEventCallback(function()
  local key = inputs[frame]
  if not key then return end
  if key == "wait" then return emu.setInput({a=true, b=true}, 0) end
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
