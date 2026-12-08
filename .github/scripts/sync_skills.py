"""Stage a Skill Bank snapshot in a clean LandBnk checkout."""

import argparse
import json
import os
from pathlib import Path
import re
import shutil
import subprocess


SKILL_NAME = re.compile(r"[a-z0-9]+(?:-[a-z0-9]+)*")
MANAGED = Path(".agents/skill-bank")
SKILLS = Path(".agents/skills")
MANIFEST = "skills.json"


def git(repo, *args):
    return subprocess.check_output(["git", "-C", str(repo), *args])


def tracked_plugins(source):
    files = {}
    skills = {}
    entries = git(source, "ls-tree", "-rz", "HEAD", "--", "plugins")
    for entry in entries.split(b"\0"):
        if not entry:
            continue
        metadata, filename = entry.split(b"\t", 1)
        mode, _, _ = metadata.split()
        path = Path(os.fsdecode(filename))
        files[path] = mode
        parts = path.parts
        if len(parts) == 5 and parts[2] == "skills" and parts[4] == "SKILL.md":
            _, plugin, _, name, _ = parts
            if not SKILL_NAME.fullmatch(plugin) or not SKILL_NAME.fullmatch(name) or name in skills:
                raise ValueError(f"Invalid or duplicate skill directory: {path.parent}")
            skills[name] = plugin

    plugins = set(skills.values())
    return {path: mode for path, mode in files.items() if path.parts[1] in plugins}, skills


def link_target(plugin, name):
    return f"../skill-bank/plugins/{plugin}/skills/{name}"


def read_manifest(package_root):
    if not os.path.lexists(package_root):
        return {}

    manifest = package_root / MANIFEST
    if package_root.is_symlink() or manifest.is_symlink() or not manifest.is_file():
        raise ValueError(f"Existing package directory is unmanaged: {package_root}")

    skills = json.loads(manifest.read_text(encoding="utf-8"))
    if not isinstance(skills, dict) or any(
        not SKILL_NAME.fullmatch(name)
        or not isinstance(plugin, str)
        or not SKILL_NAME.fullmatch(plugin)
        for name, plugin in skills.items()
    ):
        raise ValueError(f"Invalid skill ownership manifest: {manifest}")
    return skills


def sync(source, destination):
    if git(destination, "status", "--porcelain", "--untracked-files=all"):
        raise ValueError("LandBnk checkout must be clean before syncing")

    package_root = destination / MANAGED
    skills_root = destination / SKILLS
    for directory in (skills_root.parent, skills_root):
        if directory.is_symlink() or (directory.exists() and not directory.is_dir()):
            raise ValueError(f"Expected a regular directory: {directory}")

    files, skills = tracked_plugins(source)
    previous = read_manifest(package_root)
    for name in sorted(previous.keys() | skills.keys()):
        link = skills_root / name
        if os.path.lexists(link) and (
            name not in previous
            or not link.is_symlink()
            or os.readlink(link) != link_target(previous[name], name)
        ):
            raise ValueError(f"Existing skill is unmanaged: {link}")

    for path, mode in files.items():
        if mode not in (b"100644", b"100755"):
            raise ValueError(f"Expected a regular file in the source commit: {path}")

    stage = []
    if package_root.exists():
        shutil.rmtree(package_root)
        stage.append(MANAGED)

    if skills:
        package_root.mkdir(parents=True)
        # Read the actual commit so an untracked file or a dirty checkout cannot leak.
        plugin_paths = sorted(f"plugins/{plugin}" for plugin in set(skills.values()))
        command = ["git", "-C", str(source), "archive", "HEAD", "--", *plugin_paths]
        with subprocess.Popen(command, stdout=subprocess.PIPE) as archive:
            subprocess.run(
                ["tar", "-xf", "-", "-C", str(package_root)], stdin=archive.stdout, check=True
            )
            if archive.wait():
                raise ValueError("Could not archive the Skill Bank plugins")

        for path in files:
            if not (package_root / path).is_file():
                raise ValueError(f"Git archive omitted tracked plugin file: {path}")

        (package_root / MANIFEST).write_text(
            json.dumps(skills, indent=2, sort_keys=True) + "\n", encoding="utf-8"
        )
        if MANAGED not in stage:
            stage.append(MANAGED)

    skills_root.mkdir(parents=True, exist_ok=True)
    for name in sorted(previous.keys() | skills.keys()):
        link = skills_root / name
        if not link.is_symlink() and name not in skills:
            continue
        if link.is_symlink():
            link.unlink()
        if name in skills:
            link.symlink_to(link_target(skills[name], name), target_is_directory=True)
        stage.append(SKILLS / name)

    if stage:
        git(destination, "add", "-f", "-A", "--", *map(str, stage))
    print(f"Synced {len(skills)} Skill Bank skills: {', '.join(sorted(skills))}")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("source", type=Path)
    parser.add_argument("destination", type=Path)
    args = parser.parse_args()
    try:
        sync(args.source, args.destination)
    except (OSError, ValueError, subprocess.CalledProcessError) as error:
        parser.exit(1, f"Skill sync failed: {error}\n")
