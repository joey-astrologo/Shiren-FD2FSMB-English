-- Use the same Mamul and room for sword strikes and shield reactions.
return function(phase, press, shot, hook, ram, log, fail, now)
  local gear, slots, mask, draws, pages, mode =
    phase:match("^hex_(%a+)_([NHSDBMLE]+)_(%d+)_(%x+)_(%d)_(%a+)$")
  assert(gear and #slots <= 8 and #draws == 12)
  local sword, actor = gear == "sword", 16
  local item, swing = sword and 3 or 23, sword and 2170 or 1950
  local function set(addr, value) emu.write(addr,value,emu.memType.snesWorkRam) end
  local function record(key, values) log(key,table.concat(values," ")) end
  local function acc() return emu.getState()["cpu.a"] & 255 end
  local ids = sword and {H=40,S=28,D=29,B=30,M=31,L=34,E=33}
                      or {H=35,S=23,D=24,B=25,M=26,L=29,E=28}
  -- Mask and five-bit draws are in the order Sleep, Daze, Blind, Mirage, Slow, Seal.
  local routines = sword and {0x4A7180,0x4A71C0,0x4A7200,0x4A7240,0x4A7300,0x4A72C0}
                          or {0x4F4B00,0x4F4B40,0x4F4B80,0x4F4BC0,0x4F4C80,0x4F4C40}
  local order = {0,1,2,3,5,4}
  for i,pc in ipairs(routines) do
    local count = (sword and 0x47ED00 or 0x47EE00) + 32*order[i]
    hook(count,function() record("count",{i,acc()}) end)
    -- Override only the bit tested after each native RNG call.
    hook(count+8,function()
      local bit = (tonumber(mask) >> (i-1)) & 1
      if mode ~= "native" then set(0xB6,(ram(0xB6) & 0xFE) | bit) end
      record("gate",{i,ram(0xB6) & 1})
    end)
    hook(pc+4,function() record("limit",{i,acc()}) end)
    hook(pc+14,function()
      local roll = tonumber(draws:sub(2*i-1,2*i),16)
      assert(roll <= 31)
      if mode ~= "native" then set(0xB6,(ram(0xB6) & 0xE0) | roll) end
      record("chance",{i,ram(0),ram(0xB6) & 31})
    end)
    hook(pc+(i>4 and 44 or 46),function()
      local values = {i}
      for _,base in ipairs({0x86E1,0x86B9,0x86A5,0x86CD,0x876D,0x8781}) do
        values[#values+1] = ram(base+actor)
      end
      record("result",values)
    end)
  end
  local spawned = false
  hook(0xC200E1,function()
    if now() >= 1500 or ram(0) ~= 34 or ram(1) ~= 14 or ram(3) ~= 57 then return end
    if spawned or ram(4) ~= 1 then return fail("unexpected Kid Tengu spawn") end
    spawned = true
    set(0,21) set(1,17) set(3,1) set(4,1)
  end)
  hook(0xC30295,function()
    if now() < 1500 and ram(0) == 175 then set(0,item) set(1,sword and 6 or 2) set(2,0) end
  end)
  hook(0xC228B8,function()
    if now() < swing or (emu.getState()["cpu.x"] & 255) ~= (sword and actor or 19) then return end
    local limit = ram(1)
    set(0,mode == "miss" and limit or limit-1)
    record("accuracy",{limit,ram(0)})
  end)
  hook(0x4A4680,function() record("damage",{ram(0),ram(2)}) end)
  emu.addEventCallback(function()
    local t = now()
    if t == 1602 then
      local origin, dest = 0x945F+34+64*14, 0x945F+21+64*17
      local s = ram(0x894F)
      if not spawned or ram(origin) ~= actor or ram(dest) ~= 128 or s ~= 119
         or ram(0x8B8C+s) ~= item or ram(0x85A1+actor) ~= 1
         or ram(0x85C8) ~= 20 or ram(0x85DC) ~= 17 then return fail("unexpected setup") end
      set(origin,128) set(dest,actor)
      if slots ~= "N" then
        set(0x8C0C+s,0x28)
        for i=1,#slots do set(0x8F0C+s+128*(i-1),ids[slots:sub(i,i)]) end
      end
      for i=0,18 do set(0x86E1+i,100) end
      set(0x85F1+actor,200) set(0x8605+actor,200)
    elseif t == swing-50 then
      set(0x86E1+actor,0) set(0x8731+actor,0)
    elseif t == (sword and 2130 or 1970) then
      local s = ram(sword and 0x8970 or 0x8971)
      if s ~= 119 then return fail("wrong equipment") end
      record("gear",{s,ram(0x8B8C+s),ram(0x8C8C+s),ram(0x87BC),ram(0xD433) & 128})
      for i=1,8 do log("seal",ram(0x8F0C+s+128*(i-1))) end
    end
  end,emu.eventType.endFrame)
  for _,t in ipairs({1000,1170,1340}) do press(t,"a") end
  press(1640,"x") press(1770,"a") press(1860,"a") press(1950,"a")
  if sword then press(swing,"a") end
  shot(swing+80,"strike",15,180,225,34)
  for i=1,tonumber(pages) do
    local t = swing+190*i
    -- At +36 the last two rows can still be scrolling into view.
    press(t,"a") shot(t+48,"effects"..i,15,180,225,34)
  end
  return swing+190*tonumber(pages)+120
end
