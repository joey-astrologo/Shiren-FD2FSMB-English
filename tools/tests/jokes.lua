-- Speech Seed, FD2FSMB v2.48 NP. All addresses passed to hook are CPU
-- addresses. WRAM offsets start at $7E:0000. Never substitute a text ID.
return function(phase, press, shot, hook, ram, log, fail, now)
  local number = tonumber(phase)
  local blessed = number == 24 or phase == "fallback"
  local reaction = ({[2]=0x54, [3]=0x55, [4]=0xAA})[number]
  local function set(a, x) emu.write(a, x, emu.memType.snesWorkRam) end
  local function at(t, fn)
    emu.addEventCallback(function() if now() == t then fn() end end, emu.eventType.endFrame)
  end
  -- Replace the starting Big Rice Ball at item creation, before opening the bag.
  hook(0xC30295, function()
    if now() < 1500 and ram(0) == 175 then
      set(0, 58)
      set(1, 0)
      set(2, 0)
    end
  end)
  local slot = 119
  local function bag()
    log("bag", table.concat({ram(0x894F), ram(0x8B8C+slot), ram(0xD3B0)}, " "))
  end
  at(1600, function()
    bag()
    if ram(0x894F) ~= slot or ram(0x8B8C+slot) ~= 58 or ram(0x8C0C+slot) ~= 0 then
      return fail("missing ordinary Speech Seed")
    end
    if blessed then set(0x8C0C+slot, 0x80) end
    if reaction then
      -- Move the existing Bean Bandit beside Shiren on the same floor.
      local i = 15
      local src = 0x945F + ram(0x85B5+i) + 64*ram(0x85C9+i)
      local dest = 0x945F + 21 + 64*17
      if ram(0x85A1+i) ~= 56 or ram(src) ~= i or ram(dest) ~= 0x80 then
        return fail("unexpected Bean Bandit or occupied tile")
      end
      set(src, 0x80)
      set(dest, i)
      set(0x85B5+i, 21)
      set(0x85C9+i, 17)
    end
  end)

  -- Leave both natural draws (#15 and blessed #24) alone. For the other
  -- blessed case, set only the low bit and let the game reroll normally.
  hook(0x4F57A0, function() log("flags", ram(0xD271)) end)
  hook(0x4F57AC, function()
    if phase == "fallback" then set(0, ram(0) | 1) end
    log("blessing", ram(0))
  end)
  local choosing = false
  hook(0x4F57BE, function() choosing = true end)
  hook(0xC3F6D1, function()
    if not choosing then return end
    -- Supply a random byte before the game's scaling to 0..22.
    if number and number ~= 15 then
      local byte = ((2*number-1)*128)//23
      if number == 1 then byte = 0 elseif number == 23 then byte = 255 end
      set(0, byte)
    end
    log("draw", ram(0))
  end)
  hook(0x4F57C2, function()
    choosing = false
    log("index", ram(0))
  end)
  hook(0xC28750, function()
    if reaction then set(0, reaction) end
    log("reaction", ram(0))
  end)
  hook(0xC4BFFB, function()
    if now() > 1950 then log("sound", emu.getState()["cpu.a"] & 0xFFFF) end
  end)
  for _, t in ipairs({1000,1170,1340,1770,1860,1960,2180,2400}) do press(t, "a") end
  press(1640, "x")
  if number == 1 or number == 24 then
    shot(1830, "seed", 25,46,152,16)
    shot(1910, "drink", 199,45,45,66)
  end
  local function message(t, name) shot(t, name, 15,180,225,34) end
  if number then
    message(2140, "title")
    message(2310, "setup")
  end
  message(2460, "punchline")
  if reaction then
    at(2500, function()
      log("enemy", ram(0x85F1+15) .. " " .. ram(0x8731+15))
    end)
    press(2620, "a")
    message(number == 4 and 2640 or 2700, "reaction")
    if number == 2 then
      press(2840, "a")
      message(2940, "exp")
    elseif number == 4 then
      message(2750, "attack")
    end
  elseif number == 17 then
    press(2620, "a")
    message(2700, "last")
  end
  local stop = number == 2 and 3110 or (reaction or number == 17) and 2850 or 2600
  at(stop-10, bag)
  return stop
end
