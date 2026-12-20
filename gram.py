"""Bootstrap the local reader and authorize Telegram on the first run."""

import os
import subprocess
import sys
import venv
from pathlib import Path

root = Path(__file__).resolve().parent
env = root / ".venv"
python = env / ("Scripts/python.exe" if os.name == "nt" else "bin/python")
requirements = root / "requirements.txt"
stamp = env / ".requirements"

if sys.version_info < (3, 10):
    sys.exit("GPT Gram requires Python 3.10 or later.")
if not python.exists():
    venv.create(env, with_pip=True)
if not stamp.exists() or stamp.read_bytes() != requirements.read_bytes():
    subprocess.run([python, "-m", "pip", "install", "-r", requirements], check=True, stdout=sys.stderr)
    stamp.write_bytes(requirements.read_bytes())

sys.exit(subprocess.call([python, root / "scripts/gram.py", *(sys.argv[1:] or ["login"])]))
