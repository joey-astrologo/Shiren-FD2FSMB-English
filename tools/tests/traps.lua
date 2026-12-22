-- Trapper Bracer on a private 1F journal. Use the normal Set command,
-- generated trap list, edit timer, enemy turns and floor update routines.
return function(phase, press, shot, hook, ram, log, fail, now)
  local function set(a,v) emu.write(a,v,emu.memType.snesWorkRam) end
  local function flag(i) return emu.read(0xB17F54+i,emu.memType.snesMemory) end
  local function at(t,callback)
    emu.addEventCallback(function() if now()==t then callback() end end,emu.eventType.endFrame)
  end
  local function go(keys)
    for t,key in pairs(keys) do press(t,key) end
  end
  local function message(t,name) shot(t,name,15,180,225,34) end
  local floor = 0x9EDF+20+64*17
  local function state(t)
    at(t,function()
      local third = ram(0x8951)
      log("state",table.concat({ram(0x85C8),ram(0x85DC),ram(0x8604),ram(0xD3B0),
          ram(floor),flag(0),ram(0x8C8C+125),third,
          third<128 and ram(0x8B8C+third) or 255,third<128 and ram(0x8C8C+third) or 0}," "))
    end)
  end
  hook(0xC30295,function()
    if now()>=1500 then return end
    local kind = ram(0)
    if kind~=175 and kind~=97 then return end
    set(0,kind==175 and 149 or 198)
    set(1,kind==175 and 0 or 5)
    set(2,0)
  end)
  at(1602,function()
    local drop = 0x9EDF+20+64*16
    if ram(0x894F)~=119 or ram(0x8B8C+119)~=149 or ram(0x8950)~=255
       or ram(drop)~=125 or ram(0x8B8C+125)~=198 or ram(0x8C8C+125)~=5
       or ram(floor)~=128 then return fail("unexpected bracer, pot or floor") end
    set(drop,128)
    set(0x8950,125)
    for _,v in ipairs({149,198}) do emu.write(0xB16800+v,1,emu.memType.snesMemory) end
    local choices = {}
    for i=0,10 do choices[#choices+1]=ram(0xC196+i) end
    log("traps",table.concat(choices," "))
  end)
  hook(0x4A5298,function() log("selection",ram(0)) end)
  hook(0x4A4F00,function()
    if flag(0)>0 then
      log("tick",table.concat({flag(0),flag(1),flag(2),flag(3),flag(4),ram(floor),ram(0xD3B0)}," "))
    end
  end)
  hook(0xC35BBC,function()
    if now()>=1602 and ram(0)==20 and ram(1)==17 then log("tile",ram(2)) end
  end)

  -- Equip the bracer, press the pot, open Trap > Set.
  go({[1000]="a",[1170]="a",[1340]="a",[1640]="x",[1770]="a",[1860]="a",[1950]="a",
      [2090]="x",[2180]="a",[2250]="down",[2320]="a",[2380]="down",[2460]="a",
      [2760]="x",[2840]="down",[2920]="a",[3070]="a"})
  state(2700)
  if phase=="take" then
    shot(1820,"items",25,46,152,32)
    message(2040,"equipped")
    shot(2420,"push",199,45,45,82)
    message(2580,"created")
    shot(3000,"set",51,69,77,15)
    shot(3180,"actions",16,46,87,32)
    message(3181,"question")
    go({[3350]="a",[3660]="x",[3750]="a"})
    message(3450,"pickup")
    shot(3860,"pots",25,46,152,48)
    state(3860)
    return 3900
  end
  go({[3260]="down",[3350]="a"})
  if phase=="cancel" then
    shot(3300,"edit",16,46,87,32)
    shot(3490,"list",4,48,246,94)
    go({[3570]="b",[3870]="x",[3950]="down",[4030]="a",[4140]="a",
        [4270]="right",[4350]="down",[4450]="a"})
    state(3800)
    shot(4400,"quit",16,46,87,32)
    message(4401,"unchanged")
    state(4600)
    return 4650
  end

  -- Return values are column-major. The list of generated types is row-major.
  local cells = {spring=0,mine=1,pitfall=2,unequip=3,spoil=4,summon=5,
                 large_mine=6,maker=7,log=8,mirage=9,poison=10,destroy=11,
                 last_turn=0,interrupted=1}
  local cell = assert(cells[phase])
  if cell>=6 then press(3460,"right") end
  local row = cell%6
  if row==5 then press(3520,"up")
  else for i=1,row do press(3460+50*i,"down") end end
  shot(3710,"selected",4,48,246,94)
  press(3750,"a")

  if phase=="destroy" then
    message(3840,"broken")
    go({[4020]="x",[4110]="down",[4200]="a"})
    shot(4160,"floor",16,46,74,32)
    message(4270,"empty")
    state(4290)
    return 4320
  end
  if phase=="last_turn" or phase=="interrupted" then
    -- Move the same awake Bean Bandit next to Shiren before confirmation.
    -- Damage and the check for interruption are both native.
    at(3710,function()
      local i = 15
      local src = 0x945F+ram(0x85B5+i)+64*ram(0x85C9+i)
      local dest = 0x945F+21+64*17
      if ram(0x85A1+i)~=56 or ram(0x8731+i)~=0 or ram(src)~=i or ram(dest)~=128 then
        return fail("unexpected Bean Bandit placement")
      end
      set(src,128)
      set(dest,i)
      set(0x85B5+i,21)
      set(0x85C9+i,17)
    end)
    message(3830,"result")
    message(3900,"second_hit")
    go({[4230]="x",[4320]="down",[4400]="a"})
    if phase=="interrupted" then message(4480,"empty")
    else
      press(4530,"a")
      message(4650,"spring")
    end
    state(4670)
    return 4700
  end

  if phase=="pitfall" then message(3900,"working") end
  local result = phase=="pitfall" and 4540 or phase=="maker" and 4100
                 or (phase=="mine" or phase=="large_mine" or phase=="spoil") and 3900
                 or 3850
  message(result,"changed")
  state(result)
  if phase=="log" or phase=="mine" then
    go({[4020]="x",[4110]="down",[4200]="a",[4330]="a"})
    message(4450,"question")
    if phase=="log" then
      go({[4500]="right",[4620]="a"})
      shot(4580,"step",16,46,87,32)
      message(4670,"trigger")
      message(4800,"damage")
      state(4840)
      return 4870
    end
    return 4500
  end
  return result+30
end
