"""Static Landsmith entrypoint checks. Never execute the target scripts."""
import argparse
import hashlib
import os
from pathlib import Path
import stat
import subprocess
import sys

parser = argparse.ArgumentParser(description=__doc__)
parser.add_argument("repo", type=Path)
parser.add_argument("--require-validation", action="store_true")
args = parser.parse_args()
env = {k: v for k, v in os.environ.items()
       if not k.startswith(("GIT_", "BASH_FUNC_")) and k not in ("BASH_ENV", "ENV", "SHELLOPTS", "BASHOPTS")}


def git(*cmd):
    return subprocess.run(["git", "-C", str(args.repo.resolve()), "-c",
                           "core.fsmonitor=false", *cmd], capture_output=True, env=env)


root = git("rev-parse", "--show-toplevel")
if root.returncode:
    sys.exit("ERROR: expected a Git worktree")
args.repo = Path(os.fsdecode(root.stdout.rstrip(b"\n")))
base = args.repo / ".landsmith"
if base.is_symlink() or not base.is_dir():
    sys.exit("ERROR: .landsmith must be a real directory at the Git root")
errors = []


def check(name, required):
    path = base / name
    rel = ".landsmith/" + name
    tracked = git("ls-files", "--stage", "--", rel)
    if tracked.returncode:
        errors.append(rel + ": cannot read index")
        return
    if not os.path.lexists(path):
        deleted = git("diff", "--cached", "--no-renames", "--no-ext-diff",
                      "--diff-filter=D", "--name-only", "--", rel)
        if required or tracked.stdout or deleted.returncode or deleted.stdout:
            errors.append(rel + ": missing or removed from worktree")
        else:
            print(rel + ": absent (validation skipped)")
        return
    mode = path.lstat()
    if not stat.S_ISREG(mode.st_mode) or mode.st_nlink != 1:
        errors.append(rel + ": unsafe path or shared inode")
        return
    problems = []
    if not mode.st_mode & stat.S_IXUSR:
        problems.append("missing executable bit")
    if tracked.stdout and not tracked.stdout.startswith(b"100755 "):
        problems.append("index mode differs from 100755; verify proposed mode change")
    ignored = git("check-ignore", "-q", "--", rel)
    if ignored.returncode != 1:
        problems.append("ignored or ignore check failed")
    data = path.read_bytes()
    if not data.startswith(b"#!/bin/bash\n") or b"\r" in data or b"\x00" in data:
        problems.append("expected /bin/bash shebang, LF text")
    if b"set -euo pipefail" not in data.splitlines():
        problems.append("missing strict mode line")
    if b"LANDSMITH_CACHE_DIR" in data:
        problems.append("custom cache override")
    if subprocess.run(["/bin/bash", "--noprofile", "--norc", "-n"], input=data,
                      env=env, cwd=args.repo, capture_output=True).returncode:
        problems.append("Bash syntax error")
    if problems:
        errors.append(rel + ": " + "; ".join(problems))
    else:
        print(rel + ": static checks passed, SHA-256 " + hashlib.sha256(data).hexdigest())


check("setup.sh", True)
check("validate.sh", args.require_validation)
if errors:
    sys.exit("\n".join(errors))
