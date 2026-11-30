import os
import sys

def get_base_dir() -> str:
    """Returns the directory of the executable if bundled, or repo root if running from source."""
    if getattr(sys, "frozen", False):
        return os.path.dirname(os.path.abspath(sys.executable))
    return os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

def get_resource_path(relative_path: str) -> str:
    """
    Returns the path to a resource file.
    Checks next to the executable first, then in the PyInstaller bundle directory (sys._MEIPASS).
    """
    base_dir = get_base_dir()
    local_path = os.path.join(base_dir, relative_path)
    if os.path.exists(local_path):
        return local_path

    if getattr(sys, "frozen", False) and hasattr(sys, "_MEIPASS"):
        bundle_path = os.path.join(sys._MEIPASS, relative_path)
        if os.path.exists(bundle_path):
            return bundle_path

    return local_path

def get_file_path(filename: str) -> str:
    """Returns a path for user/runtime files (like browser.json or logs) in the base directory."""
    return os.path.join(get_base_dir(), filename)
