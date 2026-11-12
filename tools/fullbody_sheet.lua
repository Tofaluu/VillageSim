-- Full-body 4-direction sprite sheets (48x48, Endesga 32) from three source views per character.
--
--   front (d)  : generated sprite
--   side  (r)  : generated sprite facing right; left (l) is the same art flipped
--   back  (u)  : derived from the front by a per-character repaint function (face -> hair, etc.)
--
-- Output matches the tag layout the importer/game expect:
--   d-idle(2) u-idle(2) r-idle(2) l-idle(2)  d-walk(4) u-walk(4) r-walk(4) l-walk(4)   (24 frames)
-- Idle = rigid body breathing bob (feet fixed). Walk = alternating legs + body bob; side views also swing the
-- legs forward/back. Each leg is moved independently and the gap above a lowered leg is filled.
--
-- Usage: local sheet = dofile(".../tools/fullbody_sheet.lua"); sheet.build(spec)

local T = "C:/Users/Tofalu/Documents/Unreal Projects/VillageSimHD2D/tools/"
local st = dofile(T .. "sprite_tools.lua")
local ROOT = "C:/Users/Tofalu/Documents/Unreal Projects/VillageSimHD2D/Content/Art/Sprites/"
local W, H = st.W, st.H

local M = {}

-- Move the body (everything above legY or outside the leg columns) by bodyDy, and each leg by its own (dx, dy).
local function pose(g, p, bodyDy, L, R)
  local out = st.newGrid()
  local function inLegs(x, y) return y >= p.legY and x >= p.x0 and x <= p.x1 end
  for y = 0, H - 1 do
    for x = 0, W - 1 do
      local v = g[y][x]
      if v ~= 0 and not inLegs(x, y) then
        local ny = y + bodyDy
        if ny >= 0 and ny < H then out[ny][x] = v end
      end
    end
  end
  for y = p.legY, H - 1 do
    for x = p.x0, p.x1 do
      local v = g[y][x]
      if v ~= 0 then
        local o = (x < p.split) and L or R
        local nx, ny = x + o.dx, y + o.dy
        if nx >= 0 and nx < W and ny >= 0 and ny < H then out[ny][nx] = v end
        -- lowered leg: stretch the top row down so no gap opens under the hips
        if y == p.legY and o.dy > 0 then
          for k = 1, o.dy do
            if ny - k >= 0 and out[ny - k][nx] == 0 then out[ny - k][nx] = v end
          end
        end
      end
    end
  end
  local cleaned = st.removeOrphans(out)
  return cleaned
end

local FRONT_WALK = {
  {body = 1, L = {dx = 0, dy = 1},  R = {dx = 0, dy = -1}},
  {body = 0, L = {dx = 0, dy = 0},  R = {dx = 0, dy = -2}},
  {body = 1, L = {dx = 0, dy = -1}, R = {dx = 0, dy = 1}},
  {body = 0, L = {dx = 0, dy = -2}, R = {dx = 0, dy = 0}},
}
local SIDE_WALK = {
  {body = 1, L = {dx = -2, dy = 0}, R = {dx = 2, dy = 0}},
  {body = 0, L = {dx = 0, dy = 0},  R = {dx = 0, dy = -2}},
  {body = 1, L = {dx = 2, dy = 0},  R = {dx = -2, dy = 0}},
  {body = 0, L = {dx = 0, dy = -2}, R = {dx = 0, dy = 0}},
}
local STAND = {dx = 0, dy = 0}

function M.build(spec)
  local front = st.loadQuantized(ROOT .. "Raw/" .. spec.front)
  local side = st.loadQuantized(ROOT .. "Raw/" .. spec.side)
  local back = spec.back(st.copyGrid(front))
  local views = {
    d = {g = front, p = spec.legs.d, walk = FRONT_WALK},
    u = {g = back, p = spec.legs.d, walk = FRONT_WALK},
    r = {g = side, p = spec.legs.r, walk = SIDE_WALK},
  }
  -- left = right flipped (legs params mirrored)
  local pr = spec.legs.r
  views.l = {
    g = st.flipX(side),
    p = {legY = pr.legY, x0 = W - 1 - pr.x1, x1 = W - 1 - pr.x0, split = W - pr.split},
    walk = SIDE_WALK, -- after the flip the "L" half (smaller x) is the near leg of the mirrored view; cycle still alternates
  }

  local out = st.newSprite()
  local frames, tags = {}, {}
  local order = {"d", "u", "r", "l"}

  for _, v in ipairs(order) do
    local view = views[v]
    local a = pose(view.g, view.p, 0, STAND, STAND)
    local b = pose(view.g, view.p, 1, STAND, STAND)
    frames[#frames + 1] = {g = a, dur = 0.45}
    frames[#frames + 1] = {g = b, dur = 0.45}
    tags[#tags + 1] = {name = v .. "-idle", from = #frames - 1, to = #frames}
  end
  for _, v in ipairs(order) do
    local view = views[v]
    local first = #frames + 1
    for _, w in ipairs(view.walk) do
      frames[#frames + 1] = {g = pose(view.g, view.p, w.body, w.L, w.R), dur = 0.125}
    end
    tags[#tags + 1] = {name = v .. "-walk", from = first, to = #frames}
  end

  for i = 2, #frames do out:newEmptyFrame() end
  local layer = out.layers[1]
  for i, f in ipairs(frames) do
    local fr = out.frames[i]
    local cel = layer:cel(fr)
    if cel then out:deleteCel(cel) end
    out:newCel(layer, fr, st.toImage(out.spec, f.g), Point(0, 0))
    fr.duration = f.dur
  end
  for _, t in ipairs(tags) do
    local nt = out:newTag(t.from, t.to)
    nt.name = t.name
    nt.aniDir = AniDir.FORWARD
  end

  local path = ROOT .. "Raw/" .. spec.name .. ".aseprite"
  out:saveAs(path)
  M.lastViews = {front = front, back = back, side = side}
  return out, path, frames
end

return M
