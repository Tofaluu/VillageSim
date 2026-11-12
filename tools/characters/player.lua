-- Player: spiky blue hair, red headband, navy tunic with gold collar, dark-red cape, brown boots.
-- Colours are indices into Endesga 32 (see tools/character_sheet.lua M.E32).
local OUT, SKIN, SKIN_SH = 26, 31, 32
local HAIR, HAIR_HI, HAIR_SH = 18, 19, 17
local BAND = 9
local TUNIC, TUNIC_SH, TRIM = 24, 25, 12
local CAPE = 8
local BOOT, BOOT_HI = 6, 5
local BELT, BUCKLE = 6, 11
local EYE = 25

local def = {name = "player", outline = OUT}

-- facing "r"/"l" share logic: fx = distance from the back of the head (0 = back)
local function sideFx(ctx)
  if ctx.dir == "r" then return ctx.lx end
  return (ctx.w - 1) - ctx.lx
end

function def.head(ctx)
  if not ctx.isFill then return OUT end
  local w, ly = ctx.w, ctx.ly
  if ly == 3 then return BAND end -- headband across every direction
  if ctx.dir == "u" then
    if ly <= 2 then return (ctx.lx == 2 and ly == 1) and HAIR_HI or HAIR end
    return (ly >= 8) and HAIR_SH or HAIR
  elseif ctx.dir == "d" then
    if ly <= 2 then return (ly == 1 and ctx.lx == 2) and HAIR_HI or HAIR end
    if ly == 4 and (ctx.lx <= 2 or ctx.lx >= w - 3) then return HAIR end -- fringe / sideburns
    if ly == 5 and (ctx.lx == 2 or ctx.lx == w - 3) then return EYE end
    if ly >= 9 then return SKIN_SH end
    return SKIN
  else
    local fx = sideFx(ctx)
    if ly <= 2 then return (ly == 1 and fx == 2) and HAIR_HI or HAIR end
    if fx <= 2 and ly <= 8 then return (ly >= 7) and HAIR_SH or HAIR end -- back of head
    if ly == 4 and fx == 3 then return HAIR end
    if ly == 5 and fx == ctx.w - 3 then return EYE end
    if ly >= 9 then return SKIN_SH end
    return SKIN
  end
end

function def.torso(ctx)
  if not ctx.isFill then return OUT end
  local ly, w = ctx.ly, ctx.w
  if ctx.dir == "u" then
    return (ly == ctx.h - 2) and 7 or CAPE
  end
  if ly == 1 then return TRIM end
  if ly == ctx.h - 2 then -- belt
    if ctx.dir == "d" and ctx.lx == math.floor(w / 2) then return BUCKLE end
    return BELT
  end
  if ctx.dir == "r" and ctx.lx == 1 then return CAPE end
  if ctx.dir == "l" and ctx.lx == w - 2 then return CAPE end
  return (ly == 2) and TUNIC or TUNIC_SH
end

function def.hand(ctx) return ctx.isFill and SKIN or OUT end
function def.foot(ctx)
  if not ctx.isFill then return OUT end
  return (ctx.ly == 1) and BOOT_HI or BOOT
end
function def.armdot() return TUNIC end
function def.legdot() return TUNIC_SH end

-- spikes on top of the head, headband tail, drawn after all parts
function def.extras(img, put, info, meta, parts)
  local h = meta.head
  if not h then return end
  local x0, y0 = h.x0, h.y0
  if info.dir == "d" or info.dir == "u" then
    put(img, x0 + 1, y0 - 1, HAIR); put(img, x0 + 3, y0 - 1, HAIR); put(img, x0 + 4, y0 - 1, HAIR); put(img, x0 + 6, y0 - 1, HAIR)
    put(img, x0 + 2, y0 - 2, HAIR_HI); put(img, x0 + 5, y0 - 2, HAIR)
    if info.dir == "u" then put(img, h.x1 + 1, y0 + 4, BAND); put(img, h.x1 + 2, y0 + 5, BAND) end
  else
    local back = (info.dir == "r") and -1 or 1
    local bx = (info.dir == "r") and x0 or h.x1
    put(img, x0 + 1, y0 - 1, HAIR); put(img, x0 + 3, y0 - 1, HAIR); put(img, x0 + 5, y0 - 1, HAIR)
    put(img, x0 + 2, y0 - 2, HAIR_HI); put(img, x0 + 4, y0 - 2, HAIR)
    put(img, bx + back, y0 + 3, BAND); put(img, bx + back * 2, y0 + 4, BAND); put(img, bx + back, y0 + 5, HAIR_SH)
  end
end

return def
