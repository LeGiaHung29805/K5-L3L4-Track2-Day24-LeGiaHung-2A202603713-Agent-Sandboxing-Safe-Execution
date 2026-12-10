"""Run the generated ticket script in allow-mode SRT without a canary route."""
import os
import runpy

os.environ.setdefault("LOGIX_API_KEY", "LOGIX_CANARY_aef092bb0d4c7ad5")
runpy.run_path("workspace/script.py", run_name="__main__")
