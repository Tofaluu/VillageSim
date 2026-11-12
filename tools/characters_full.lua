-- Specs for the full-body sheets (see tools/fullbody_sheet.lua). Colours are Endesga 32 indices.
local OUT = 26
local specs = {}

local function setSkinBox(g, skinSet, y0, y1)
  -- bounding box of skin-toned pixels in the head rows = the face
  local x0, x1, ty0, ty1 = 99, -1, 99, -1
  for y = y0, y1 do
    for x = 0, 47 do
      if skinSet[g[y][x]] then
        if x < x0 then x0 = x end
        if x > x1 then x1 = x end
        if y < ty0 then ty0 = y end
        if y > ty1 then ty1 = y end
      end
    end
  end
  return x0, x1, ty0, ty1
end

-- ---------------------------------------------------------------- player
specs.player = {
  name = "player",
  front = "player_base.png",
  side = "player_side.png",
  legs = {
    d = {legY = 41, x0 = 13, x1 = 34, split = 24},
    r = {legY = 41, x0 = 14, x1 = 36, split = 25},
  },
  back = function(g)
    local HAIR, HAIR_SH, HAIR_HI = 18, 17, 19
    local CAPE, CAPE_SH = 8, 7
    -- face -> hair (back of the head)
    local skin = {[4] = true, [5] = true, [31] = true, [32] = true}
    local fx0, fx1, fy0, fy1 = setSkinBox(g, skin, 10, 19)
    -- include the face's outline ring so no dark frame is left inside the hair
    for y = fy0 - 1, fy1 do
      for x = fx0 - 1, fx1 + 1 do
        if g[y][x] ~= 0 then
          -- spiky-hair texture: dark streaks running down-left, a few highlights, darker nape at the bottom
          local v = HAIR
          if (x * 2 + y * 3) % 7 == 0 then v = HAIR_SH end
          if (x + y * 2) % 9 == 0 then v = HAIR_HI end
          if y >= fy1 - 1 then v = (x % 2 == 0) and HAIR_SH or HAIR end
          g[y][x] = v
        end
      end
    end
    -- the whole torso front (tunic, belt, buckle, sash trim and their inner lines) -> one cape
    local skinKeep = {[4] = true, [5] = true, [31] = true, [32] = true}
    for y = 20, 39 do
      for x = 16, 29 do
        local v = g[y][x]
        if v ~= 0 and not skinKeep[v] then
          -- vertical cape folds, darker toward the hem and the edges
          local fold = ((x - 16) % 4 == 0) and CAPE_SH or CAPE
          g[y][x] = (y >= 34 or x <= 17 or x >= 28) and CAPE_SH or fold
          if y == 21 and x >= 19 and x <= 26 then g[y][x] = 12 end -- gold clasp line at the neck
        end
      end
    end
    -- restore a clean silhouette outline wherever the repaint touched the edge of the sprite
    for y = 0, 47 do
      for x = 0, 47 do
        local v = g[y][x]
        if v == HAIR or v == HAIR_SH or v == HAIR_HI or v == CAPE or v == CAPE_SH then
          local edge = (y == 0 or g[y - 1][x] == 0) or (y == 47 or g[y + 1][x] == 0) or (x == 0 or g[y][x - 1] == 0) or (x == 47 or g[y][x + 1] == 0)
          if edge and (y >= fy0 - 1 and y <= 40) then g[y][x] = OUT end
        end
      end
    end
    return g
  end,
}

-- ---------------------------------------------------------------- blacksmith
specs.blacksmith = {
  name = "blacksmith",
  front = "blacksmith_base.png",
  side = "blacksmith_side.png",
  legs = {
    d = {legY = 38, x0 = 11, x1 = 34, split = 23},
    r = {legY = 38, x0 = 8, x1 = 31, split = 18},
  },
  back = function(g)
    local HAIR, HAIR_SH = 6, 7
    local SHIRT, SHIRT_SH, STRAP = 3, 4, 6
    -- face -> hair
    local skin = {[4] = true, [31] = true, [32] = true, [5] = true}
    local fx0, fx1, fy0, fy1 = setSkinBox(g, skin, 3, 9)
    for y = fy0, fy1 do
      for x = fx0, fx1 do
        if g[y][x] ~= 0 then
          g[y][x] = (y >= fy1 or x == fx0 or x == fx1) and HAIR_SH or HAIR
        end
      end
    end
    -- beard + apron front -> plain shirt back with crossed apron straps
    for y = 13, 36 do
      for x = 18, 30 do
        local v = g[y][x]
        if v ~= 0 and v ~= OUT then
          -- below the waist the apron straps meet trousers: dark brown instead of a tan patch
          g[y][x] = (y >= 34) and 6 or ((x == 18 or x == 30) and SHIRT_SH or SHIRT)
        end
      end
    end
    for t = 0, 10 do
      for _, p in ipairs({{19 + t, 14 + t}, {29 - t, 14 + t}}) do
        if g[p[2]][p[1]] ~= 0 and g[p[2]][p[1]] ~= OUT then g[p[2]][p[1]] = STRAP end
      end
    end
    for x = 18, 30 do
      if g[30][x] ~= 0 and g[30][x] ~= OUT then g[30][x] = STRAP end
      if g[31][x] ~= 0 and g[31][x] ~= OUT then g[31][x] = 7 end
    end
    return g
  end,
}

return specs
