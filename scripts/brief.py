"""Read a bounded excerpt of a local Markdown record without storing state."""
import argparse
import hashlib
import json
from pathlib import Path
import re
import stat


def brief(root, file, section=None, known=None, offset=0, limit=1500):
    rel = Path(file)
    if not root.is_absolute() or rel.anchor or '..' in rel.parts or ':' in file:
        raise ValueError("Use an absolute project root and relative Markdown path")
    if rel.suffix.lower() != '.md' or any(x.startswith('.') for x in rel.parts):
        raise ValueError("Select a non-hidden Markdown record")
    if offset < 0 or not 1 <= limit <= 8000:
        raise ValueError("Invalid offset or limit")
    root = root.resolve(strict=True)
    path = root
    for part in rel.parts:
        path = path / part
        info = path.lstat()
        if stat.S_ISLNK(info.st_mode) or getattr(info, 'st_file_attributes', 0) & 1024:
            raise ValueError("Linked paths are unsupported")
    if not stat.S_ISREG(info.st_mode) or not path.resolve(strict=True).is_relative_to(root):
        raise ValueError("Expected a local regular file")
    with path.open('rb') as source:
        raw = source.read(4_194_305)
    if len(raw) > 4_194_304:
        raise ValueError("Record exceeds 4 MiB; use a targeted local query")
    body = raw.decode('utf-8-sig')
    if section:
        headings = []
        fence = None
        for line in re.finditer(r'(?m)^.+$', body):
            s = line.group().rstrip()
            if fence:
                if re.fullmatch(r' {0,3}' + fence[0] + '{' + str(len(fence)) + ',}', s):
                    fence = None
                continue
            marker = re.match(r' {0,3}(`{3,}|~{3,})', s)
            if marker:
                fence = marker[1]
                continue
            h = re.match(r' {0,3}(#{1,6})[ \t]+(.+)', s)
            if h:
                headings.append((line.start(), len(h[1]), h[2].strip()))
        hits = [h for h in headings if h[2] == section]
        if len(hits) != 1:
            raise ValueError("Heading missing or ambiguous; inspect the heading index")
        start, level, _ = hits[0]
        end = next((pos for pos, depth, _ in headings if pos > start and depth <= level), len(body))
        body = body[start:end]
    if offset > len(body):
        raise ValueError("Offset beyond excerpt; restart at zero")
    digest = hashlib.sha256(json.dumps([str(path), section, body]).encode()).hexdigest()
    if known == digest and offset == 0:
        return {"unchanged": True}
    if offset and known != digest:
        raise ValueError("Missing or changed revision; restart at zero")
    stop = offset + limit
    return {"revision": digest, "text": body[offset:stop],
            "next": stop if stop < len(body) else None}


if __name__ == '__main__':
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument('root', type=Path)
    cli.add_argument('file')
    cli.add_argument('--section')
    cli.add_argument('--known')
    cli.add_argument('--offset', type=int, default=0)
    cli.add_argument('--limit', type=int, default=1500)
    try:
        print(json.dumps(brief(**vars(cli.parse_args())), ensure_ascii=False))
    except (ValueError, OSError) as error:
        cli.error(str(error))
