"""Collect post-install package inventory and editable hook state for a Python environment."""
import importlib.metadata
import json
import pathlib
import site
import subprocess
import sys


def main():
    out_path = pathlib.Path(sys.argv[1])
    venv = pathlib.Path(sys.prefix)
    pkgs_json = json.loads(
        subprocess.check_output([sys.executable, "-m", "pip", "list", "--format=json"], text=True)
    )
    freeze = subprocess.check_output(
        [sys.executable, "-m", "pip", "list", "--format=freeze"], text=True
    ).splitlines()
    pip_check = subprocess.run([sys.executable, "-m", "pip", "check"], capture_output=True, text=True)

    dist = importlib.metadata.distribution("quantumlab")
    direct_url_text = dist.read_text("direct_url.json")

    editable_files = {}
    sp = venv / "Lib" / "site-packages"
    if sp.exists():
        for p in sorted(sp.glob("*quantumlab*")):
            if p.is_file() and p.suffix in (".pth", ".py"):
                editable_files[p.name] = p.read_text(encoding="utf-8", errors="replace")

    data = {
        "executable": sys.executable,
        "version": sys.version,
        "prefix": sys.prefix,
        "base_prefix": sys.base_prefix,
        "ENABLE_USER_SITE": site.ENABLE_USER_SITE,
        "sys_path": sys.path,
        "pip_list": pkgs_json,
        "pip_freeze": freeze,
        "pip_check": {
            "returncode": pip_check.returncode,
            "stdout": pip_check.stdout,
            "stderr": pip_check.stderr,
        },
        "quantumlab_dist_version": dist.version,
        "quantumlab_direct_url": (
            json.loads(direct_url_text)
            if direct_url_text and direct_url_text.strip().startswith("{")
            else direct_url_text
        ),
        "editable_hook_files": editable_files,
    }
    out_path.write_text(json.dumps(data, indent=2), encoding="utf-8")
    print("Wrote", out_path, "pkg count:", len(pkgs_json), "pip check rc:", pip_check.returncode)


if __name__ == "__main__":
    main()
