#!/usr/bin/env python3
import os,sys,subprocess
from pathlib import Path
root=Path(__file__).resolve().parent; venv=Path(os.environ.get('FEFO_PYTHON', str(root/'.venv/bin/python')))
if venv.exists() and str(Path(sys.executable).resolve()) != str(venv.resolve()): os.execv(str(venv),[str(venv),str(root/'run_tests.py')]+sys.argv[1:])
sys.exit(subprocess.run([str(root/'scripts/verify-all.sh')],cwd=root).returncode)
