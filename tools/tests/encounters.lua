-- Private Impasse Valley 1F. Use normal actions after setting up each encounter.
return function(phase,press,shot,hook,ram,log,fail,now)
  local function set(a,v) emu.write(a,v,emu.memType.snesWorkRam) end
  local function at(t,fn)
    emu.addEventCallback(function() if now()==t then fn() end end,emu.eventType.endFrame)
  end
  local function record(key,...) log(key,table.concat({...}," ")) end
  local function message(t,name) shot(t,name,15,180,225,34) end
  local function square(x,y) return 0x945F+x+64*y end
  local function turn() return ram(0xD3B0) end
  for _,t in ipairs({1000,1170,1340}) do press(t,"a") end
  hook(0x4A4680,function() record("damage",ram(0),ram(2)) end)

  if phase=="nduba" then
    -- Spawn the disguised floor item instead of constructing a visible foe.
    hook(0xC30295,function()
      if now()<1500 and ram(0)==97 then set(0,231) set(1,10) set(2,0) end
    end)
    local function reveal()
      record("reveal",ram(0x9EDF+20+64*16),ram(0x8B8C+125),ram(square(20,16)),
             ram(0x85A1+9),ram(0x894F),ram(0x8950),ram(0x85C8),ram(0x85DC),ram(0x8604))
    end
    at(1670,reveal) press(1750,"up") message(1780,"reveal") message(1910,"ambush")
    at(2000,reveal)
    return 2100
  end

  local test,n=phase:match("^([a-z_]+)(%d*)$")
  -- Family and starting column on row 17. Shiren starts at column 20.
  local family,x=table.unpack(assert(({
    staff_gyazar={3,21},staff_mamul={1,21},plain_pull={11,22},anchor_pull={11,22},
    kigni={12,18},honey={13,19},iron={16,18},tauros={21,19},rabbit={22,18},musha={23,21}
  })[test]))
  local rank=tonumber(n) or 1
  if test=="iron" then x,rank=20-rank,1 end -- suffix gives distance
  local actor,other=16,17
  local staff=test=="staff_gyazar" or test=="staff_mamul"
  local pull=family==11
  local spawned=false
  hook(0xC200E1,function()
    if now()>=1500 or ram(0)~=34 or ram(1)~=14 or ram(3)~=57 then return end
    if spawned or ram(4)~=1 then return fail("unexpected Kid Tengu spawn") end
    spawned=true
    set(0,x) set(1,17) set(3,family) set(4,rank)
  end)
  if staff or pull then
    hook(0xC30295,function()
      if now()<1500 and ram(0)==175 then
        set(0,staff and 124 or 23) set(1,staff and 4 or 0) set(2,0)
      end
    end)
    press(1640,"x") press(1770,"a") press(1860,"a") press(1950,"a")
  else
    press(1750,"a")
  end
  at(1602,function()
    local src,dst=square(34,14),square(x,17)
    if not spawned or ram(src)~=actor or ram(dst)~=128 or ram(0x85B5+actor)~=x
       or ram(0x85C9+actor)~=17 or ram(0x85C8)~=20 or ram(0x85DC)~=17
       or ram(0x85A1+actor)~=family or ram(0x8619+actor)~=rank then
      return fail("unexpected encounter")
    end
    set(src,128) set(dst,actor)
    record("spawn",family,rank,x,ram(0x8731+actor))
    for i=0,18 do if i~=actor then set(0x86E1+i,140) end end
    set(0x8731+actor,0) -- awake for the first action
    set(0x8604,60) set(0x8618,60)
    if staff then
      emu.write(0xB16800+124,1,emu.memType.snesMemory)
    elseif pull then
      -- Start inside the east wall, hidden and facing west as at CPU $C2:6D14.
      if ram(0x87BD+actor)~=0xB0 then return fail("missing wall") end
      set(0x8745+actor,255) set(0x8709+actor,255) set(0x85DD+actor,4)
      if test=="anchor_pull" then
        set(0x8C0C+119,ram(0x8C0C+119)|0x20) set(0x8F0C+119,20)
      end
    elseif test=="rabbit" or test=="kigni" then
      -- Put an injured Bean Bandit one square west of the active monster.
      local old=square(ram(0x85B5+other),ram(0x85C9+other))
      if ram(old)~=other or ram(dst-1)~=128 or ram(0x85A1+other)~=56 then
        return fail("unexpected Bandit position")
      end
      set(old,128) set(dst-1,other)
      set(0x85B5+other,17) set(0x85C9+other,17) set(0x87BD+other,ram(0x87BD+actor))
      set(0x85F1+other,1) set(0x8605+other,120)
    elseif test=="honey" then
      set(0x862C,10) set(0x8640,10)
    elseif test=="musha" then
      set(0x85F1+actor,1)
    end
  end)
  if staff then
    local function seal()
      record("seal",ram(0x8B8C+119),ram(0x8C8C+119),ram(0x85F1+actor),ram(0x8781+actor))
    end
    at(1620,seal) at(1980,seal)
    message(2020,"wave") message(2150,"attack")
    return 2180
  elseif pull then
    -- Match the same successful roll on turn two with and without Anchor.
    hook(0x4AB2A0,function()
      if now()==2212 then set(0,86) log("roll",ram(0)) end
    end)
    local function position()
      record("position",ram(0x8971),ram(0x85C8),ram(0x85DC),ram(0x897C),ram(0x8709+actor))
    end
    message(2070,"shield") at(2120,position)
    press(2190,"a") message(2270,"pull") press(2380,"a")
    at(2500,position) press(2570,"left") at(2690,position)
    if test=="plain_pull" then
      message(2480,"grab") message(2615,"blocked") message(2670,"attack")
    end
    return 2730
  elseif test=="kigni" then
    local function promotion()
      record("promotion",ram(0x8619+actor),ram(0x85F1+actor),ram(0x85F1+other),ram(0x8604))
    end
    at(1650,promotion) at(1900,promotion)
    message(1910,"attack") press(2190,"a") message(2270,"defeat")
    press(2380,"a") message(2480,"promotion")
    return 2550
  elseif test=="honey" then
    local function level() record("level",ram(0x862C),ram(0x8640)) end
    at(1650,level) message(1910,"attack")
    press(2190,"a") message(2240,"hit") message(2270,"dance")
    press(2380,"a") message(2480,"level") at(2500,level)
    return 2550
  elseif test=="iron" then
    local function reach()
      record("reach",turn(),ram(0x85B5+actor),ram(0x85C9+actor),ram(0x8604))
    end
    at(1650,reach) at(1910,reach)
    if phase=="iron3" then
      press(2190,"a") message(2320,"attack") at(2330,reach)
      return 2370
    end
    message(1910,"attack")
    return 2010
  elseif test=="tauros" then
    message(1910,"critical") press(2190,"a") message(2240,"hit") message(2270,"ordinary")
    return 2360
  elseif test=="rabbit" then
    local function target()
      local bx,by=ram(0x85B5+other),ram(0x85C9+other)
      record("target",ram(0x85F1+other),ram(0xD420+other),ram(0x876D+other),bx,by,ram(square(bx,by)))
    end
    at(1650,target) message(1910,"spell") at(2020,target)
    return 2100
  elseif test=="musha" then
    local function form()
      record("form",turn(),ram(0x85A1+actor),ram(0x8619+actor),ram(0x85F1+actor),ram(square(21,17)))
    end
    at(1650,form) message(1910,"hit") message(2270,"defeat") message(2480,"level")
    for t=2190,3330,190 do press(t,"a") end
    at(2470,form) at(3050,form) at(3250,form)
    message(3410,"ghost")
    return 3500
  end
end
