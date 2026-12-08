"""Where the server keeps its .env, cache and logs.

Run from a repo checkout, everything stays in the repo (as before packaging): .env,
.cache/ and logs/ next to pyproject.toml. Installed as a package (e.g. with uvx), the
API key comes from the environment and the cache and logs go to the user cache dir
(~/.cache/concert-setlists-mcp, or $XDG_CACHE_HOME/concert-setlists-mcp).
"""

import os
from pathlib import Path

_REPO_DIR = Path(__file__).resolve().parent.parent
IN_CHECKOUT = (_REPO_DIR / "pyproject.toml").is_file()

if IN_CHECKOUT:
    ENV_FILE: Path | None = _REPO_DIR / ".env"
    DEFAULT_CACHE_PATH = _REPO_DIR / ".cache" / "setlistfm"
    DEFAULT_LOG_DIR = _REPO_DIR / "logs"
else:
    ENV_FILE = None
    _DATA_DIR = Path(os.environ.get("XDG_CACHE_HOME") or Path.home() / ".cache") / "concert-setlists-mcp"
    DEFAULT_CACHE_PATH = _DATA_DIR / "setlistfm"
    DEFAULT_LOG_DIR = _DATA_DIR / "logs"
