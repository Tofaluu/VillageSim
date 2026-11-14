-- Shared helpers for the full-body sprite pipeline (48x48, Endesga 32, index 0 = transparent).
local M = {}

M.E32 = {"be4a2f","d77643","ead4aa","e4a672","b86f50","733e39","3e2731","a22633","e43b44","f77622","feae34","fee761","63c74d","3e8948","265c42","193c3e","124e89","0099db","2ce8f5","ffffff","c0cbdc","8b9bb4","5a6988","3a4466","262b44","181425","ff0044","68386c","b55088","f6757a","e8b796","c28569"}
M.W, M.H = 48, 48

local rgb = {}
for i, h in ipairs(M.E32) do
  rgb[i] = {tonumber(h:sub(1, 2), 16), tonumber(h:sub(3, 4), 16), tonumber(h:sub(5, 6), 16)}
end
M.rgb = rgb

-- grid[y][x] = palette index (0 = transparent)
local function newGrid()
  local g = {}
  for y = 0, M.H - 1 do
    g[y] = {}
    for x = 0, M.W - 1 do g[y][x] = 0 end
  end
  return g
end
M.newGrid = newGrid

function M.copyGrid(g)
  local c = newGrid()
  for y = 0, M.H - 1 do
    for x = 0, M.W - 1 do c[y][x] = g[y][x] end
  end
  return c
end

-- saturation (HSV) of an rgb triple, 0..1
local function sat(r, g, b)
  local mx, mn = math.max(r, g, b), math.min(r, g, b)
  if mx == 0 then return 0 end
  return (mx - mn) / mx
end
local palSat = {}
for i = 1, 32 do palSat[i] = sat(rgb[i][1], rgb[i][2], rgb[i][3]) end

local function hue(r, g, b)
  local mx, mn = math.max(r, g, b), math.min(r, g, b)
  local c = mx - mn
  if c == 0 then return 0 end
  local h
  if mx == r then h = ((g - b) / c) % 6
  elseif mx == g then h = (b - r) / c + 2
  else h = (r - g) / c + 4 end
  return h * 60
end
local palHue = {}
for i = 1, 32 do palHue[i] = hue(rgb[i][1], rgb[i][2], rgb[i][3]) end

-- Nearest Endesga 32 colour. Plain weighted-RGB distance maps a muted but clearly coloured pixel (e.g. a teal-blue
-- 326e8e) onto a grey of the palette, which drains the character. So for clearly coloured pixels (saturated and not
-- near-black) only palette colours of a similar hue and real saturation are candidates; everything else (greys,
-- blacks, whites, very dark pixels) uses the plain distance over the whole palette.
-- SAT_MIN 0.10: muted olive/steel tones (s ~0.12-0.2) still count as coloured; VAL_MIN 85 keeps near-black
-- outlines/shadows (whose hue is noise) on the plain-distance path.
local SAT_MIN, VAL_MIN, HUE_TOL = 0.10, 85, 45
local function nearest(r, g, b)
  local s, mx = sat(r, g, b), math.max(r, g, b)
  local colourful = (s >= SAT_MIN and mx >= VAL_MIN)
  local h = colourful and hue(r, g, b) or 0
  local best, bd = nil, 1e18
  for i = 1, 32 do
    local ok = true
    if colourful then
      local dh = math.abs(palHue[i] - h)
      if dh > 180 then dh = 360 - dh end
      -- at least as saturated as the pixel (capped at 0.30), so colour is never drained, yet a pale tint (cream f0e6c3,
      -- s 0.19) can still land on the palette's pale tints (ead4aa, s 0.27) instead of a loud yellow
      ok = (palSat[i] >= math.min(0.30, s)) and (dh <= HUE_TOL)
    end
    if ok then
      local dr, dg, db = r - rgb[i][1], g - rgb[i][2], b - rgb[i][3]
      local d = dr * dr * 0.3 + dg * dg * 0.59 + db * db * 0.11
      if d < bd then bd = d; best = i end
    end
  end
  if best then return best end
  -- no palette colour of that hue (e.g. a purple): fall back to the whole palette
  for i = 1, 32 do
    local dr, dg, db = r - rgb[i][1], g - rgb[i][2], b - rgb[i][3]
    local d = dr * dr * 0.3 + dg * dg * 0.59 + db * db * 0.11
    if d < bd then bd = d; best = i end
  end
  return best
end

