-- Blacksmith (rig v2): stocky, full brown beard, cream shirt, leather apron with crossed straps, hammer.
-- Colours are Endesga 32 indices (tools/character_sheet.lua M.E32).
local SKIN, SKIN_SH = 4, 5
local HAIR, HAIR_SH = 1, 6        -- rust-red hair and beard, clearly different from the skin tone
local BEARD, BEARD_SH = 1, 6
local BROW, EYE = 6, 26
local SHIRT, SHIRT_SH = 3, 4
local APRON, APRON_SH, STRAP = 5, 6, 6
local BELT, BUCKLE = 7, 11

local spec = {
  name = "blacksmith",
  outline = 26,
  skin = SKIN,
  sleeve = SHIRT,
  pants = 6,
  pantsSh = 7,
  boots = 7,
  bootHi = 6,
  chestPad = 1, -- broader than the player
}

local function fxOf(ctx)
  if ctx.dir == "r" then return ctx.lx end
  return (ctx.w - 1) - ctx.lx
end

function spec.head(ctx)
  local w, ly, lx = ctx.w, ctx.ly, ctx.lx
  if ctx.dir == "u" then
    return (ly >= 7) and HAIR_SH or HAIR
  elseif ctx.dir == "d" then
    if ly <= 1 then return HAIR end
    if ly == 2 then return (lx <= 1 or lx >= w - 2) and HAIR or SKIN end
    if ly == 3 then
      if lx == 0 or lx == w - 1 then return HAIR end
      return (lx == 1 or lx == 2 or lx == 5 or lx == 6) and BROW or SKIN
    end
    if ly == 4 then
      if lx == 0 or lx == w - 1 then return HAIR_SH end
      return (lx == 2 or lx == 5) and EYE or SKIN
    end
    if ly == 5 then
      if lx <= 1 or lx >= w - 2 then return BEARD end
      return (lx == 3 or lx == 4) and SKIN_SH or SKIN -- nose
    end
    if ly == 6 and (lx == 3 or lx == 4) then return BEARD_SH end -- moustache gap / mouth
    return (ly >= 8) and BEARD_SH or BEARD
  else
    local fx = fxOf(ctx)
    if ly <= 1 then return HAIR end
    if fx <= 3 and ly <= 6 then return (fx == 0) and HAIR_SH or HAIR end -- back of head
    if ly == 2 then return (fx <= 4) and HAIR or SKIN end
    if ly == 3 then return (fx >= 5) and BROW or HAIR end
    if ly == 4 and fx == 6 then return EYE end
    if ly == 5 and fx == 7 then return SKIN_SH end -- nose
    if ly >= 5 and fx >= 3 then return (ly >= 8) and BEARD_SH or BEARD end
    if ly >= 7 then return BEARD_SH end
    return SKIN
  end
end

function spec.chest(ctx)
  local lx, ly, w, h = ctx.lx, ctx.ly, ctx.w, ctx.h
  if ly == 8 then
    if ctx.dir == "d" and (lx == math.floor((w - 1) / 2) or lx == math.ceil((w - 1) / 2)) then return BUCKLE end
    return BELT
  end
  if ctx.dir == "u" then
    if ly >= 9 then return SHIRT_SH end
    if ly >= 2 and (lx == ly - 1 or lx == w - ly) then return STRAP end -- crossed straps
    return (ly == 1) and SHIRT or ((lx == 0 or lx == w - 1) and SHIRT_SH or SHIRT)
  elseif ctx.dir == "d" then
    if ly == 1 then return SHIRT end
    if lx <= 1 or lx >= w - 2 then return (ly >= 9) and APRON_SH or SHIRT end -- shirt sleeves at the sides
    if ly >= 9 then return APRON_SH end
    if ly == 2 and (lx == 2 or lx == w - 3) then return STRAP end
    return (ly <= 6) and APRON or APRON_SH
  else
    if ly == 1 then return SHIRT end
    local front = (ctx.dir == "r") and (lx >= math.floor(w / 2)) or (lx < math.ceil(w / 2))
    if ly >= 9 then return front and APRON_SH or SHIRT_SH end
    if front then return (ly <= 6) and APRON or APRON_SH end
    return SHIRT_SH
  end
end

-- hammer in the front hand: wooden handle up from the fist, iron head on top
function spec.extras(cv, A, g)
  local hand
  if A.dir == "l" then hand = A.handL else hand = A.handR end
  local hx, hy = math.floor(hand.x + 0.5), math.floor(hand.y + 0.5)
  local sh = g.newShape()
  for y = hy - 4, hy - 1 do g.add(sh, hx, y, 5) end
  g.add(sh, hx, hy - 4, 6)
  g.rect(sh, hx - 1, hy - 7, hx + 1, hy - 5, 22)
  g.rect(sh, hx - 1, hy - 7, hx + 1, hy - 7, 21)
  g.add(sh, hx - 1, hy - 5, 23); g.add(sh, hx + 1, hy - 5, 23)
  g.draw(cv, sh, g.outline)
  -- hand drawn again on top so the fist grips the handle
  local fist = g.newShape()
  g.rect(fist, hx - 1, hy - 1, hx, hy + 1, SKIN)
  g.draw(cv, fist, g.outline)
end

return spec
