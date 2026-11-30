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

    icon_path = os.path.join(DIR, "assets", "icon.ico")
    cmd = [
        sys.executable,
        "-m",
        "PyInstaller",
        "--name=SpotifyToYTMusic",
        "--onedir",
        "--windowed",
        "--add-data=src;src",
        "--add-data=assets;assets",
        f"--icon={icon_path}",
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
        zip_base = os.path.join(DIR, "dist", "SpotifyToYTMusic-v1.0.0-windows-x64")
        shutil.make_archive(zip_base, "zip", dist_dir)
        build_root_launcher(DIR)
        print("\n" + "=" * 55)
        print(f"SUCCESS! Fast-launch EXE ready at:\n  {os.path.join(DIR, 'SpotifyToYTMusic.exe')}")
        print(f"Core app folder:\n  {exe_path}")
        print(f"Zipped release bundle ready at:\n  {zip_base}.zip")
        print("=" * 55)
    else:
        print("\nBuild failed with exit code:", res.returncode)
        sys.exit(res.returncode)


def build_root_launcher(root_dir: str) -> None:
    """Compiles a tiny native .exe launcher in the root folder pointing to dist/SpotifyToYTMusic/SpotifyToYTMusic.exe."""
    csc = r"C:\Windows\Microsoft.NET\Framework64\v4.0.30319\csc.exe"
    if not os.path.exists(csc):
        return
    cs_code = """using System;
using System.Diagnostics;
using System.IO;

class Launcher {
    static void Main() {
        string baseDir = AppDomain.CurrentDomain.BaseDirectory;
        string target = Path.Combine(baseDir, "dist", "SpotifyToYTMusic", "SpotifyToYTMusic.exe");
        if (!File.Exists(target)) return;
        ProcessStartInfo psi = new ProcessStartInfo(target);
        psi.WorkingDirectory = baseDir;
        psi.UseShellExecute = false;
        Process.Start(psi);
    }
}
"""
    cs_path = os.path.join(root_dir, "build", "Launcher.cs")
    os.makedirs(os.path.dirname(cs_path), exist_ok=True)
    with open(cs_path, "w", encoding="utf-8") as f:
        f.write(cs_code)
    out_exe = os.path.join(root_dir, "SpotifyToYTMusic.exe")
    icon_arg = f"/win32icon:{os.path.join(root_dir, 'assets', 'icon.ico')}"
    subprocess.run([csc, "/nologo", "/target:winexe", icon_arg, f"/out:{out_exe}", cs_path], check=False)


if __name__ == "__main__":
    build()
