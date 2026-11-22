"""Build the Win64 life runner using the ABI of the installed UE 5.8 editor."""
import json
import os
from pathlib import Path
import re
import subprocess
import sys
import tempfile
import time


ROOT = Path(__file__).resolve().parents[1]
OUTPUT = ROOT / "Saved" / "LifeRunner" / "LifeRunner.exe"
MODULE = ROOT / "Source" / "VillageSimHD2D"
SOURCE = Path(__file__).resolve().with_name("life_runner")
EDITOR = Path("Intermediate/Build/Win64/x64/UnrealEditor/Development")


def engine_root():
    default = Path(os.environ.get("ProgramFiles", r"C:\Program Files")) / "Epic Games/UE_5.8"
    engine = Path(os.environ.get("VILLAGE_UE_ROOT", default)) / "Engine"
    version = engine / "Build/Build.version"
    if not version.is_file():
        raise RuntimeError(f"UE 5.8 not found at {engine}. Set VILLAGE_UE_ROOT to the installation directory.")
    data = json.loads(version.read_text(encoding="utf-8-sig"))
    if (data["MajorVersion"], data["MinorVersion"], data["PatchVersion"]) != (5, 8, 0):
        raise RuntimeError(f"Unsupported Unreal version in {version}. This runner requires UE 5.8.0.")
    return engine


def required(path):
    if not path.is_file():
        raise RuntimeError(f"Missing {path}. Build the project's Development Win64 editor with the installed UE 5.8.")
    return path


def toolchain(response):
    include_dirs = [Path(match.group(1)) for line in response
                    if (match := re.match(r'/external:I\s+"([^"]+)"', line, re.I))]
    compiler = next((path.parent for path in include_dirs if path.name.lower() == "include"
                     and path.parent.parent.name.upper() == "MSVC"), None)
    sdk = next((path.parent for path in include_dirs if path.name.lower() == "ucrt"
                and path.parent.parent.name.lower() == "include"), None)
    if compiler is None or sdk is None:
        raise RuntimeError("The editor .Shared.rsp does not identify the MSVC and Windows SDK include paths.")
    tools = compiler / "bin/Hostx64/x64"
    libs = sdk.parent.parent / "Lib" / sdk.name
    return required(tools / "cl.exe"), required(tools / "link.exe"), (
        compiler / "lib/x64", libs / "ucrt/x64", libs / "um/x64"
    )


def build():
    import msvcrt

    engine = engine_root()
    settings = ROOT / EDITOR / "VillageSimHD2D"
    response = required(settings / "VillageSimHD2D.Shared.rsp")
    mapping = required(settings / "Definitions.VillageSimHD2D.h")
    build_info = required(ROOT / "Binaries/Win64/VillageSimHD2DEditor.target")
    receipt = json.loads(build_info.read_text(encoding="utf-8-sig"))["Version"]
    installed = json.loads((engine / "Build/Build.version").read_text(encoding="utf-8-sig"))
    if any(receipt[k] != installed[k] for k in ("MajorVersion", "MinorVersion", "PatchVersion", "Changelist")):
        raise RuntimeError("The editor build receipt and the installed Unreal engine differ. Rebuild the editor first.")
    modules = [required(base / "Binaries/Win64/UnrealEditor.modules") for base in (ROOT, engine)]
    build_ids = [json.loads(path.read_text(encoding="utf-8-sig"))["BuildId"] for path in modules]
    if build_ids[0] != build_ids[1] or receipt.get("BuildId") != build_ids[0]:
        raise RuntimeError("The project and engine editor modules have different build IDs. Rebuild the editor first.")
    defs = mapping.read_text(encoding="utf-8")
    match = re.search(r'#include "(SharedDefinitions\.[^"]+)"', defs)
    if not match:
        raise RuntimeError(f"Unsupported generated definitions format in {mapping}")
    matches = list((ROOT / "Intermediate/Build/Win64/x64/VillageSimHD2DEditor/Development").rglob(match[1]))
    if len(matches) != 1:
        raise RuntimeError(f"Expected one matching {match[1]} in the Development editor intermediates, found {len(matches)}.")
    shared = matches[0]
    libraries = [required(engine / EDITOR / name / f"UnrealEditor-{name}.lib") for name in ("Core", "Json")]
    sources = [*sorted(SOURCE.glob("*.cpp")), *(MODULE / "Private" / f"{name}.cpp"
               for name in ("VillageLife", "VillageData", "VillageCommissions", "VillageQuests"))]
    inputs = [*sources, *SOURCE.glob("*.h"), MODULE / "Public/VillageLife.h", MODULE / "Public/VillageData.h",
              MODULE / "Public/VillageCommissions.h", MODULE / "Public/VillageQuests.h",
              response, mapping, shared, *modules, *libraries, Path(__file__)]
    OUTPUT.parent.mkdir(parents=True, exist_ok=True)
    with (OUTPUT.parent / "build.lock").open("a+b", buffering=0) as lock:
        lock.seek(0)
        deadline = time.monotonic() + 120
        while True:
            try:
                msvcrt.locking(lock.fileno(), msvcrt.LK_NBLCK, 1)
                break
            except OSError:
                if time.monotonic() >= deadline:
                    raise RuntimeError("Timed out waiting for another life runner build.")
                time.sleep(0.25)
        if OUTPUT.exists() and max(path.stat().st_mtime_ns for path in inputs) <= OUTPUT.stat().st_mtime_ns:
            return OUTPUT
        _compile(engine, sources, libraries, response, defs, shared)
    return OUTPUT


