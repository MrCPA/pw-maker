import os
import shutil
import subprocess

VALID_BACKENDS = {"auto", "x11", "wayland"}


def detect_backend(config_value: str = "auto") -> str:
    if config_value not in VALID_BACKENDS:
        raise RuntimeError(
            f"Unknown clipboard backend '{config_value}'. "
            f"Valid options: {', '.join(sorted(VALID_BACKENDS))}"
        )
    if config_value != "auto":
        return config_value
    if os.environ.get("WAYLAND_DISPLAY"):
        return "wayland"
    return "x11"


def _get_clip_cmd(backend: str) -> tuple[str, list[str]]:
    if backend == "wayland":
        return "wl-copy", ["wl-copy"]
    return "xclip", ["xclip", "-selection", "clipboard"]


def copy_to_clipboard(text: str, config_value: str = "auto") -> None:
    backend = detect_backend(config_value)
    cmd, args = _get_clip_cmd(backend)

    if not shutil.which(cmd):
        raise RuntimeError(
            f"Clipboard backend '{backend}' requires '{cmd}' but it's not installed."
        )

    proc = subprocess.run(args, input=text.encode(), check=False)
    if proc.returncode != 0:
        raise RuntimeError(f"Failed to copy to clipboard via {cmd}")

    # Clear clipboard after 30 seconds
    _, clear_args = _get_clip_cmd(backend)
    subprocess.Popen(
        ["bash", "-c", f"sleep 30 && echo -n '' | {' '.join(clear_args)}"],
        stdout=subprocess.DEVNULL,
        stderr=subprocess.DEVNULL,
    )
