-- Rig-driven character generator (v2) for the skeletonWhite blueprint.
--
-- v1 (character_sheet.lua) recoloured the mannequin's floating blocks. v2 keeps the blueprint's
-- per-frame ANCHORS (head box, torso box, hand positions, foot boxes, so the 4-direction idle/walk
-- motion and timing are identical) but draws a connected body between them: chest, sleeved arms that
-- reach the hands, legs that reach the boots, each part outlined against what is behind it.
--
--   local rig = dofile(".../tools/character_rig.lua")
--   rig.build(spec)   -- spec: see tools/characters/player_v2.lua

local T = "C:/Users/Tofalu/Documents/Unreal Projects/VillageSimHD2D/tools/"
local base = dofile(T .. "character_sheet.lua")
local M = {E32 = base.E32}

local ROOT = "C:/Users/Tofalu/Documents/Unreal Projects/VillageSimHD2D/Content/Art/Sprites/"
local TEMPLATE = ROOT .. "Templates/skeletonWhite.aseprite"
local S = 32
local LAST_FRAME = 24

local function round(v) return math.floor(v + 0.5) end

-- ---------------------------------------------------------------- canvas / shapes
local function newCanvas()
  local cv = {}
  for i = 0, S * S - 1 do cv[i] = 0 end
  return cv
end

local function inb(x, y) return x >= 0 and y >= 0 and x < S and y < S end

local function newShape() return {px = {}, n = 0} end
local function add(sh, x, y, c)
  x, y = round(x), round(y)
  if not inb(x, y) then return end
  local k = y * S + x
  if sh.px[k] == nil then sh.n = sh.n + 1 end
  sh.px[k] = c
end
local function rect(sh, x0, y0, x1, y1, c)
  for y = y0, y1 do
    for x = x0, x1 do add(sh, x, y, c) end
  end
end
-- thick line from (x0,y0) to (x1,y1), square brush of width w
local function line(sh, x0, y0, x1, y1, w, c)
  x0, y0, x1, y1 = round(x0), round(y0), round(x1), round(y1)
  local dx, dy = math.abs(x1 - x0), math.abs(y1 - y0)
  local sx, sy = (x0 < x1) and 1 or -1, (y0 < y1) and 1 or -1
  local err = dx - dy
  local lo, hi = -math.floor((w - 1) / 2), math.floor(w / 2)
  while true do
    for oy = lo, hi do
      for ox = lo, hi do add(sh, x0 + ox, y0 + oy, c) end
    end
    if x0 == x1 and y0 == y1 then break end
    local e2 = 2 * err
    if e2 > -dy then err = err - dy; x0 = x0 + sx end
    if e2 < dx then err = err + dx; y0 = y0 + sy end
  end
end

-- draw: outline ring (4-neighbour) first, then the fill, so each part is separated from what is behind
local function draw(cv, sh, outline)
  if outline and outline > 0 then
    for k, _ in pairs(sh.px) do
      local x, y = k % S, math.floor(k / S)
      for _, d in ipairs({{1, 0}, {-1, 0}, {0, 1}, {0, -1}}) do
        local nx, ny = x + d[1], y + d[2]
        if inb(nx, ny) and sh.px[ny * S + nx] == nil then cv[ny * S + nx] = outline end
      end
    end
  end
  for k, c in pairs(sh.px) do
    if c and c > 0 then cv[k] = c end
  end
end

