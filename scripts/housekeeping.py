"""Read-only inventory by default. Manage individual disposable scratch files."""
import argparse
import hashlib
import json
import os
from pathlib import Path
import re
import secrets
import stat


SCRATCH = ".project-brain-tmp"
IGNORE = {".git", ".ssh", ".aws", ".gnupg", ".codex", ".env", ".secrets"}


def linked(info):
    return stat.S_ISLNK(info.st_mode) or bool(getattr(info, "st_file_attributes", 0) & 1024)


def inventory(root):
    result = dict(files=0, logical_bytes=0, skipped=0)
    groups = {}
    large, review = [], []
    pending = [root]
    while pending:
        folder = pending.pop()
        try:
            if linked(folder.lstat()):
                result["skipped"] += 1
                continue
            with os.scandir(folder) as entries:
                for item in entries:
                    p = Path(item.path)
                    try:
                        st = p.lstat()
                        if linked(st) or item.name.lower() in IGNORE or item.name.lower().startswith(".env."):
                            result["skipped"] += 1
                            continue
                        if stat.S_ISDIR(st.st_mode):
                            pending.append(p)
                        elif stat.S_ISREG(st.st_mode):
                            rel = p.relative_to(root)
                            group = rel.parts[0] if len(rel.parts) > 1 else "(root)"
                            size = st.st_size
                            groups[group] = groups.get(group, 0) + size
                            result["files"] += 1
                            result["logical_bytes"] += size
                            row = (size, str(rel))
                            if len(large) < 10 or row > large[-1]:
                                large = sorted(large + [row], reverse=True)[:10]
                            if p.suffix.lower() in {".bak", ".zip", ".tmp", ".log", ".old", ".7z"}:
                                review = sorted(review + [row], reverse=True)[:10]
                    except OSError:
                        result["skipped"] += 1
        except OSError:
            result["skipped"] += 1
    result.update(top_groups=sorted(groups.items(), key=lambda i: -i[1])[:10],
                  largest=large, review_only=review, removed=0)
    return result


def safe_folder(root):
    folder = root / SCRATCH
    info = folder.lstat()
    if linked(info) or not stat.S_ISDIR(info.st_mode) or folder.resolve(strict=True) != folder:
        raise ValueError("Unsafe scratch directory")
    return folder


def fingerprint(st):
    if linked(st) or not stat.S_ISREG(st.st_mode) or st.st_nlink != 1:
        raise ValueError("Expected an unlinked regular file")
    return st.st_dev, st.st_ino, st.st_size, st.st_mtime_ns, st.st_ctime_ns


def manage(root, action, ticket):
    if action == "new":
        (root / SCRATCH).mkdir(mode=0o700, exist_ok=True)
        key = secrets.token_hex(16)
        p = safe_folder(root) / ("pb-" + key + ".tmp")
        with p.open("xb"):
            pass
        st = p.lstat()
        return dict(path=str(p), ticket=f"{key}-{st.st_dev}-{st.st_ino}")
    if not re.fullmatch(r"[a-f0-9]{32}-[0-9]+-[0-9]+", ticket):
        raise ValueError("Invalid ticket")
    key, dev, ino = ticket.split("-")
    p = safe_folder(root) / ("pb-" + key + ".tmp")
    before = fingerprint(p.lstat())
    if before[:2] != (int(dev), int(ino)) or not before[1]:
        raise ValueError("File identity changed or unavailable")
    h = hashlib.sha256(repr((str(root), ticket, before)).encode())
    with p.open("rb") as f:
        if fingerprint(os.fstat(f.fileno())) != before:
            raise ValueError("File changed")
        for chunk in iter(lambda: f.read(1048576), b""):
            h.update(chunk)
    if safe_folder(root) != p.parent or fingerprint(p.lstat()) != before:
        raise ValueError("File changed")
    return p, before, h.hexdigest()


def run(root, action="scan", ticket="", check=""):
    if not root.is_absolute() or linked(root.lstat()):
        raise ValueError("Use an absolute, non-link project directory")
    root = root.resolve(strict=True)
    if not root.is_dir() or root.parent == root or root == Path.home().resolve():
        raise ValueError("Select a single project directory")
    if action == "scan":
        return inventory(root)
    if action == "new":
        return manage(root, action, "")
    p, info, receipt = manage(root, action, ticket)
    if action == "preview":
        return dict(path=str(p), logical_bytes=info[2], check=receipt, removed=0)
    if action != "release" or not secrets.compare_digest(receipt, check):
        raise ValueError("Missing or stale preview")
    if safe_folder(root) != p.parent or fingerprint(p.lstat()) != info:
        raise ValueError("File changed")
    p.unlink()
    return dict(path=str(p), removed=1, logical_bytes=info[2])


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("root", type=Path)
    parser.add_argument("action", nargs="?", default="scan",
                        choices=["scan", "new", "preview", "release"])
    parser.add_argument("--ticket", default="")
    parser.add_argument("--check", default="")
    try:
        print(json.dumps(run(**vars(parser.parse_args())), ensure_ascii=False, indent=2))
    except (OSError, ValueError) as error:
        parser.error(str(error))
