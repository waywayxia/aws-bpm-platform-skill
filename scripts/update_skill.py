"""Check the installed Skill against GitHub tags. Mutations require an explicit target or backup."""
import argparse
import fcntl
import hashlib
import io
import json
import os
from pathlib import Path, PurePosixPath
import re
import stat
import subprocess
import sys
import tempfile
import unicodedata
from zipfile import ZipFile, BadZipFile

NAME = "aws-bpm-platform"
REPO = "waywayxia/aws-bpm-platform-skill"
TAG = r"v[0-9]+[.][0-9]+[.][0-9]+"


def require(ok, code):
    if not ok:
        raise ValueError(code)


def version(path):
    require(path.is_dir() and not path.is_symlink(), "CHECK_INSTALL")
    file = path / "SKILL.md"
    require(file.is_file() and not file.is_symlink(), "CHECK_INSTALL")
    header = file.read_text(encoding="utf8").split("---", 2)
    require(
        len(header) == 3 and header[0] == "" and "name: " + NAME in header[1].splitlines(), "WRONG_SKILL"
    )
    found = re.findall(r'^  version: "([0-9]+[.][0-9]+[.][0-9]+)"$', header[1], re.M)
    require(len(found) == 1, "CHECK_VERSION")
    return "v" + found[0]


def digest(data):
    return hashlib.sha256(data).hexdigest()


def snapshot(root):
    require(root.is_dir() and not root.is_symlink(), "CHECK_INSTALL")
    files = {}
    for file in root.rglob("*"):
        require(not file.is_symlink(), "LINK_FOUND")
        rel = file.relative_to(root)
        if file.is_dir():
            continue
        require(file.is_file(), "SPECIAL_FILE")
        if file.name == ".DS_Store" or ("__pycache__" in rel.parts and file.suffix == ".pyc"):
            continue
        key = unicodedata.normalize("NFC", rel.as_posix())
        require(key not in files, "DUPLICATE_PATH")
        files[key] = digest(file.read_bytes())
    return files


def gh(*args):
    try:
        return subprocess.check_output(
            ["gh", *args], stderr=subprocess.DEVNULL, stdin=subprocess.DEVNULL, timeout=120
        )
    except (OSError, subprocess.SubprocessError):
        raise ValueError("CHECK_GITHUB_ACCESS") from None


def fetch(tag):
    require(re.fullmatch(TAG, tag), "CHECK_VERSION")
    raw = gh("api", "repos/" + REPO + "/zipball/" + tag)
    files = {}
    with ZipFile(io.BytesIO(raw)) as z:
        require(
            len(z.infolist()) <= 1000 and sum(i.file_size for i in z.infolist()) < 32 * 1024 ** 2,
            "ARCHIVE_SIZE",
        )
        for i in z.infolist():
            if i.is_dir():
                continue
            path = PurePosixPath(unicodedata.normalize("NFC", i.filename))
            require(
                not path.is_absolute()
                and len(path.parts) > 1
                and ".." not in path.parts
                and chr(92) not in i.filename
                and not stat.S_ISLNK(i.external_attr >> 16),
                "ARCHIVE_PATH",
            )
            name = PurePosixPath(*path.parts[1:]).as_posix()
            require(
                name not in files and (name == ".gitignore" or path.suffix in (".md", ".py", ".json")),
                "ARCHIVE_ENTRY",
            )
            files[name] = z.read(i)
    require(
        {
            "SKILL.md",
            "scripts/validate.py",
            "references/INDEX.md",
            "references/63ga/tools.json",
            "references/7ga/tools.json",
        }
        <= files.keys(),
        "INCOMPLETE_TAG",
    )
    return files


def hashes(files):
    return {key: digest(data) for key, data in files.items()}


