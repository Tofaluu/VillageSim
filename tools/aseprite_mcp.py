"""
Aseprite FastMCP Server for Claude Code / Claude Desktop.
Allows LLMs to create, manipulate, script, and export pixel-art assets in Aseprite.
"""

import os
import subprocess
import sys
import tempfile
from pathlib import Path
from typing import Optional
from fastmcp import FastMCP

# Default to Steam install on Windows if not set in environment
ASEPRITE_EXE = os.environ.get(
    "ASEPRITE_PATH",
    r"C:\Program Files (x86)\Steam\steamapps\common\Aseprite\Aseprite.exe"
)

mcp = FastMCP("Aseprite-MCP")


def _run_aseprite_cli(args: list[str]) -> tuple[int, str]:
    """Execute Aseprite CLI in batch mode and capture output."""
    cmd = [ASEPRITE_EXE, "--batch"] + args
    try:
        proc = subprocess.run(
            cmd,
            capture_output=True,
            text=True,
            check=False
        )
        output = (proc.stdout or "") + ("\n" + proc.stderr if proc.stderr else "")
        return proc.returncode, output.strip()
    except Exception as e:
        return 1, f"Failed to execute Aseprite CLI: {e}"


@mcp.tool()
def run_lua_script(lua_code: str) -> str:
    """Execute arbitrary Lua code in Aseprite.

    Useful for programmatic sprite manipulation, palette swapping, cel editing,
    and bulk animation processing.
    """
    with tempfile.NamedTemporaryFile("w", suffix=".lua", delete=False, encoding="utf-8") as f:
        f.write(lua_code)
        temp_lua = f.name

    try:
        code, out = _run_aseprite_cli(["--script", temp_lua])
        if code != 0:
            return f"Script Error (Exit code {code}):\n{out}"
        return f"Script executed successfully:\n{out}" if out else "Script executed successfully with no output."
    finally:
        if os.path.exists(temp_lua):
            os.remove(temp_lua)


@mcp.tool()
def create_sprite(width: int, height: int, output_path: str, color_mode: str = "rgb") -> str:
    """Create a new blank sprite canvas (.aseprite or .png) with specified dimensions and color mode (rgb or indexed)."""
    lua = f"""
    local colorMode = ColorMode.RGB
    if "{color_mode.lower()}" == "indexed" then
        colorMode = ColorMode.INDEXED
    end
    local s = Sprite({width}, {height}, colorMode)
    s:saveCopyAs([[{output_path}]])
    """
    return run_lua_script(lua)


@mcp.tool()
def export_spritesheet(
    source_path: str,
    output_png: str,
    output_json: str,
    sheet_type: str = "horizontal"
) -> str:
    """Export an .aseprite file to a spritesheet PNG and matching JSON metadata for Unreal Engine Paper2D/PaperZD."""
    sheet_flag = f"--sheet-type-{sheet_type}"
    args = [
        source_path,
        "--sheet", output_png,
        "--data", output_json,
        "--format", "json-array",
        "--list-tags",
        "--list-layers"
    ]
    code, out = _run_aseprite_cli(args)
    if code != 0:
        return f"Export Error (Exit code {code}):\n{out}"
    return f"Spritesheet exported successfully to {output_png} and {output_json}."


@mcp.tool()
def export_frame(source_path: str, frame_index: int, output_png: str) -> str:
    """Export a single frame from an .aseprite file as a PNG for inspection or portrait preview."""
    lua = f"""
    local s = Sprite{{ fromFile = [[{source_path}]] }}
    if not s then
        print("Error: Could not load sprite from " .. [[{source_path}]])
        return
    end
    local frame = s.frames[{frame_index + 1}]
    if not frame then
        print("Error: Frame index out of bounds")
        return
    end
    local img = Image(s.width, s.height, s.colorMode)
    img:drawSprite(s, frame)
    img:saveAs([[{output_png}]])
    print("Frame exported successfully.")
    """
    return run_lua_script(lua)


@mcp.tool()
def get_sprite_info(source_path: str) -> str:
    """Get metadata about an .aseprite file (dimensions, frame count, tags, layers, color mode)."""
    lua = f"""
    local s = Sprite{{ fromFile = [[{source_path}]] }}
    if not s then
        print("Error: Could not load sprite")
        return
    end
    print(string.format("Dimensions: %dx%d", s.width, s.height))
    print(string.format("Frames: %d", #s.frames))
    print(string.format("Layers: %d", #s.layers))
    for i, tag in ipairs(s.tags) do
        print(string.format("Tag: %s (frames %d-%d)", tag.name, tag.fromFrame.number, tag.toFrame.number))
    end
    """
    return run_lua_script(lua)


if __name__ == "__main__":
    mcp.run()
