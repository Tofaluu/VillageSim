-- Processing specs for PixelLab characters (see tools/pixellab_sheet.lua). Colours are Endesga 32 indices.
local ROOT = "C:/Users/Tofalu/Documents/Unreal Projects/VillageSimHD2D/Content/Art/Sprites/Raw/"
local specs = {}

-- Player apprentice: anchored to Raw/player_base.png (PixelLab v3 reference), walk = walking-6-frames.
-- The character has no purple or blue, so those palette colours can only be clamp artifacts:
--   68386c (28) -> dark outline 3e2731 (7)       purple fringe on the back-view outline
--   5a6988 (23) -> mid green 3e8948 (14)         grey-blue shading in the cloak
--   3a4466 (24) -> dark green 265c42 (15)
--   63c74d (13) -> 3e8948 (14) on the north view  the back view is lit brighter than the front; match the cloak
--   8b9bb4/c0cbdc (22/21) above the face -> 14   stray hood specks (eye glints sit lower, so they are kept)
specs.player = {
  name = "player_walk",
  src = ROOT .. "player_anchor_src/",
  walkFrames = 6,
  cutY = 34,        -- rows above this bob for idle; hem and boots stay
  idleDur = 0.45,
  walkDur = 0.1,
  recolor = function(g, dirName)
    for y = 0, 47 do
      for x = 0, 47 do
        local v = g[y][x]
        if v == 28 then g[y][x] = 7
        elseif v == 23 then g[y][x] = 14
        elseif v == 24 then g[y][x] = 15
        elseif v == 13 and dirName == "north" then g[y][x] = 14
        elseif (v == 22 or v == 21) and y <= 14 then g[y][x] = 14
        end
      end
    end
  end,
}

