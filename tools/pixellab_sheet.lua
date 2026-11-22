-- Assemble a PixelLab character (4 directions: rotations + walk frames) into a game sheet.
--   * every frame is clamped to Endesga 32 and orphan pixels are removed (tools/sprite_tools.lua)
--   * tags match the importer/game: d/u/r/l-idle (2) then d/u/r/l-walk (N)
--   * idle = the direction's still + a 1px rigid breathing bob (rows above cutY move, the hem/feet stay)
--
--   local sheet = dofile(".../tools/pixellab_sheet.lua")
--   sheet.build{name="elder", src="<dir with rot_*.png and walk/*.png>", walkFrames=6, cutY=38, ...}

local T = "C:/Users/Tofalu/Documents/Unreal Projects/VillageSimHD2D/tools/"
local st = dofile(T .. "sprite_tools.lua")
local ROOT = "C:/Users/Tofalu/Documents/Unreal Projects/VillageSimHD2D/Content/Art/Sprites/"
local W, H = st.W, st.H

local M = {}

-- PixelLab names: south = toward camera (d), north = away (u), east = right (r), west = left (l)
local MAP = {d = "south", u = "north", r = "east", l = "west"}
local ORDER = {"d", "u", "r", "l"}

local function breathe(g, cutY)
  local out = st.newGrid()
  for y = 0, H - 1 do
    for x = 0, W - 1 do
      if g[y][x] ~= 0 and y < cutY then
        if y + 1 < H then out[y + 1][x] = g[y][x] end
      end
    end
  end
  for y = cutY, H - 1 do
    for x = 0, W - 1 do
      if g[y][x] ~= 0 then out[y][x] = g[y][x] end
    end
  end
  return (st.removeOrphans(out))
end

-- Move the legs from the still in a six-frame gait. Keep the torso and any carried props together.
local function stride(still, direction, index, count, legRows, amplitude)
  local bottom, left, right = 0, W - 1, 0
  for y = 0, H - 1 do
    for x = 0, W - 1 do
      if still[y][x] ~= 0 then
        bottom, left, right = math.max(bottom, y), math.min(left, x), math.max(right, x)
      end
    end
  end
  local joint, split = bottom - legRows, (left + right) / 2
  local step = math.sin(2 * math.pi * index / count)
  local bob = math.abs(step) > 0.5 and -1 or 0
  local side = direction == "r" or direction == "l"
  local out = st.newGrid()
  local function drawHalf(x0, x1, leg)
    local lift = math.min(legRows - 2, math.floor(math.max(0, leg) * amplitude + 0.5))
    local length = legRows - lift
    for y = 0, bottom - lift do
      local amount = math.max(0, y - joint) / length
      local sourceY = y <= joint and y or joint + math.floor(amount * legRows + 0.5)
      local dx = side and math.floor(leg * amount * amplitude + 0.5) or 0
      for x = x0, x1 do
        local pixel = still[sourceY][x]
        local nx, ny = x + dx, y + bob
        if pixel ~= 0 and nx >= 0 and nx < W and ny >= 0 then out[ny][nx] = pixel end
      end
    end
  end
  local middle = math.ceil(split)
  drawHalf(0, middle - 1, -step)
  drawHalf(middle, W - 1, step)
  return (st.removeOrphans(out))
end

function M.build(spec)
  local frames, tags = {}, {}
  local stats = {}
  local stills = {}
  -- optional per-character palette fix applied to every quantized frame (e.g. recolouring hair)
  local function load(path, dirName)
    local g, orphans = st.loadQuantized(path)
    if spec.recolor then spec.recolor(g, dirName) end
    return g, orphans
  end
  for _, v in ipairs(ORDER) do
    local dirName = MAP[v]
    -- spec.idleFrame = n: the idle is built from walk frame n instead of the rotation still, for characters whose walk was
    -- drawn differently from the still (props dropped, slimmer side view): idle and walk then share one drawing
    local stillPath = spec.idleFrame and (spec.src .. "walk/" .. dirName .. "_" .. spec.idleFrame .. ".png") or (spec.src .. "rot_" .. dirName .. ".png")
    local still, orphans = load(stillPath, dirName)
    stills[v] = still
    stats[#stats + 1] = string.format("%s still: %d orphans", v, orphans)
    frames[#frames + 1] = {g = still, dur = spec.idleDur or 0.45}
    frames[#frames + 1] = {g = breathe(still, spec.cutY), dur = spec.idleDur or 0.45}
    tags[#tags + 1] = {name = v .. "-idle", from = #frames - 1, to = #frames}
  end
  local function motion(v, kind, index, count)
    if spec.proceduralMotion then
      local config = spec.proceduralMotion
      return stride(stills[v], v, index, count, config.legRows, config[kind])
    end
    return load(spec.src .. kind .. "/" .. MAP[v] .. "_" .. index .. ".png", MAP[v])
  end
  for _, v in ipairs(ORDER) do
    local first = #frames + 1
    for i = 0, spec.walkFrames - 1 do
      local g = motion(v, "walk", i, spec.walkFrames)
      frames[#frames + 1] = {g = g, dur = spec.walkDur or 0.1}
    end
    tags[#tags + 1] = {name = v .. "-walk", from = first, to = #frames}
  end
  -- optional run (spec.runFrames, frames in <src>/run/): same clamp, cleanup and recolor (face) pass as the walk
  for _, v in ipairs(spec.runFrames and ORDER or {}) do
    local first = #frames + 1
    for i = 0, spec.runFrames - 1 do
      local g = motion(v, "run", i, spec.runFrames)
      frames[#frames + 1] = {g = g, dur = spec.runDur or 0.08}
    end
    tags[#tags + 1] = {name = v .. "-run", from = first, to = #frames}
  end

  local out = st.newSprite()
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
  return out, path, frames, stats
end

return M
