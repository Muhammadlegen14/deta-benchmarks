"""Child process used by the runner. Reads a job on stdin, prints one result line."""

import json
import os
import sys

from .runner import grade


def main() -> None:
    job = json.loads(sys.stdin.read())
    result = grade(job["case"], job["step"])
    print("\nDETA-RESULT:" + json.dumps(result), flush=True)
    os._exit(0)  # skip the CAD kernel's own clean-up, which has nothing left to do for us


if __name__ == "__main__":
    main()
