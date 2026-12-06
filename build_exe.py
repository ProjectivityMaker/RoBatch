#!/usr/bin/env python3
"""
Build script for RoBatch.exe with improved PyInstaller options
to reduce VirusTotal false positives.
"""
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).parent
MAIN_SCRIPT = ROOT / "GameLauncher.py"
ICON = ROOT / "robatch_icon.png"
DIST = ROOT / "dist"
BUILD = ROOT / "build"

# Clean previous builds
for p in [DIST, BUILD]:
    if p.exists():
        import shutil
        shutil.rmtree(p)

# PyInstaller command with hardened options
cmd = [
    sys.executable, "-m", "PyInstaller",
    "--name=RoBatch",
    "--onefile",
    "--noconsole",                    # No console window (GUI app)
    "--clean",                        # Clean cache before build
    "--noconfirm",                    # Overwrite without asking
    f"--icon={ICON}",
    f"--distpath={DIST}",
    f"--workpath={BUILD}",
    f"--specpath={ROOT}",
    # Version metadata (reduces heuristic flags)
    "--version-file=version_info.txt",
    # Exclude unnecessary modules to reduce size/suspicion
    "--exclude-module=matplotlib",
    "--exclude-module=numpy",
    "--exclude-module=pandas",
    "--exclude-module=scipy",
    "--exclude-module=PIL._imagingft",  # Keep only needed PIL
    "--exclude-module=PIL.ImageQt",
    "--exclude-module=tkinter.test",
    "--exclude-module=unittest",
    "--exclude-module=pdb",
    "--exclude-module=doctest",
    # Hidden imports that PyInstaller might miss
    "--hidden-import=PIL._imaging",
    "--hidden-import=PIL.JpegImagePlugin",
    "--hidden-import=PIL.PngImagePlugin",
    "--hidden-import=PIL.GifImagePlugin",
    "--hidden-import=urllib.request",
    "--hidden-import=urllib.parse",
    "--hidden-import=json",
    "--hidden-import=queue",
    "--hidden-import=concurrent.futures",
    # Optimize
    "--strip",                        # Strip symbols
    "--optimize=2",                   # Python bytecode optimization
    str(MAIN_SCRIPT),
]

print("Building RoBatch.exe with hardened options...")
print("Command:", " ".join(cmd))
result = subprocess.run(cmd, cwd=ROOT)

if result.returncode == 0:
    exe_path = DIST / "RoBatch.exe"
    if exe_path.exists():
        size_mb = exe_path.stat().st_size / (1024 * 1024)
        print(f"\n[OK] Build successful!")
        print(f"[DIR] Output: {exe_path}")
        print(f"[PKG] Size: {size_mb:.1f} MB")
        print("\n[TIP] Next steps to further reduce false positives:")
        print("   1. Upload to VirusTotal for re-scan")
        print("   2. Consider code signing certificate ($200-600/yr) for best results")
        print("   3. Or try Nuitka: pip install nuitka && nuitka --onefile --noconsole GameLauncher.py")
    else:
        print("[ERR] Build completed but exe not found")
else:
    print(f"\n[ERR] Build failed with code {result.returncode}")
    sys.exit(1)