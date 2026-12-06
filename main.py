"""CROSSROADS launcher.

This tiny file is the only thing baked into the APK. On every start it asks
GitHub for the newest game code (game_core.py) and runs it, so game updates
need NO new APK and NO reinstall.

Order of sources (highest CORE_VERSION wins):
  1. fresh download from GitHub
  2. last good download cached on the phone (works offline)
  3. the copy bundled inside the APK (always works)
If a source crashes while starting, the next one is used.
"""
import os
import re
import traceback
import types

from kivy.app import App
from kivy.uix.label import Label

REMOTE_URL = "https://raw.githubusercontent.com/redClue73/crossroads/main/game_core.py"
TIMEOUT = 3          # seconds to wait for the network at startup
HERE = os.path.dirname(os.path.abspath(__file__))


def _version(src):
    m = re.search(r"^CORE_VERSION\s*=\s*(\d+)", src, re.M)
    return int(m.group(1)) if m else -1


def _valid(src):
    try:
        compile(src, "game_core.py", "exec")
        return "class CrossroadsApp" in src and _version(src) >= 0
    except Exception:
        return False


def _download(url=None):
    import time
    import urllib.request
    import ssl
    ctx = None
    try:
        import certifi
        ctx = ssl.create_default_context(cafile=certifi.where())
    except Exception:
        pass
    target = url or REMOTE_URL
    if target.startswith("http"):
        target += ("&" if "?" in target else "?") + "t=%d" % int(time.time())   # skip caches
    req = urllib.request.Request(target, headers={"Cache-Control": "no-cache"})
    with urllib.request.urlopen(req, timeout=TIMEOUT, context=ctx) as r:
        return r.read().decode("utf-8")


def _read(path):
    try:
        with open(path, encoding="utf-8") as f:
            return f.read()
    except Exception:
        return None


class Launcher(App):
    title = "Crossroads"
    remote_url = None            # tests may override

    def build(self):
        cache = os.path.join(self.user_data_dir, "game_core_cache.py")
        sources = []
        try:
            src = _download(self.remote_url)
            if _valid(src):
                sources.append(("online", src))
                os.makedirs(self.user_data_dir, exist_ok=True)
                with open(cache, "w", encoding="utf-8") as f:
                    f.write(src)
        except Exception:
            pass
        for name, path in (("cache", cache), ("bundled", os.path.join(HERE, "game_core.py"))):
            src = _read(path)
            if src and _valid(src):
                sources.append((name, src))
        sources.sort(key=lambda s: -_version(s[1]))     # newest version first
        errors = []
        for name, src in sources:
            try:
                mod = types.ModuleType("game_core")
                mod.__file__ = "game_core.py"
                exec(compile(src, "game_core.py", "exec"), mod.__dict__)
                core = mod.CrossroadsApp()
                root = core.build()
                self.core = core
                self.source = name
                return root
            except Exception:
                errors.append("%s: %s" % (name, traceback.format_exc()))
                if name == "cache" and os.path.exists(cache):
                    try:
                        os.remove(cache)          # never keep a broken download
                    except Exception:
                        pass
        return Label(text="Could not start the game.\n" + "\n".join(errors)[-600:],
                     halign="center")


if __name__ == "__main__":
    Launcher().run()
