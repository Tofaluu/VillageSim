-- Blacksmith: thick brown beard and hair, cream shirt sleeves, leather apron, dark boots.
-- Colours are indices into Endesga 32 (see tools/character_sheet.lua M.E32).
local OUT, SKIN, SKIN_SH = 26, 4, 5
local HAIR, HAIR_SH = 6, 7
local BEARD, BEARD_SH = 6, 7
local SHIRT, SHIRT_SH = 3, 4
local APRON, APRON_SH, STRAP = 5, 6, 6
local BOOT, BOOT_HI = 7, 6
local BUCKLE = 11
local EYE = 26
local BROW = 7

local def = {name = "blacksmith", outline = OUT}

local function sideFx(ctx)
  if ctx.dir == "r" then return ctx.lx end
  return (ctx.w - 1) - ctx.lx
end

function def.head(ctx)
  if not ctx.isFill then return OUT end
  local w, h, ly = ctx.w, ctx.h, ctx.ly
  if ctx.dir == "u" then
    if ly >= 8 then return BEARD_SH end
    return HAIR
  elseif ctx.dir == "d" then
    if ly <= 2 then return HAIR end
    if ly == 3 then return (ctx.lx >= 2 and ctx.lx <= w - 3) and BROW or HAIR end
    if ly == 4 and (ctx.lx == 2 or ctx.lx == w - 3) then return EYE end
    if ly <= 5 then return SKIN end
    if ly == 6 and (ctx.lx == 1 or ctx.lx == w - 2) then return BEARD end -- sideburns
    if ly == 6 then return SKIN_SH end -- nose / cheeks
    return (ly >= 9) and BEARD_SH or BEARD -- full beard under the nose
  else
    local fx = sideFx(ctx)
    if ly <= 2 then return HAIR end
    if fx <= 2 and ly <= 7 then return HAIR end -- back of head
    if ly == 3 and fx >= 3 then return BROW end
    if ly == 4 and fx == w - 3 then return EYE end
    if ly <= 5 then return SKIN end
    if ly == 6 and fx >= w - 2 then return SKIN_SH end -- nose tip
    if ly >= 6 and fx >= 2 then return (ly >= 9) and BEARD_SH or BEARD end
    return SKIN
  end
end

function def.torso(ctx)
  if not ctx.isFill then return OUT end
  local ly, w = ctx.ly, ctx.w
  if ctx.dir == "u" then
    if ly == 1 then return SHIRT end
    if ctx.lx == ly or ctx.lx == w - 1 - ly then return STRAP end -- crossed apron straps
    return SHIRT_SH
  end
  if ly == 1 then return SHIRT end
  if ctx.dir == "d" then
    if ly == ctx.h - 2 and ctx.lx == math.floor(w / 2) then return BUCKLE end
    if ly >= 2 and (ctx.lx == 1 or ctx.lx == w - 2) then return SHIRT_SH end
    return (ly == 2) and APRON or APRON_SH
  end
  -- side views: apron on the front half, sleeve behind
  local fx = sideFx(ctx)
  if fx <= 1 then return SHIRT_SH end
  return (ly == 2) and APRON or APRON_SH
end

function def.hand(ctx) return ctx.isFill and SKIN or OUT end
function def.foot(ctx)
  if not ctx.isFill then return OUT end
  return (ctx.ly == 1) and BOOT_HI or BOOT
end
function def.armdot() return SHIRT end
function def.legdot() return APRON_SH end

-- Hammer in the front hand (screen-right on d/u, the front hand on r/l): handle + iron head.
function def.extras(img, put, info, meta, parts)
  local hands = parts.hand
  if #hands == 0 then return end
  -- the hand furthest toward the facing side
  local pick
  for _, p in ipairs(hands) do
    if p[3] then
      if not pick then pick = p
      elseif info.dir == "l" then if p[1] < pick[1] then pick = p end
      else if p[1] > pick[1] then pick = p end end
    end
  end
  if not pick then return end
  local x, y = pick[1], pick[2]
  -- handle
  put(img, x, y - 1, 5); put(img, x, y - 2, 5); put(img, x, y - 3, 6)
  -- iron head
  put(img, x - 1, y - 4, 22); put(img, x, y - 4, 21); put(img, x + 1, y - 4, 22)
  put(img, x - 1, y - 5, 23); put(img, x, y - 5, 22); put(img, x + 1, y - 5, 23)
end

return def
