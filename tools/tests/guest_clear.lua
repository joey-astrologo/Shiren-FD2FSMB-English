-- The guest replay has already entered the selected dungeon. Shorten the
-- trip to its last stairs without supplying an exit, victory flag or mark.
return function(phase, press, shot, hook, ram, log, at, stairs)
  local function set(addr,value) emu.write(addr,value,emu.memType.snesWorkRam) end
  local function floorState()
    return table.concat({ram(0xD5EE),ram(0xD5EC),ram(0xD5F2),ram(0xD5F9),ram(0x8640)}," ")
  end
  local t = phase:match("_2_%d$") and 4350 or 3400
  at(t,function()
    local route = ram(0xD5EE)
    local last = ({[9]=10,[22]=5,[33]=99,[34]=99,[35]=99,[36]=99,
                   [48]=5,[49]=5,[50]=10,[51]=5,[52]=3})[route] or 30
    if route==41 then last=ram(0xD5F2)+8 end
    log("start",floorState())
    if phase=="near_floor_1_1" then last=98 end
    set(0xD5EC,last) set(0xD5F2,last) set(0xD5FE,last)
    if route==36 then set(0x8640,phase=="near_level_1_1" and 98 or 99) end
    for j=0,18 do set(0x86E1+j,180) end
    stairs(t+80)
  end)
  hook(0x479440,function() log("exit",floorState()) end)
  hook(0x471EA0,function() log("victory",floorState()) end)
  hook(0x471EDB,function() log("mark",emu.getState()["cpu.x"].." "..(emu.getState()["cpu.a"]&255)) end)
  hook(0x465330,function() log("practice",emu.getState()["cpu.a"]&65535) end)
  -- Log Marsh always blows a gust on the first move. Dismiss the
  -- message before confirming the stairs.
  local gust = phase=="win_5_3"
  if gust then
    shot(t+160,"gust",15,181,225,32)
    press(t+230,"a")
  end
  local confirm = t+(gust and 560 or 230)
  shot(confirm-70,"stairs",18,44,60,34)
  press(confirm,"a")
  if phase:match("^near_") then shot(confirm+500,"next_floor",13,14,84,17) end
  at(confirm+610,function() log("home",floorState()) end)
  return confirm+670
end
