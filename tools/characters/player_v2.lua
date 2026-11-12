-- Player (rig v2): spiky blue hair, red headband, navy tunic with gold collar and belt, dark-red cape.
-- Colours are Endesga 32 indices (tools/character_sheet.lua M.E32).
local SKIN, SKIN_SH, BLUSH = 31, 32, 30
local HAIR, HAIR_HI, HAIR_SH = 18, 19, 17
local BAND = 9
local TUNIC, TUNIC_SH, TRIM = 24, 25, 12
local CAPE, CAPE_SH = 8, 7
local BELT, BUCKLE = 6, 11
local EYE = 25

local spec = {
  name = "player",
  outline = 26,
  skin = SKIN,
  sleeve = TUNIC,
  pants = 25,
  pantsSh = 24,
  boots = 6,
  bootHi = 5,
}

-- fx: distance from the BACK of the head on side views (0 = back of skull)
local function fxOf(ctx)
  if ctx.dir == "r" then return ctx.lx end
  return (ctx.w - 1) - ctx.lx
end

function spec.head(ctx)
  local w, ly, lx = ctx.w, ctx.ly, ctx.lx
  if ctx.dir == "u" then
    if ly == 2 then return BAND end
    if ly <= 1 then return (ly == 0 and (lx == 2 or lx == 3)) and HAIR_HI or HAIR end
    return (ly >= 7) and HAIR_SH or HAIR
  elseif ctx.dir == "d" then
    if ly == 2 then return BAND end
    if ly <= 1 then return (ly == 0 and (lx == 2 or lx == 3)) and HAIR_HI or HAIR end
    if ly == 3 then
      if lx == 2 or lx == 5 then return SKIN end
      return HAIR
    end
    if (ly == 4 or ly == 5) and (lx == 2 or lx == 5) then return EYE end
    if lx == 0 or lx == w - 1 then return (ly <= 4) and HAIR_SH or SKIN_SH end
    if ly == 6 and (lx == 1 or lx == w - 2) then return BLUSH end
    if ly == 7 and (lx == 3 or lx == 4) then return SKIN_SH end
    if ly == 8 then return SKIN_SH end
    return SKIN
  else
    local fx = fxOf(ctx)
    if ly == 2 then return BAND end
    if ly <= 1 then return (ly == 0 and fx >= 2 and fx <= 3) and HAIR_HI or HAIR end
    if fx <= 3 and ly <= 7 then return (fx == 0 or ly >= 7) and HAIR_SH or HAIR end -- back of head
    if ly == 3 then return (fx <= 5) and HAIR or SKIN end -- fringe
    if (ly == 4 or ly == 5) and fx == 6 then return EYE end
    if ly == 5 and fx == 3 then return SKIN_SH end -- ear
    if ly == 6 and fx == 6 then return BLUSH end
    if ly == 7 and fx >= 6 then return SKIN_SH end
    if ly == 8 then return SKIN_SH end
    return SKIN
  end
end

function spec.chest(ctx)
  local lx, ly, w, h = ctx.lx, ctx.ly, ctx.w, ctx.h
  if ctx.dir == "u" then
    if ly == 1 then return TRIM end
    return (ly >= 8) and CAPE_SH or CAPE
  end
  if ly <= 1 then
    if ctx.dir == "d" and (lx == math.floor((w - 1) / 2) or lx == math.ceil((w - 1) / 2)) then return SKIN end
    return TRIM
  end
  if ly == 8 then
    if ctx.dir == "d" and (lx == math.floor((w - 1) / 2) or lx == math.ceil((w - 1) / 2)) then return BUCKLE end
    return BELT
  end
  if ly >= 9 then return TUNIC_SH end
  if lx == 0 or lx == w - 1 then return TUNIC_SH end
  return TUNIC
end

-- cape strip trailing behind the back on side views
function spec.back(cv, A, g)
  if A.dir ~= "r" and A.dir ~= "l" then return end
  local sh = g.newShape()
  local x0 = (A.dir == "r") and (A.torso.x0 - 2) or (A.torso.x1 + 0)
  local x1 = (A.dir == "r") and (A.torso.x0 + 0) or (A.torso.x1 + 2)
  g.rect(sh, x0, A.head.y1 + 1, x1, 27, CAPE)
  for y = 22, 27 do
    for x = x0, x1 do g.add(sh, x, y, CAPE_SH) end
  end
  g.draw(cv, sh, g.outline)
end

function spec.extras(cv, A, g)
  local hx0, hx1, hy0 = A.head.x0, A.head.x1, A.head.y0
  -- spiky hair crest rising out of the top ring
  local sh = g.newShape()
  for _, x in ipairs({hx0 + 1, hx0 + 3, hx0 + 4, hx0 + 6}) do
    g.add(sh, x, hy0, HAIR); g.add(sh, x, hy0 - 1, HAIR)
  end
  g.add(sh, hx0 + 2, hy0 - 1, HAIR); g.add(sh, hx0 + 5, hy0 - 1, HAIR)
  g.add(sh, hx0 + 2, hy0 - 2, HAIR_HI); g.add(sh, hx0 + 5, hy0 - 2, HAIR)
  g.add(sh, hx0 + 3, hy0 - 2, HAIR_HI)
  g.draw(cv, sh, g.outline)

  -- headband tails
  local tail = g.newShape()
  if A.dir == "u" then
    g.add(tail, hx1 + 1, hy0 + 3, BAND); g.add(tail, hx1 + 2, hy0 + 4, BAND)
  elseif A.dir == "r" then
    g.add(tail, hx0 - 1, hy0 + 3, BAND); g.add(tail, hx0 - 2, hy0 + 4, BAND)
  elseif A.dir == "l" then
    g.add(tail, hx1 + 1, hy0 + 3, BAND); g.add(tail, hx1 + 2, hy0 + 4, BAND)
  end
  if tail.n > 0 then g.draw(cv, tail, g.outline) end
end

return spec
