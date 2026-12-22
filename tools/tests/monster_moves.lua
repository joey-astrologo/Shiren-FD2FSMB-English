-- Impasse Valley 1F, Spinning Polygon through Teasing Monkey.
return function(phase,press,shot,hook,ram,log,fail,now)
  local function set(a,v) emu.write(a,v,emu.memType.snesWorkRam) end
  local function at(t,fn)
    emu.addEventCallback(function() if now()==t then fn() end end,emu.eventType.endFrame)
  end
  local function record(key,...) log(key,table.concat({...}," ")) end
  local function message(t,name) shot(t,name,15,180,225,34) end
  local function square(x,y) return 0x945F+x+64*y end
  local function floor(x) return 0x9EDF+x+64*17 end
  local function turn() return ram(0xD3B0) end

  local test,n=phase:match("^(%a+)(%d*)$")
  local rank=tonumber(n) or 1
  local family,x=table.unpack(assert(({
    polygon={39,19},ant={41,18},roid={42,17},drem={43,21},haboon={44,17},
    puffer={202,19},staff={203,19},pot={203,19},bronze={203,19},todo={203,19},
    sneak={205,17},monkey={206,17},close={206,21}
  })[test]))
  local actor=16
  local guard=test=="bronze" or test=="todo"
  local item=({staff=124,pot=192,bronze=23,todo=36})[test]
  local spawned=false
  hook(0xC200E1,function()
    if now()>=1500 or ram(0)~=34 or ram(1)~=14 or ram(3)~=57 then return end
    if spawned or ram(4)~=1 then return fail("unexpected Kid Tengu spawn") end
    spawned=true
    set(0,x) set(1,17) set(3,family) set(4,rank)
  end)
  hook(0x4A4680,function() record("damage",ram(0),ram(2)) end)
  if item then
    hook(0xC30295,function()
      if now()>=1500 then return end
      if ram(0)==175 then
        set(0,item) set(1,guard and 0 or 4) set(2,0)
      elseif guard and ram(0)==97 then
        set(0,124) set(1,4) set(2,0)
      end
    end)
  end
  at(1602,function()
    local src,dst=square(34,14),square(x,17)
    if not spawned or ram(src)~=actor or ram(dst)~=128 or ram(0x85B5+actor)~=x
       or ram(0x85C9+actor)~=17 or ram(0x85C8)~=20 or ram(0x85DC)~=17
       or ram(0x85A1+actor)~=family or ram(0x8619+actor)~=rank then
      return fail("unexpected encounter")
    end
    set(src,128) set(dst,actor)
    for i=0,18 do if i~=actor then set(0x86E1+i,140) end end
    set(0x8731+actor,0)
    set(0x8604,200) set(0x8618,200)
    if item then
      if ram(0x894F)~=119 or ram(0x8B8C+119)~=item then return fail("unexpected item") end
      if guard then
        -- Give both shield trials the same generated four-charge staff.
        local tile=0x9EDF+20+64*16
        if ram(tile)~=125 or ram(0x8950)~=255 then return fail("missing staff") end
        set(tile,128) set(0x8950,125)
      end
      emu.write(0xB16800+(guard and 124 or item),1,emu.memType.snesMemory)
    end
    record("spawn",family,rank,x,ram(0x876D+actor))
  end)
  local function position()
    local a,b=ram(0x85B5+actor),ram(0x85C9+actor)
    local c,d=ram(0x85C8),ram(0x85DC)
    if ram(square(a,b))~=actor or ram(square(c,d))~=19 then return fail("bad collision map") end
    record("position",turn(),c,d,a,b,ram(0x87BD+actor),ram(0x8604))
  end
  for _,t in ipairs({1000,1170,1340}) do press(t,"a") end
  if guard then
    press(1640,"x") press(1770,"a") press(1860,"a") press(1950,"a")
  else
    press(1750,"a")
  end
  if test=="polygon" then
    local function hunger()
      record("hunger",turn(),ram(0x8943)+256*ram(0x8944),ram(0x8945)+256*ram(0x8946))
    end
    press(2150,"a") message(2260,"attack") at(2310,hunger)
    press(2340,"a") message(2370,"hit") at(2380,hunger)
    message(2470,"hunger") at(2500,hunger)
    return 2520
  elseif test=="ant" then
    at(1650,position) at(2010,position)
    if rank<3 then
      press(2150,"a") message(2260,"attack") at(2300,position)
      return 2320
    end
    message(1910,"attack")
    return 2040
  elseif test=="roid" then
    local function traps()
      position()
      record("traps",ram(floor(17)),ram(floor(18)),ram(floor(19)))
    end
    for t=2150,3100,190 do press(t,"a") end
    at(1650,traps) at(1910,traps) at(2630,traps) at(3210,traps)
    message(2820,"attack") message(2940,"hit") message(3010,"reply") message(3130,"second")
    return 3240
  elseif test=="drem" then
    -- Select knockback only. The game resolves distance, damage and the dropped item.
    hook(0xC217A9,function() set(0,0) log("roll",ram(0)) end)
    local function push()
      position()
      record("food",ram(0x894F),ram(0x8B8C+119),ram(floor(16)),ram(floor(17)),
             ram(floor(18)),ram(floor(19)))
    end
    at(1650,push) message(1800,"hit") message(1940,"push") at(2000,push)
    return 2030
  elseif test=="puffer" then
    local function hp() record("hp",ram(0x8604),ram(0x8618)) end
    message(1910,"attack") at(2100,hp) press(2150,"a") message(2180,"hit")
    at(2190,hp) message(2260,"glow")
    return 2310
  elseif family==203 then
    local function inventory()
      local slot=guard and 125 or 119
      record("item",ram(0x8971),ram(guard and 0x8950 or 0x894F),ram(floor(19)),
             ram(0x8B8C+slot),ram(0x8C8C+slot))
    end
    message(guard and 2070 or 1910,"attack") at(2100,inventory)
    press(2150,"a")
    if not guard then message(2180,"hit") end
    message(2260,"attempt") at(2300,inventory)
    if test=="todo" or phase=="staff2" or phase=="pot1" then return 2320 end
    press(2340,"a") message(2440,"damage") at(2450,inventory)
    return 2480
  else
    at(1650,position) at(1910,position) press(2150,"a") at(2300,position)
    if test=="close" then
      message(1820,"hit")
      return 2320
    end
    press(2340,test=="haboon" and "a" or "left")
    at(2500,position)
    if test~="monkey" then message(2440,"attack") end
    return 2520
  end
end