def exchange(home, installed, source, old, new):
    backups = home / "backups" / NAME
    backups.mkdir(mode=0o700, parents=True, exist_ok=True)
    require(not backups.is_symlink() and not backups.parent.is_symlink(), "CHECK_BACKUPS")
    with (backups / ".lock").open("a") as lock:
        fcntl.flock(lock, fcntl.LOCK_EX)
        require(snapshot(installed) == old, "LOCAL_CHANGES")
        require(snapshot(source) == new, "SOURCE_CHANGED")
        backup = Path(tempfile.mkdtemp(prefix="skill-", dir=backups))
        record = dict(before=old, after=new, previous=version(installed), target=version(source))
        (backup / "record.json").write_text(json.dumps(record), encoding="utf8")
        saved = backup / "previous"
        installed.rename(saved)
        try:
            require(snapshot(saved) == old, "LOCAL_CHANGES")
            source.rename(installed)
            require(snapshot(installed) == new, "VERIFY_FAILED")
        except BaseException:
            if not source.exists() and installed.exists():
                installed.rename(source)
            if not installed.exists():
                saved.rename(installed)
            raise
        return dict(
            status="FILES_VERIFIED",
            installed=version(installed),
            previous=record["previous"],
            backup=backup.name,
            host="unverified",
        )


def run(home, apply=None, rollback=None):
    installed = home / "skills" / NAME
    require(not installed.parent.is_symlink(), "CHECK_INSTALL")
    current = version(installed)
    if rollback:
        require(re.fullmatch("skill-[a-z0-9_]+", rollback), "CHECK_BACKUP")
        folder = home / "backups" / NAME / rollback
        require(folder.is_dir() and not folder.is_symlink(), "CHECK_BACKUP")
        rec = json.loads((folder / "record.json").read_text(encoding="utf8"))
        return exchange(home, installed, folder / "previous", rec["after"], rec["before"])
    latest = gh("release", "view", "-R", REPO, "--json", "tagName", "--jq", ".tagName").decode().strip()
    require(re.fullmatch(TAG, latest), "CHECK_RELEASE")
    require(not apply or apply == latest, "RELEASE_CHANGED")
    actual = snapshot(installed)
    old = hashes(fetch(current))
    info = dict(installed=current, latest=latest, host="unverified")
    if old != actual:
        return dict(
            info,
            status="LOCAL_CHANGES",
            changed=sum(actual.get(k) != old.get(k) for k in old.keys() | actual.keys()),
        )
    if latest == current:
        return dict(info, status="CURRENT")
    if tuple(map(int, current[1:].split("."))) >= tuple(map(int, latest[1:].split("."))):
        return dict(info, status="NEWER_LOCAL")
    if not apply:
        return dict(info, status="UPDATE_AVAILABLE")
    files = fetch(latest)
    with tempfile.TemporaryDirectory(dir=home) as tmp:
        stage = Path(tmp) / NAME
        for name, data in files.items():
            file = stage / name
            file.parent.mkdir(parents=True, exist_ok=True)
            with file.open("xb") as out:
                out.write(data)
        require(version(stage) == latest, "TAG_MISMATCH")
        return exchange(home, installed, stage, old, hashes(files))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--home", type=Path, default=Path(os.getenv("CODEX_HOME") or Path.home() / ".codex")
    )
    actions = parser.add_mutually_exclusive_group()
    actions.add_argument("--apply", metavar="VERSION")
    actions.add_argument("--rollback", metavar="BACKUP_ID")
    args = parser.parse_args()
    try:
        result = run(args.home.resolve(), args.apply, args.rollback)
    except (OSError, ValueError, KeyError, TypeError, BadZipFile) as exc:
        error = str(exc)
        result = dict(status=error if re.fullmatch("[A-Z_]+", error) else "UPDATE_FAILED")
    print(json.dumps(result))
    return 0 if result["status"] in ("UPDATE_AVAILABLE", "CURRENT", "FILES_VERIFIED") else 2


if __name__ == "__main__":
    sys.exit(main())
