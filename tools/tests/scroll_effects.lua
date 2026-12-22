-- Read ordinary scrolls on a private Impasse Valley journal.
return function(phase,press,shot,hook,ram,log,fail,now)
  local test,n=phase:match("^(%a+)(%d*)$")
  local kind=assert(({big=89,air=90,lock=91,control=91,rewind=92,trap=93,
                      broke=94,hungry=94,drained=94,fast=95,sleep=96,power=97,wipe=98})[test])
  local combat=test=="air" or test=="control" or kind>=95
  local other=test=="lock" and 175 or 180
  local function set(a,v) emu.write(a,v,emu.memType.snesWorkRam) end
  local function at(t,fn)
    emu.addEventCallback(function() if now()==t then fn() end end,emu.eventType.endFrame)
  end
  local function record(key,...) log(key,table.concat({...}," ")) end
  local function message(t,name) shot(t,name,15,180,225,34) end
  local function bag()
    record("bag",ram(0x894F),ram(0x8950),ram(0x8B8C+119),ram(0x8B8C+125),ram(0x8C8C+125))
  end
  local function money() return ram(0x893F)+256*ram(0x8940)+65536*ram(0x8941) end
  local function condition()
    record("condition",ram(0x8604),ram(0x893D),ram(0x8943)+256*ram(0x8944),money())
  end
  local function location()
    record("location",ram(0xD5F2),ram(0x85C8),ram(0x85DC),ram(0x8604),money())
  end
  local function stairs()
    local p=21+64*17
    if ram(0x945F+p)~=128 or ram(0x9EDF+p)~=128 then return fail("stairs occupied") end
    set(0x9EDF+p,0x83)
  end
  local function move(i,x)
    local src=0x945F+ram(0x85B5+i)+64*ram(0x85C9+i)
    local dst=0x945F+x+64*17
    if ram(0x85A1+i)~=1 or ram(src)~=i or ram(dst)~=128 or ram(0xA95F+x+64*17)~=1 then
      return fail("unexpected Mamul or room")
    end
    set(src,128) set(dst,i) set(0x85B5+i,x) set(0x85C9+i,17) set(0x87BD+i,1)
    set(0x85F1+i,100) set(0x8605+i,100) set(0x8731+i,0) set(0x86E1+i,0)
  end
  local function battle()
    record("battle",ram(0xD3B0),ram(0x8604),ram(0x85FC),ram(0x86EC),ram(0x8778),
           ram(0x8997),ram(0x8654),ram(0x945F+21+64*17))
  end
  local function monsters()
    for i=10,18 do
      record("monster",i,ram(0x87BD+i),ram(0x85F1+i),ram(0x86E1+i),ram(0x876D+i))
    end
  end
  local original={}
  local function traps()
    local added,kept=0,0
    for a=0x9EDF,0xA95E do
      if ram(a)>=0xC0 then
        if original[a]==ram(a) then kept=kept+1
        else added=added+1 original[a]=ram(a) end
      end
    end
    record("traps",added,kept)
  end

  hook(0xC30295,function()
    if now()>=1590 then return end
    if ram(0)==175 then set(0,kind) set(1,0) set(2,0)
    elseif ram(0)==97 then set(0,other) set(1,test=="big" and tonumber(n) or 4) set(2,0) end
  end)
  hook(0x4A4680,function() record("damage",ram(0),ram(2)) end)
  at(1602,function()
    local tile=0x9EDF+20+64*16
    if ram(0x85C8)~=20 or ram(0x85DC)~=17 or ram(0xD5EE)~=10 or ram(0xD5F2)~=1
       or ram(0x894F)~=119 or ram(0x8950)~=255 or ram(tile)~=125
       or ram(0x8B8C+119)~=kind or ram(0x8B8C+125)~=other then
      return fail("unexpected starting floor or inventory")
    end
    set(tile,128) set(0x8950,125)
    for _,i in ipairs({kind,other}) do emu.write(0xB16800+i,1,emu.memType.snesMemory) end
    for i=0,18 do set(0x86E1+i,140) end
    if combat then
      move(11,21)
      if test=="air" then move(13,19) set(0x862C,tonumber(n)) set(0x8640,tonumber(n)) end
      set(0x8604,150) set(0x8618,150)
      battle() monsters()
    end
    if test=="big" then set(0x8C8C+125,tonumber(n)) end
    if test=="rewind" then stairs() end
    if test=="trap" then traps() end
    if test=="lock" then log("mouth",ram(0x8794)) end
    if kind==94 then
      set(0x8604,5)
      if test~="broke" then set(0x893F,80) end
      if test=="hungry" then set(0x8943,0) set(0x8944,0)
      elseif test=="drained" then set(0x893D,1) end
      condition()
    end
    bag()
  end)
  for _,t in ipairs({1000,1170,1340}) do press(t,"a") end
  if test=="rewind" then
    press(1650,"right") press(1840,"a")
    -- Change HP and money after the game has recorded the start of 2F.
    at(2460,function() location() set(0x8604,5) set(0x893F,47) end)
    at(2500,location)
    press(2540,"x") press(2670,"a") press(2760,"a") press(2850,"a")
    shot(2810,"menu",23,46,166,32)
    message(2970,"rewind")
    at(3630,function() location() bag() end)
    press(3700,"x") press(3820,"a")
    shot(3910,"restored",23,46,166,16)
    return 3960
  end
  press(1640,"x") press(1770,"a") press(1860,"a") press(1950,"a")
  shot(1910,"menu",23,46,166,32)
  if test=="big" then
    press(2070,"down") press(2160,"a")
    message(2300,"read") press(2360,"a") message(2430,"capacity")
    at(2500,bag)
    return 2550
  end
  at(1955,function()
    bag()
    if combat then battle() monsters() end
    if test=="trap" then traps() end
    if kind==94 then condition() end
  end)
  if test=="lock" then
    message(2140,"sealed")
    press(2310,"x") press(2430,"a") press(2530,"a") press(2620,"a")
    message(2690,"blocked")
    local function food() record("food",ram(0xD5F2),ram(0x8794),ram(0x894F),ram(0x8B8C+125)) end
    at(2820,food) at(2850,stairs) press(2920,"right") press(3080,"a")
    at(3660,food)
    press(3770,"x") press(3890,"a") press(3990,"a") press(4100,"a")
    message(4180,"eat") at(4250,food)
    return 4320
  elseif test=="air" then
    message(2300,"first") press(2360,"a")
    -- Both damage lines scroll together. Keep all 27 rows of lettering
    -- before the first line leaves the window.
    shot(2381,"both",15,180,225,34,27)
    return 2395
  elseif test=="trap" then
    message(2140,"traps")
  elseif kind==94 then
    message(2210,"heal") press(2360,"a") message(2430,"relief")
  elseif test=="fast" then
    message(2050,"speed") message(2180,"attack") at(2280,battle)
  elseif test=="sleep" then
    message(2270,"read") at(2280,battle)
    press(2320,"wait",50)
    at(2366,battle) at(2560,battle) message(2510,"awake")
  elseif test=="power" or test=="control" then
    message(2045,"read") press(2360,"a") message(2410,"hit") at(2560,battle)
  elseif test=="wipe" then
    message(2330,"reward") at(2520,battle)
  end
  return 2600
end
