-- Character sheet generator for the skeletonWhite blueprint.
--
-- Reads Content/Art/Sprites/Templates/skeletonWhite.aseprite (a 2-colour mannequin: white fill,
-- black outline, 32x32, 4 directions x idle/walk) and repaints every frame as a character.
-- Battle frames (25-40) are skipped. Output keeps the template's tags, frame order and timing,
-- in an indexed Endesga 32 sprite (index 0 = transparent).
--
-- Usage (inside Aseprite):   local gen = dofile(".../tools/character_sheet.lua")
--                            gen.build(definition)
-- A definition provides colours (E32 indices) and a painter per body part; see tools/characters/*.lua

local M = {}

local ROOT = "C:/Users/Tofalu/Documents/Unreal Projects/VillageSimHD2D/Content/Art/Sprites/"
local TEMPLATE = ROOT .. "Templates/skeletonWhite.aseprite"
local LAST_FRAME = 24 -- d/u/r/l idle (1-8) + d/u/r/l walk (9-24)

M.E32 = {"be4a2f","d77643","ead4aa","e4a672","b86f50","733e39","3e2731","a22633","e43b44","f77622","feae34","fee761","63c74d","3e8948","265c42","193c3e","124e89","0099db","2ce8f5","ffffff","c0cbdc","8b9bb4","5a6988","3a4466","262b44","181425","ff0044","68386c","b55088","f6757a","e8b796","c28569"}

local S = 32

local function alpha(p) return app.pixelColor.rgbaA(p) end
local function red(p) return app.pixelColor.rgbaR(p) end

-- connected components (8-neighbour) over opaque pixels
local function components(im)
  local seen, list = {}, {}
  local function op(x, y) return x >= 0 and y >= 0 and x < S and y < S and alpha(im:getPixel(x, y)) > 0 end
  for y = 0, S - 1 do
    for x = 0, S - 1 do
      if op(x, y) and not seen[y * S + x] then
        local c = {px = {}, x0 = x, y0 = y, x1 = x, y1 = y}
        local st = {{x, y}}
        seen[y * S + x] = true
        while #st > 0 do
          local p = table.remove(st)
          local cx, cy = p[1], p[2]
          c.px[#c.px + 1] = p
          if cx < c.x0 then c.x0 = cx end
          if cx > c.x1 then c.x1 = cx end
          if cy < c.y0 then c.y0 = cy end
          if cy > c.y1 then c.y1 = cy end
          for dy = -1, 1 do
            for dx = -1, 1 do
              local nx, ny = cx + dx, cy + dy
              if op(nx, ny) and not seen[ny * S + nx] then
                seen[ny * S + nx] = true
                st[#st + 1] = {nx, ny}
              end
            end
          end
        end
        c.n = #c.px
        list[#list + 1] = c
      end
    end
  end
  return list
end

-- Split a frame into labelled pixel sets. Returns {head=..., torso=..., hand=..., foot=..., armdot=..., legdot=...}
-- each a list of {x, y, isFill}.
local function classify(im)
  local comps = components(im)
  local parts = {head = {}, torso = {}, hand = {}, foot = {}, armdot = {}, legdot = {}}
  local meta = {}

  -- head: biggest component starting near the top
  local head
  for _, c in ipairs(comps) do
    if c.y0 <= 5 and c.n >= 50 and (not head or c.n > head.n) then head = c end
  end

  -- torso band components
  local band = {}
  for _, c in ipairs(comps) do
    if c ~= head and c.n >= 10 and c.y0 >= 15 and c.y1 <= 24 then band[#band + 1] = c end
  end
  table.sort(band, function(a, b) return a.n > b.n end)
  local torso = band[1]

  local function fill(x, y) return red(im:getPixel(x, y)) > 128 end

  -- head: per-row convex fill (turns the skull's jaw gaps into a solid, rounded head)
  if head then
    local rows = {}
    for _, p in ipairs(head.px) do
      local r = rows[p[2]] or {min = 99, max = -1}
      if p[1] < r.min then r.min = p[1] end
      if p[1] > r.max then r.max = p[1] end
      rows[p[2]] = r
    end
    local HEAD_ROWS = 10 -- rounded fill only for the skull; below it keep the template's neck pixels
    local cutY = head.y0 + HEAD_ROWS
    meta.head = {x0 = head.x0, x1 = head.x1, y0 = head.y0, y1 = math.min(head.y1, cutY)}
    for y = head.y0, math.min(head.y1, cutY) do
      local r = rows[y]
      if r then
        local first, last = (y == head.y0), (y == head.y1 or y == cutY)
        local narrow = (r.max - r.min) <= 2
        for x = r.min, r.max do
          local isFill = not (first or last or narrow or x == r.min or x == r.max)
          parts.head[#parts.head + 1] = {x, y, isFill}
        end
      end
    end
    for _, p in ipairs(head.px) do
      if p[2] > cutY then parts.head[#parts.head + 1] = {p[1], p[2], fill(p[1], p[2])} end
    end
  end

  -- torso: within the biggest band component find the longest white run on its fattest row
  if torso then
    local bestRow, bestCount = torso.y0, -1
    local counts = {}
    for _, p in ipairs(torso.px) do
      if fill(p[1], p[2]) then counts[p[2]] = (counts[p[2]] or 0) + 1 end
    end
    for y, n in pairs(counts) do
      if n > bestCount then bestCount = n; bestRow = y end
    end
    local runStart, runEnd, bestS, bestE, bestLen = nil, nil, 0, -1, 0
    for x = torso.x0, torso.x1 do
      if alpha(im:getPixel(x, bestRow)) > 0 and fill(x, bestRow) then
        if not runStart then runStart = x end
        runEnd = x
      else
        if runStart and (runEnd - runStart + 1) > bestLen then bestS, bestE, bestLen = runStart, runEnd, runEnd - runStart + 1 end
        runStart = nil
      end
    end
    if runStart and (runEnd - runStart + 1) > bestLen then bestS, bestE = runStart, runEnd end
    local tx0, tx1 = bestS - 1, bestE + 1
    meta.torso = {x0 = tx0, x1 = tx1, y0 = torso.y0, y1 = torso.y1}
    for _, p in ipairs(torso.px) do
      local x, y = p[1], p[2]
      local isFill = fill(x, y)
      if x >= tx0 and x <= tx1 then
        parts.torso[#parts.torso + 1] = {x, y, isFill}
      else
        parts.hand[#parts.hand + 1] = {x, y, isFill}
      end
    end
  end

  for _, c in ipairs(comps) do
    if c ~= head and c ~= torso then
      local bucket
      if c.y0 >= 26 and c.n >= 10 then bucket = "foot"
      elseif c.n >= 10 and c.y0 >= 15 and c.y1 <= 24 then bucket = "hand"
      elseif c.n < 10 and c.y1 <= 18 then bucket = "armdot"
      elseif c.n < 10 and c.y0 >= 24 then bucket = "legdot"
      elseif c.n < 10 then bucket = "armdot"
      else bucket = "hand" end
      for _, p in ipairs(c.px) do
        parts[bucket][#parts[bucket] + 1] = {p[1], p[2], fill(p[1], p[2])}
      end
    end
  end
  return parts, meta
end

M.classify = classify -- exposed so tools/character_rig.lua can reuse the part/anchor extraction

local function tagDirection(name)
  return name:sub(1, 1) -- d / u / r / l
end

-- def = {name=..., outline=idx, head=function(ctx), torso=function(ctx), hand=..., foot=..., armdot=..., legdot=..., extras=function(img, dir, meta, parts)}
-- ctx = {dir, lx, ly, w, h, x, y, isFill, meta}
function M.build(def)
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

  local function put(img, x, y, idx)
    if x >= 0 and y >= 0 and x < S and y < S and idx and idx > 0 then img:putPixel(x, y, idx) end
  end

  -- which direction each frame belongs to
  local dirOf = {}
  for _, t in ipairs(tpl.tags) do
    if t.fromFrame.frameNumber <= LAST_FRAME then
      for f = t.fromFrame.frameNumber, t.toFrame.frameNumber do dirOf[f] = {dir = tagDirection(t.name), tag = t.name, idx = f - t.fromFrame.frameNumber} end
    end
  end

  for fi = 1, LAST_FRAME do
    local im = Image(tpl.spec); im:drawSprite(tpl, fi)
    local parts, meta = classify(im)
    local info = dirOf[fi]
    local img = Image(out.spec); img:clear(0)

    -- paint order: back to front
    for _, name in ipairs({"legdot", "armdot", "foot", "hand", "torso", "head"}) do
      local fn = def[name]
      local list = parts[name]
      local ref = meta[name]
      -- bounding box of this part group for local coordinates
      local bx0, by0, bx1, by1 = 99, 99, -1, -1
      for _, p in ipairs(list) do
        if p[1] < bx0 then bx0 = p[1] end
        if p[1] > bx1 then bx1 = p[1] end
        if p[2] < by0 then by0 = p[2] end
        if p[2] > by1 then by1 = p[2] end
      end
      for _, p in ipairs(list) do
        local ctx = {dir = info.dir, tag = info.tag, step = info.idx, frame = fi,
                     x = p[1], y = p[2], isFill = p[3],
                     lx = p[1] - bx0, ly = p[2] - by0, w = bx1 - bx0 + 1, h = by1 - by0 + 1,
                     bx0 = bx0, by0 = by0, bx1 = bx1, by1 = by1, meta = meta}
        local idx
        if fn then idx = fn(ctx) end
        if idx == nil then idx = p[3] and (def.fillDefault or 20) or def.outline end
        put(img, p[1], p[2], idx)
      end
    end
    if def.extras then def.extras(img, put, info, meta, parts) end

    local f = out.frames[fi]
    local cel = layer:cel(f)
    if cel then out:deleteCel(cel) end
    out:newCel(layer, f, img, Point(0, 0))
    f.duration = 0.1
  end

  -- tags copied from the blueprint (idle + walk only)
  for _, t in ipairs(tpl.tags) do
    if t.toFrame.frameNumber <= LAST_FRAME then
      local nt = out:newTag(t.fromFrame.frameNumber, t.toFrame.frameNumber)
      nt.name = t.name
      nt.aniDir = AniDir.FORWARD
    end
  end

  local path = ROOT .. "Raw/" .. def.name .. ".aseprite"
  out:saveAs(path)
  local preview = ROOT .. "Raw/_preview_" .. def.name .. ".png"
  tpl:close()
  return out, path
end

return M
