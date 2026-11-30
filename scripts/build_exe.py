import os
import sys
import subprocess
import shutil

DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


def build():
    os.chdir(DIR)
    print(f"Building fast --onedir executable in: {DIR}")

    # Remove old single-file exe in root if present
    old_root_exe = os.path.join(DIR, "SpotifyToYTMusic.exe")
    if os.path.exists(old_root_exe):
        try:
            os.remove(old_root_exe)
        except Exception:
            pass

    # Remove stale spec file
    spec_path = os.path.join(DIR, "SpotifyToYTMusic.spec")
    if os.path.exists(spec_path):
        try:
            os.remove(spec_path)
        except Exception:
            pass

    cmd = [
        sys.executable,
        "-m",
        "PyInstaller",
        "--name=SpotifyToYTMusic",
        "--onedir",
        "--windowed",
        "--add-data=src;src",
        "--collect-data=ytmusicapi",
        "--hidden-import=webview",
        "--hidden-import=webview.platforms.winforms",
        "--hidden-import=webview.platforms.edgechromium",
        "--hidden-import=ytmusicapi",
        "--hidden-import=win32clipboard",
        "--hidden-import=win32con",
        "--hidden-import=clr_loader",
        "--hidden-import=pythonnet",
        "--clean",
        "-y",
        "app.py",
    ]

    print("Running command:", " ".join(cmd))
    res = subprocess.run(cmd)

    if res.returncode == 0:
        dist_dir = os.path.join(DIR, "dist", "SpotifyToYTMusic")
        exe_path = os.path.join(dist_dir, "SpotifyToYTMusic.exe")
        zip_base = os.path.join(DIR, "dist", "SpotifyToYTMusic-Windows")
        shutil.make_archive(zip_base, "zip", dist_dir)
        print("\n" + "=" * 55)
        print(f"SUCCESS! Fast-launch EXE ready at:\n  {exe_path}")
        print(f"Zipped release bundle ready at:\n  {zip_base}.zip")
        print("=" * 55)
    else:
        print("\nBuild failed with exit code:", res.returncode)
        sys.exit(res.returncode)


if __name__ == "__main__":
    build()
