import os
import sys
import subprocess
import shutil

DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

def build():
    os.chdir(DIR)
    print(f"Building standalone executables in: {DIR}")

    # Remove stale spec file to ensure fresh configuration
    spec_path = os.path.join(DIR, "SpotifyToYTMusic.spec")
    if os.path.exists(spec_path):
        try:
            os.remove(spec_path)
            print("Removed stale SpotifyToYTMusic.spec")
        except Exception:
            pass

    # Build single-file executable with collected ytmusicapi data
    cmd = [
        sys.executable,
        "-m",
        "PyInstaller",
        "--name=SpotifyToYTMusic",
        "--onefile",
        "--windowed",
        "--add-data=src;src",
        "--add-data=final_playlist_tracks.json;.",
        "--collect-data=ytmusicapi",
        "--hidden-import=webview",
        "--hidden-import=webview.platforms.winforms",
        "--hidden-import=webview.platforms.edgechromium",
        "--hidden-import=ytmusicapi",
        "--hidden-import=ytmusicapi.auth",
        "--hidden-import=browser_cookie3",
        "--hidden-import=clr_loader",
        "--hidden-import=pythonnet",
        "--clean",
        "-y",
        "app.py"
    ]

    print("Running command:", " ".join(cmd))
    res = subprocess.run(cmd)

    if res.returncode == 0:
        dist_exe = os.path.join(DIR, "dist", "SpotifyToYTMusic.exe")
        root_exe = os.path.join(DIR, "SpotifyToYTMusic.exe")
        
        # Copy to project root so the user can double-click it right in the main folder!
        if os.path.exists(dist_exe):
            shutil.copyfile(dist_exe, root_exe)
            print(f"Copied standalone EXE directly to root: {root_exe}")

        print("\n" + "="*50)
        print(f"SUCCESS! Standalone single-file EXE is ready at:")
        print(f"1. {root_exe}")
        print(f"2. {dist_exe}")
        print("="*50)
    else:
        print("\nBuild failed with exit code:", res.returncode)
        sys.exit(res.returncode)

if __name__ == "__main__":
    build()
