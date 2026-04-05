import os
import sys
from pathlib import Path

DEFAULTS = {
    "clipboard": "auto",
    "length": "16",
    "words": "4",
    "separator": "-",
    "exclude": "",
}

INT_KEYS = {"length", "words"}


DEFAULT_CONFIG_TEMPLATE = """\
# pw-maker configuration

# Clipboard backend: auto | x11 | wayland
# auto checks $WAYLAND_DISPLAY; falls back to x11
clipboard = auto

# Default password length
length = 16

# Default passphrase word count
words = 4

# Default passphrase separator
separator = -

# Characters to always exclude (for websites with bad password policies)
exclude =
"""


def config_path() -> Path:
    return Path(os.environ.get("XDG_CONFIG_HOME", Path.home() / ".config")) / "pw-maker" / "config"


def create_config() -> None:
    path = config_path()
    if path.exists():
        print(f"Config already exists: {path}")
        return
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(DEFAULT_CONFIG_TEMPLATE)
    print(f"Created config: {path}")


def load_config() -> dict:
    config = dict(DEFAULTS)
    path = config_path()
    if not path.exists():
        return config
    for line in path.read_text().splitlines():
        line = line.strip()
        if not line or line.startswith("#"):
            continue
        if "=" not in line:
            continue
        key, _, value = line.partition("=")
        key = key.strip()
        value = value.strip()
        if key not in DEFAULTS:
            print(f"Warning: unknown config key '{key}', ignoring.", file=sys.stderr)
            continue
        if key in INT_KEYS:
            try:
                int(value)
            except ValueError:
                print(f"Error: config key '{key}' must be an integer, got '{value}'.", file=sys.stderr)
                sys.exit(1)
        config[key] = value
    return config