-- ---------------------------------------------------------------- anchors from a template frame
local function anchorsFor(im)
  local parts, meta = base.classify(im)
  local A = {}
  local h = meta.head or {x0 = 12, x1 = 19, y0 = 4, y1 = 13}
  A.head = {x0 = h.x0, x1 = h.x1, y0 = h.y0, y1 = h.y1}
  local t = meta.torso or {x0 = 12, x1 = 19, y0 = 19, y1 = 23}
  A.torso = {x0 = t.x0, x1 = t.x1, y0 = t.y0, y1 = t.y1}
  A.cx = (t.x0 + t.x1) / 2

  local function centroid(list, wantFill)
    local sx, sy, n = 0, 0, 0
    for _, p in ipairs(list) do
      if (not wantFill) or p[3] then sx = sx + p[1]; sy = sy + p[2]; n = n + 1 end
    end
    if n == 0 then return nil end
    return sx / n, sy / n
  end

  -- hands: split by side of the torso centre
  local L, R = {}, {}
  for _, p in ipairs(parts.hand) do
    if p[1] < A.cx then L[#L + 1] = p else R[#R + 1] = p end
  end
  local lx, ly = centroid(L, true)
  if not lx then lx, ly = centroid(L, false) end
  local rx, ry = centroid(R, true)
  if not rx then rx, ry = centroid(R, false) end
  A.handL = {x = lx or (A.cx - 5), y = ly or 21}
  A.handR = {x = rx or (A.cx + 5), y = ry or 21}

  -- feet: split by torso centre, bbox each
  local fl, fr = {}, {}
  for _, p in ipairs(parts.foot) do
    if p[1] < A.cx then fl[#fl + 1] = p else fr[#fr + 1] = p end
  end
  local function bbox(list, fb)
    if #list == 0 then return fb end
    local b = {x0 = 99, y0 = 99, x1 = -1, y1 = -1}
    for _, p in ipairs(list) do
      if p[1] < b.x0 then b.x0 = p[1] end
      if p[1] > b.x1 then b.x1 = p[1] end
      if p[2] < b.y0 then b.y0 = p[2] end
      if p[2] > b.y1 then b.y1 = p[2] end
    end
    return b
  end
  A.footL = bbox(fl, {x0 = 10, x1 = 14, y0 = 28, y1 = 31})
  A.footR = bbox(fr, {x0 = 17, x1 = 21, y0 = 28, y1 = 31})
  return A
end

-- ---------------------------------------------------------------- build
function M.build(spec)
  local tpl = app.open(TEMPLATE)
  local out = Sprite(S, S, ColorMode.INDEXED)
  local pal = out.palettes[1]
  pal:resize(33)
  pal:setColor(0, Color{r = 0, g = 0, b = 0, a = 0})
  for i, h in ipairs(M.E32) do
    pal:setColor(i, Color{r = tonumber(h:sub(1, 2), 16), g = tonumber(h:sub(3, 4), 16), b = tonumber(h:sub(5, 6), 16), a = 255})
  end
  local layer = out.layers[1]
  for i = 2, LAST_FRAME do out:newEmptyFrame() end

  local dirOf = {}
  for _, t in ipairs(tpl.tags) do
    if t.toFrame.frameNumber <= LAST_FRAME then
      for f = t.fromFrame.frameNumber, t.toFrame.frameNumber do
        dirOf[f] = {dir = t.name:sub(1, 1), tag = t.name, step = f - t.fromFrame.frameNumber}
      end
    end
  end

  local OUT = spec.outline or 26

  for fi = 1, LAST_FRAME do
    local im = Image(tpl.spec); im:drawSprite(tpl, fi)
    local A = anchorsFor(im)
    local info = dirOf[fi]
    local dir = info.dir
    A.dir, A.step, A.tag = dir, info.step, info.tag
    local cv = newCanvas()

    local hx0, hx1, hy0, hy1 = A.head.x0, A.head.x1, A.head.y0, A.head.y1
    local chestTop = hy1
    local chestBot = 24
    local side = (dir == "r" or dir == "l")
    local pad = (not side) and (spec.chestPad or 0) or 0 -- stockier characters: wider chest on d/u
    local cx0, cx1 = A.torso.x0 - pad, A.torso.x1 + pad

    -- hook: things behind the body (cape on side views, etc.)
    if spec.back then spec.back(cv, A, {add = add, rect = rect, line = line, newShape = newShape, draw = draw, outline = OUT}) end

    -- legs (pants) + boots
    local feet = {{b = A.footL, hip = A.cx - 2, name = "L"}, {b = A.footR, hip = A.cx + 2, name = "R"}}
    for _, f in ipairs(feet) do
      local b = f.b
      local bx0, bx1 = b.x0 + 1, b.x1 - 1
      if bx1 - bx0 < 2 then bx0, bx1 = b.x0, b.x1 end
      local by0, by1 = b.y0 + 1, b.y1 - 1
      if by1 < by0 then by1 = by0 end
      local fcx = (bx0 + bx1) / 2
      local leg = newShape()
      line(leg, f.hip, chestBot - 1, fcx, by0, 3, spec.pants)
      draw(cv, leg, OUT)
      local boot = newShape()
      for y = by0, by1 do
        for x = bx0, bx1 do
          local c = spec.boots
          if y == by0 then c = spec.bootHi or spec.boots end
          add(boot, x, y, c)
        end
      end
      draw(cv, boot, OUT)
    end

    -- chest
    do
      local sh = newShape()
      local w, h = cx1 - cx0 + 1, chestBot - chestTop + 1
      for y = chestTop, chestBot do
        for x = cx0, cx1 do
          local ctx = {lx = x - cx0, ly = y - chestTop, w = w, h = h, dir = dir, step = A.step, A = A}
          if not ((ctx.lx == 0 or ctx.lx == w - 1) and (ctx.ly == h - 1)) then
            add(sh, x, y, spec.chest(ctx))
          end
        end
      end
      draw(cv, sh, OUT)
    end

    -- arms: sleeve from shoulder to hand, then the hand
    local function arm(hand, sx)
      local sh = newShape()
      local sy = chestTop + 2
      line(sh, sx, sy, hand.x, hand.y, 2, spec.sleeve)
      draw(cv, sh, OUT)
      local hs = newShape()
      rect(hs, round(hand.x) - 1, round(hand.y) - 1, round(hand.x) + 0, round(hand.y) + 1, spec.skin)
      draw(cv, hs, OUT)
    end
    local shL = side and A.cx or (cx0 + 0)
    local shR = side and A.cx or (cx1 - 0)
    arm(A.handL, shL)
    arm(A.handR, shR)

    -- head
    do
      local sh = newShape()
      local w, h = hx1 - hx0 + 1, (hy1 - 1) - (hy0 + 1) + 1
      for y = hy0 + 1, hy1 - 1 do
        for x = hx0, hx1 do
          local ctx = {lx = x - hx0, ly = y - (hy0 + 1), w = w, h = h, dir = dir, step = A.step, A = A}
          local corner = (ctx.lx == 0 or ctx.lx == w - 1) and (ctx.ly == 0 or ctx.ly == h - 1)
          if not corner then add(sh, x, y, spec.head(ctx)) end
        end
      end
      draw(cv, sh, OUT)
    end

    if spec.extras then spec.extras(cv, A, {add = add, rect = rect, line = line, newShape = newShape, draw = draw, outline = OUT}) end

    local img = Image(out.spec); img:clear(0)
    for y = 0, S - 1 do
      for x = 0, S - 1 do
        local c = cv[y * S + x]
        if c ~= 0 then img:putPixel(x, y, c) end
      end
    end
    local f = out.frames[fi]
    local cel = layer:cel(f)
    if cel then out:deleteCel(cel) end
    out:newCel(layer, f, img, Point(0, 0))
    f.duration = 0.1
  end

  for _, t in ipairs(tpl.tags) do
    if t.toFrame.frameNumber <= LAST_FRAME then
      local nt = out:newTag(t.fromFrame.frameNumber, t.toFrame.frameNumber)
      nt.name = t.name
      nt.aniDir = AniDir.FORWARD
    end
  end
  local path = ROOT .. "Raw/" .. spec.name .. ".aseprite"
  out:saveAs(path)
  tpl:close()
  return out, path
end

return M
