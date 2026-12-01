"""Build a Windows x64 ZIP using the current uv project environment."""

from pathlib import Path
import platform
import subprocess
import sys
import sysconfig
from zipfile import ZIP_DEFLATED, ZipFile


def launcher(entrypoint: str) -> str:
    return "\r\n".join((
        "@echo off",
        "setlocal",
        'pushd "%~dp0" || exit /b 1',
        'set "PYTHONPATH="',
        'set "PYTHONNOUSERSITE=1"',
        f'"runtime\\python.exe" {entrypoint} %*',
        'set "status=%errorlevel%"',
        "popd",
        "exit /b %status%",
        "",
    ))


def main() -> None:
    if sys.platform != "win32" or platform.machine().upper() != "AMD64":
        raise SystemExit("Run this script with 64-bit Python on Windows.")
    if sys.prefix == sys.base_prefix:
        raise SystemExit("Run this script with the project virtual environment's Python.")
    if len(sys.argv) != 2:
        raise SystemExit("Usage: python scripts/package-windows-portable.py OUTPUT.zip")

    root = Path(__file__).resolve().parents[1]
    base = Path(sys.base_prefix)
    packages = Path(sysconfig.get_path("purelib"))
    output = Path(sys.argv[1]).resolve()
    output.parent.mkdir(parents=True, exist_ok=True)
    tracked = subprocess.check_output(["git", "ls-files", "-z"], cwd=root).decode("utf-8").split("\0")
    prefix = Path("CapsWriter-Offline")
    with ZipFile(output, "x", compression=ZIP_DEFLATED, compresslevel=4) as archive:
        for entry in filter(None, tracked):
            source = root / entry
            if source.is_file():
                archive.write(source, (prefix / entry).as_posix())
        for source in base.rglob("*"):
            relative = source.relative_to(base)
            if not source.is_file() or "site-packages" in relative.parts or "__pycache__" in relative.parts:
                continue
            archive.write(source, (prefix / "runtime" / relative).as_posix())
        # Copy the locked project wheels instead of shipping a venv that refers
        # to the build machine's Python installation via pyvenv.cfg.
        for source in packages.rglob("*"):
            relative = source.relative_to(packages)
            if source.is_file() and "__pycache__" not in relative.parts:
                archive.write(source, (prefix / "runtime" / "Lib/site-packages" / relative).as_posix())
        for name in ("start_server", "start_client"):
            archive.writestr((prefix / f"{name}.cmd").as_posix(), launcher(f"{name}.py"))
    print(f"Created {output} ({output.stat().st_size:,} bytes)")


if __name__ == "__main__":
    main()