def _compile(engine, sources, libraries, response, defs, shared):
    options = response.read_text(encoding="utf-8").splitlines()
    compiler, linker, lib_dirs = toolchain(options)
    allowed = ("Runtime/Core/Public", "Runtime/Json/Public", "Runtime/TraceLog/Public", "Runtime/AutoRTFM/Public",
               "ThirdParty/GuidelinesSupportLibrary", "ThirdParty/AtomicQueue", "ThirdParty/RapidJSON")
    options = [line for line in options if not line.startswith('/I ') or any(part in line for part in allowed)]
    log_path = OUTPUT.with_suffix(".log")
    with tempfile.TemporaryDirectory(dir=OUTPUT.parent) as temp, log_path.open("wb") as log:
        directory = Path(temp)
        for suffix in ("API", "NON_ATTRIBUTED_API"):
            defs = defs.replace(f"#define VILLAGESIMHD2D_{suffix} DLLEXPORT", f"#define VILLAGESIMHD2D_{suffix}")
        definitions = directory / "Definitions.h"
        definitions.write_text(defs, encoding="utf-8")
        (directory / shared.name).write_bytes(shared.read_bytes())
        options += ["/TP", "/GR-", "/std:c++20", f'/I"{MODULE / "Public"}"', f'/FI"{definitions}"']
        objects = []
        try:
            for source in sources:
                obj = directory / (source.stem + ".obj")
                objects.append(obj)
                rsp = obj.with_suffix(".rsp")
                rsp.write_text("\n".join([*options, f'/Fo"{obj}"', f'"{source}"']) + "\n", encoding="utf-8")
                subprocess.run([str(compiler), "@" + str(rsp)], cwd=engine / "Source", stdout=log,
                               stderr=subprocess.STDOUT, check=True, timeout=90)
            exe = directory / OUTPUT.name
            subprocess.run([str(linker), "/NOLOGO", "/SUBSYSTEM:CONSOLE", "/OUT:" + str(exe),
                            *("/LIBPATH:" + str(path) for path in lib_dirs),
                            *map(str, objects), *map(str, libraries), "kernel32.lib"],
                           cwd=directory, stdout=log, stderr=subprocess.STDOUT, check=True, timeout=60)
        except (subprocess.CalledProcessError, subprocess.TimeoutExpired) as error:
            raise RuntimeError(f"Could not build the life runner. See {log_path}") from error
        exe.replace(OUTPUT)


if __name__ == "__main__":
    try:
        start = time.perf_counter()
        print(f"{build()} ({time.perf_counter() - start:.2f} s)")
    except (RuntimeError, OSError) as error:
        sys.exit(str(error))
