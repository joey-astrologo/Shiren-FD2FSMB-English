-- Hiding through Todo on a private Impasse Valley 1F journal.
return function(phase,press,shot,hook,ram,log,fail,now)
  local kind=assert(({
    hide=181,control=181,divide=182,last=182,strong=183,cap=183,back=185,
    weak=187,zero=187,hand=188,free=188,hand1=188,worn=188,stuck=188,
    bottom=189,monster=190,change=191,todo=193,plain=193
  })[phase])
  local power=({cap=5,weak=7})[phase] or 3
  local spaces=(phase=="last" or phase=="hand1") and 1 or 4
  local equipped=phase=="worn" or phase=="stuck"
  local stairs=kind==183 or kind==187 or phase=="hand"
  local function set(a,v) emu.write(a,v,emu.memType.snesWorkRam) end
  local function mem(a) return emu.read(a,emu.memType.snesMemory) end
  local function at(t,fn)
    emu.addEventCallback(function() if now()==t then fn() end end,emu.eventType.endFrame)
  end
  local function record(key,...) log(key,table.concat({...}," ")) end
  local function message(t,name) shot(t,name,15,180,225,34) end
  local function contents(t,name,n) shot(t,name,24,46,153,16*n) end
  local ahead=0x9EDF+21+64*17
  local function bag()
    record("bag",ram(0x894F),ram(0x8950),ram(0x8951),ram(0x8B8C+119),ram(0x8C8C+119),ram(0x8E0C+119))
  end
  local function item(i)
    record("item",i,ram(0x8B8C+i),ram(0x8C0C+i),ram(0x8C8C+i),ram(0x8D8C+i),ram(0x8E0C+i),ram(0x8F0C+i))
  end
  local function hand()
    record("hand",ram(0xD3B0),mem(0xB57F10),mem(0xB57F11),mem(0xB57F12),ram(0x8970))
  end
  local function position()
    record("position",ram(0xD3B0),ram(0x85C8),ram(0x85DC),ram(0x85C0),ram(0x85D4),ram(0x8604))
  end
  local function health() record("health",ram(0x8604),ram(0x893D),ram(0x86A5+19)) end
  -- Substitute only the starting food and a floor item during level generation.
  hook(0xC30295,function()
    if now()>1590 then return end
    if ram(0)==175 then set(0,kind) set(1,spaces) set(2,0)
    elseif ram(0)==97 then set(0,3) set(1,power) set(2,0) end
  end)
  if kind==190 then
    hook(0xC200E1,function()
      if now()>1602 then record("spawn",ram(0),ram(1),ram(3),ram(4)) end
    end)
  end
  at(1602,function()
    local tile=0x9EDF+20+64*16
    if ram(0x85C8)~=20 or ram(0x85DC)~=17 or ram(0x894F)~=119 or ram(0x8950)~=255
       or ram(tile)~=125 or ram(0x8B8C+125)~=3 or ram(ahead)~=128 or ram(0xD5F2)~=1 then
      return fail("unexpected starting inventory or floor")
    end
    set(tile,128)
    set(phase=="todo" and ahead or 0x8950,125)
    set(0x8C0C+125,phase=="stuck" and 0x68 or 0x28)
    set(0x8F0C+125,28) set(0x8D8C+125,1) -- identified, sealed Katana
    emu.write(0xB16800+kind,1,emu.memType.snesMemory)
    for i=0,18 do set(0x86E1+i,140) end
    if equipped then
      -- Equip the Katana and move a separate weapon into slot three for insertion.
      local found
      for a=0x9EDF,0xA95E do
        if ram(a)==124 then
          if found then return fail("duplicate floor item") end
          found=a
        end
      end
      if not found or ram(0x8B8C+124)~=13 then return fail("missing Drain Buster") end
      set(found,128) set(0x8951,124) set(0x8970,125)
    end
    if kind==181 then
      local i=11
      local src=0x945F+ram(0x85B5+i)+64*ram(0x85C9+i)
      local dst=0x945F+19+64*17
      if ram(src)~=i or ram(dst)~=128 or ram(0x85A1+i)~=1 then return fail("bad Mamul") end
      set(src,128) set(dst,i) set(0x85B5+i,19) set(0x85C9+i,17) set(0x87BD+i,1)
      set(0x86E1+i,0) set(0x8731+i,0)
      position()
    elseif kind==185 then
      set(0x8604,3) set(0x893D,2) set(0x86A5+19,25) health()
    elseif kind==193 then
      record("tile",ram(ahead))
    end
    bag() item(125)
  end)
  for _,t in ipairs({1000,1170,1340}) do press(t,"a") end
  if phase~="control" then
    press(1640,"x") press(1770,"a") press(1860,"a") press(1950,"down")
    shot(1990,"action",199,45,45,82)
  end
  press(2020,"a")
  at(2370,bag)
  if kind==181 then
    at(2090,position) at(2400,position)
    message(2160,phase)
    return 2420
  elseif kind==185 then
    at(2060,health)
    message(2100,"heal") press(2170,"a") message(2250,"recover")
    return 2400
  elseif kind==190 then
    message(2100,"push")
    -- Sample both lines after the damage appears and before the next attacker.
    for i,t in ipairs({2140,2185,2230,2300}) do message(t,"attack"..i) end
    at(2370,function() record("hp",ram(0x8604)) end)
    return 2400
  elseif kind==193 then
    message(2160,"steal")
    at(2370,function() record("tile",ram(ahead)) item(125) end)
    return 2400
  end
  press(2100,"down")
  if equipped then press(2150,"down") end
  press(2200,"a")
  message(2240,"insert")
  at(2370,function()
    item(125)
    if phase=="divide" then item(118) end
    if kind==188 then hand() end
  end)
  press(2500,"a")
  if kind==188 then
    message(2390,"trap")
    at(2660,hand)
    if phase=="free" then
      press(2710,"x") press(2810,"a") press(2990,"b") press(3090,"b")
      press(3240,"wait",242)
      at(3476,hand) at(3482,hand)
      message(3520,"released")
      press(3690,"x") press(3780,"a")
      contents(3880,"inventory",1)
      return 3900
    end
  else
    contents(2560,"inside",phase=="divide" and 2 or 1)
  end
  if not stairs then return 2700 end
  for _,t in ipairs({2760,2840,2920,3000}) do press(t,"b") end
  at(3050,function()
    if ram(ahead)~=128 then return fail("stairs would replace an item") end
    set(ahead,0x83)
  end)
  press(3110,"right") press(3260,"a")
  press(3950,"x") press(4060,"a") press(4160,"a") press(4250,"a")
  contents(4370,"upstairs",1)
  at(4380,function()
    record("floor",ram(0xD5F2)) bag() item(125)
    if kind==188 then hand() end
  end)
  return 4400
end