-- PNG -> quantized grid with orphan pixels removed
function M.loadQuantized(path)
  local spr = app.open(path)
  local im = Image(spr.spec); im:drawSprite(spr, 1)
  local g = newGrid()
  for y = 0, M.H - 1 do
    for x = 0, M.W - 1 do
      local p = im:getPixel(x, y)
      if app.pixelColor.rgbaA(p) >= 128 then
        g[y][x] = nearest(app.pixelColor.rgbaR(p), app.pixelColor.rgbaG(p), app.pixelColor.rgbaB(p))
      end
    end
  end
  spr:close()
  return M.removeOrphans(g)
end

function M.removeOrphans(g)
  local kill = {}
  for y = 0, M.H - 1 do
    for x = 0, M.W - 1 do
      if g[y][x] ~= 0 then
        local n = 0
        for dy = -1, 1 do
          for dx = -1, 1 do
            if (dx ~= 0 or dy ~= 0) then
              local yy, xx = y + dy, x + dx
              if yy >= 0 and yy < M.H and xx >= 0 and xx < M.W and g[yy][xx] ~= 0 then n = n + 1 end
            end
          end
        end
        if n == 0 then kill[#kill + 1] = {x, y} end
      end
    end
  end
  for _, k in ipairs(kill) do g[k[2]][k[1]] = 0 end
  return g, #kill
end

function M.flipX(g)
  local f = newGrid()
  for y = 0, M.H - 1 do
    for x = 0, M.W - 1 do f[y][M.W - 1 - x] = g[y][x] end
  end
  return f
end

-- shift whole grid by (dx, dy), clipping
function M.shift(g, dx, dy)
  local f = newGrid()
  for y = 0, M.H - 1 do
    for x = 0, M.W - 1 do
      local ny, nx = y + dy, x + dx
      if ny >= 0 and ny < M.H and nx >= 0 and nx < M.W then f[ny][nx] = g[y][x] end
    end
  end
  return f
end

-- indexed Image from a grid
function M.toImage(spec, g)
  local img = Image(spec); img:clear(0)
  for y = 0, M.H - 1 do
    for x = 0, M.W - 1 do
      if g[y][x] ~= 0 then img:putPixel(x, y, g[y][x]) end
    end
  end
  return img
end

-- new indexed sprite with the E32 palette
function M.newSprite()
  local s = Sprite(M.W, M.H, ColorMode.INDEXED)
  local pal = s.palettes[1]
  pal:resize(33)
  pal:setColor(0, Color{r = 0, g = 0, b = 0, a = 0})
  for i = 1, 32 do pal:setColor(i, Color{r = rgb[i][1], g = rgb[i][2], b = rgb[i][3], a = 255}) end
  return s
end

-- ASCII dump of a grid region (letters = palette index buckets) for planning edits
function M.dump(g, y0, y1, x0, x1)
  local lines = {}
  for y = y0, y1 do
    local row = {}
    for x = x0, x1 do
      local v = g[y][x]
      -- base-36 symbol per palette index (1-9, A-Z), '.' = transparent
      row[#row + 1] = (v == 0) and "." or ("0123456789ABCDEFGHIJKLMNOPQRSTUVWXYZ"):sub(v + 1, v + 1)
    end
    lines[#lines + 1] = string.format("y%02d %s", y, table.concat(row))
  end
  return table.concat(lines, "\n")
end

-- contact sheet of grids (explicit palette lookup), scaled
function M.previewGrids(grids, scale, outPng, cols)
  cols = cols or #grids
  local rows = math.ceil(#grids / cols)
  local sheet = Image(cols * M.W, rows * M.H, ColorMode.RGB)
  sheet:clear(app.pixelColor.rgba(60, 70, 90, 255))
  for n, g in ipairs(grids) do
    local ox, oy = ((n - 1) % cols) * M.W, math.floor((n - 1) / cols) * M.H
    for y = 0, M.H - 1 do
      for x = 0, M.W - 1 do
        local v = g[y][x]
        if v ~= 0 then sheet:putPixel(ox + x, oy + y, app.pixelColor.rgba(rgb[v][1], rgb[v][2], rgb[v][3], 255)) end
      end
    end
  end
  local out = Sprite(sheet.width, sheet.height, ColorMode.RGB)
  out.cels[1].image = sheet
  out:resize(sheet.width * scale, sheet.height * scale)
  out:saveCopyAs(outPng)
  out:close()
end

return M
