-- Render selected frames of an indexed .aseprite to an RGB contact sheet (explicit palette lookup,
-- so colours are exact) on a dark background. Usage:
--   local preview = dofile(".../tools/preview_sheet.lua")
--   preview(aseprite_path_or_sprite, {1,5,17}, 6, "C:/.../out.png", cols)
return function(src, frames, scale, outPng, cols)
  local spr = type(src) == "string" and app.open(src) or src
  local pal = spr.palettes[1]
  cols = cols or #frames
  local S = spr.width
  local rows = math.ceil(#frames / cols)
  local sheet = Image(cols * S, rows * S, ColorMode.RGB)
  sheet:clear(app.pixelColor.rgba(60, 70, 90, 255))
  for n, fi in ipairs(frames) do
    local im = Image(spr.spec); im:drawSprite(spr, fi)
    local ox, oy = ((n - 1) % cols) * S, math.floor((n - 1) / cols) * S
    for y = 0, S - 1 do
      for x = 0, S - 1 do
        local i = im:getPixel(x, y)
        if i ~= spr.transparentColor then
          local c = pal:getColor(i)
          sheet:putPixel(ox + x, oy + y, app.pixelColor.rgba(c.red, c.green, c.blue, 255))
        end
      end
    end
  end
  local out = Sprite(sheet.width, sheet.height, ColorMode.RGB)
  out.cels[1].image = sheet
  out:resize(sheet.width * scale, sheet.height * scale)
  out:saveCopyAs(outPng)
  out:close()
  if type(src) == "string" then spr:close() end
end
