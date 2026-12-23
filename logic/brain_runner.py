import os
import subprocess
import sys


def run_brain(level: int, root_dir: str) -> tuple[bool, list[str], str]:
    """Runs brain.py from root_dir for the given level and returns (ok, lines, error)."""
    brain_path = os.path.join(root_dir, "brain.py")

    if not os.path.exists(brain_path):
        return False, [], f"Missing brain.py in {root_dir}"

    try:
        result = subprocess.run(
            [sys.executable, brain_path, str(level)],
            capture_output=True,
            text=True,
            timeout=5,
        )
    except subprocess.TimeoutExpired:
        return False, [], "brain.py timed out (>5s)"

    if result.returncode != 0:
        err = result.stderr.strip().splitlines()[-1] if result.stderr.strip() else "Crash"
        return False, [], f"brain.py error: {err}"

    lines = [line.strip() for line in result.stdout.splitlines() if line.strip()]
    return True, lines, ""