-- ---------------------------------------------------------------------------------------------------------------
-- Player hero (Chrono-style, PixelLab v3 from text): vivid blue hair + consistent faces.
--
-- PixelLab redraws the face on every frame, so eyes drift between idle and walk (cyan glow vs dark, different
-- iris/highlight). For each direction with a visible face (south/east/west) one clean frame is the CANONICAL face:
-- its face block is pasted over every other frame of that direction, aligned by the skin patch so it follows the
-- head bob. Eyes, nose and cheeks are then identical in all frames. (north shows the back of the head: untouched.)
-- ---------------------------------------------------------------------------------------------------------------
do
  local st = dofile("C:/Users/Tofalu/Documents/Unreal Projects/VillageSimHD2D/tools/sprite_tools.lua")
  local HERO = ROOT .. "player_src/"
  local HAIR_MAP = {[23] = 18, [24] = 17, [22] = 19, [21] = 19, [16] = 17}
  local SKIN = {[4] = true, [5] = true, [31] = true, [32] = true}
  local FACE_ROWS = {10, 17}   -- rows searched for the face skin patch

  local function baseRecolor(g)
    -- PixelLab's hair is muted steel-blue; push it to the palette's vivid blues (head rows only)
    for y = 0, 15 do
      for x = 0, 47 do
        local m = HAIR_MAP[g[y][x]]
        if m then g[y][x] = m end
      end
    end
  end

  -- bounding box of the face = the LARGEST connected patch of skin pixels in the face rows. (Taking every skin pixel
  -- in the window is noisy: stray lit pixels in the hair or neck move the box by several pixels.)
  local function skinBox(g, xlo, xhi)
    local seen, best = {}, nil
    for y = FACE_ROWS[1], FACE_ROWS[2] do
      for x = xlo, xhi do
        local key = y * 100 + x
        if SKIN[g[y][x]] and not seen[key] then
          local comp = {x0 = x, x1 = x, y0 = y, y1 = y, n = 0}
          local stack = {{x, y}}
          seen[key] = true
          while #stack > 0 do
            local p = table.remove(stack)
            local cx, cy = p[1], p[2]
            comp.n = comp.n + 1
            if cx < comp.x0 then comp.x0 = cx end
            if cx > comp.x1 then comp.x1 = cx end
            if cy < comp.y0 then comp.y0 = cy end
            if cy > comp.y1 then comp.y1 = cy end
            for dy = -1, 1 do
              for dx = -1, 1 do
                local nx, ny = cx + dx, cy + dy
                if nx >= xlo and nx <= xhi and ny >= FACE_ROWS[1] and ny <= FACE_ROWS[2]
                   and SKIN[g[ny][nx]] and not seen[ny * 100 + nx] then
                  seen[ny * 100 + nx] = true
                  stack[#stack + 1] = {nx, ny}
                end
              end
            end
          end
          if not best or comp.n > best.n then best = comp end
        end
      end
    end
    if not best then return 99, -1, 99, -1 end
    return best.x0, best.x1, best.y0, best.y1
  end

  -- Horizontal centre of the hair mass (rows 0-14). It is far steadier frame to frame than any skin-pixel box (down-walk:
  -- hair centre varies by 0.4 px, the skin box centre by 1 px), so the face is anchored to it horizontally: the face no
  -- longer hops sideways between frames ("head jolts to the right" in the down walk).
  local HAIR_COLS = {[17] = true, [18] = true, [19] = true}
  local function hairCentre(g)
    local sx, n = 0, 0
    for y = 0, 14 do
      for x = 0, 47 do
        if HAIR_COLS[g[y][x]] then sx = sx + x; n = n + 1 end
      end
    end
    return n > 0 and sx / n or nil
  end

  -- canonical face per direction, taken from the walk frame that reads best
  local REF = {south = "walk/south_0.png", east = "walk/east_0.png", west = "walk/west_0.png"}
  local faces = {}
  for dir, file in pairs(REF) do
    local g = (st.loadQuantized(HERO .. file))
    baseRecolor(g)
    local x0, x1, y0, y1 = skinBox(g, 12, 36)
    -- anchor = horizontal centre of the face patch and its chin row (steadier than the top-left corner,
    -- because bangs hide a varying part of the forehead)
    local cx = math.floor((x0 + x1) / 2)
    local block = {}
    for y = y0 - 1, y1 do
      for x = x0 - 1, x1 + 1 do
        local v = g[y][x]
        if v == 19 and y >= y0 - 1 and y <= y0 + 1 then v = 18 end -- cyan glow irises -> plain blue irises
        block[#block + 1] = {x - cx, y - y1, v}
      end
    end
    faces[dir] = {block = block, rcx = cx, rchin = y1, rhair = hairCentre(g)}
  end
  -- PixelLab draws the two sides differently (east: blue iris, west: a dark dot). Use the east face mirrored for the
  -- west so left/right match; the west reference frame is only used to know where its face patch normally sits.
  do
    local east, west = faces.east, faces.west
    local mirrored = {}
    for _, p in ipairs(east.block) do mirrored[#mirrored + 1] = {-p[1], p[2], p[3]} end
    west.block = mirrored
  end

  specs.hero = {
    debug = {},
    name = "player_walk",
    src = HERO,
    walkFrames = 6,
    runFrames = 6,  -- running-6-frames (2026-11-14), player_src/run/
    runDur = 0.08,
    cutY = 40,
    idleDur = 0.45,
    walkDur = 0.1,
    recolor = function(g, dirName)
      baseRecolor(g)
      local face = faces[dirName]
      if not face then return end
      local x0, x1, y0, y1 = skinBox(g, 12, 36)
      if x0 > x1 then return end
      -- the head only bobs a pixel or two; a skin patch far from where it normally sits was mis-detected
      -- (hand, neck, or a hair-covered face): leave that frame as generated rather than paste a second face
      local hc = hairCentre(g)
      local skinCx = math.floor((x0 + x1) / 2)
      -- x: reference position shifted by how far the HAIR moved; y: the chin row of this frame (follows the head bob)
      local cx = (hc and face.rhair) and (face.rcx + math.floor(hc - face.rhair + 0.5)) or skinCx
      specs.hero.debug[#specs.hero.debug + 1] = string.format("%s centre %d chin %d (ref %d,%d) skin-centre %d", dirName, cx, y1, face.rcx, face.rchin, skinCx)
      if math.abs(skinCx - face.rcx) > 3 or math.abs(y1 - face.rchin) > 2 then return end   -- mis-detected face patch
      for _, p in ipairs(face.block) do
        local v = p[3]
        if v ~= 0 then
          local x, y = cx + p[1], y1 + p[2]
          if x >= 0 and x < 48 and y >= 0 and y < 48 then g[y][x] = v end
        end
      end
    end,
  }
end

-- Blacksmith (2026-11-14 remake, PixelLab v3 from text, "Village Blacksmith" 00a78c76-...): walking-6-frames.
-- The template walk drops the hammer and slims the side views, so the idle is built from walk frame 0 (idleFrame).
specs.blacksmith = {
  name = "blacksmith",
  src = ROOT .. "smith_src/",
  walkFrames = 6,
  idleFrame = 0,
  cutY = 34,
  -- His design has no blue (the only steel, the hammer, is not in the walk), but the walk's east and north views drew the
  -- trousers blue-grey while the west kept them brown: after the Endesga clamp, 5a6988 (23) -> 733e39 (6),
  -- 3a4466 (24) and 262b44 (25) -> 3e2731 (7), so all four directions wear the same trousers.
  recolor = function(g, dirName)
    for y = 0, 47 do
      for x = 0, 47 do
        local v = g[y][x]
        if v == 23 then g[y][x] = 6
        elseif v == 24 or v == 25 then g[y][x] = 7
        end
      end
    end
  end,
  idleDur = 0.45,
  walkDur = 0.1,
}

-- PixelLab supplied the rotations. The animation quota ran out, so derive each gait from its own still.
specs.innkeeper = {
  name = "innkeeper", src = ROOT .. "innkeeper_src/", walkFrames = 6, runFrames = 6,
  cutY = 37, proceduralMotion = {legRows = 7, walk = 2, run = 4},
}
specs.farmer = {
  name = "farmer", src = ROOT .. "farmer_src/", walkFrames = 6, runFrames = 6,
  cutY = 35, proceduralMotion = {legRows = 14, walk = 3, run = 5},
}

return specs
