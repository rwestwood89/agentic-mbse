"""List a bounded data release without ever extracting a path or opening nested files."""

import hashlib
import io
import json
import stat
import zipfile
import zlib

MAX_FILES = 2048
MAX_EXPANDED = 256 * 1024**2


def inventory(raw: bytes) -> str:
    entries = []
    seen = set()
    try:
        with zipfile.ZipFile(io.BytesIO(raw)) as archive:
            members = archive.infolist()
            if len(members) > MAX_FILES or sum(m.file_size for m in members) > MAX_EXPANDED:
                raise ValueError("ZIP inventory limit exceeded")
            for member in members:
                name = member.filename
                directory = member.is_dir()
                mode = stat.S_IFMT(member.external_attr >> 16)
                identity = name.removesuffix("/").casefold()
                if (
                    name != member.orig_filename
                    or not name.isprintable()
                    or "\\" in name
                    or ":" in name
                    or identity in seen
                    or any(part in ("", ".", "..") for part in identity.split("/"))
                    or member.flag_bits & 1
                    or member.compress_type not in (zipfile.ZIP_STORED, zipfile.ZIP_DEFLATED)
                    or mode not in (0, stat.S_IFDIR if directory else stat.S_IFREG)
                ):
                    raise ValueError("ambiguous or unsupported ZIP member")
                seen.add(identity)
                if directory:
                    if member.file_size:
                        raise ValueError("nonempty directory entry")
                    continue
                digest = hashlib.sha256()
                size = 0
                with archive.open(member) as stream:
                    while chunk := stream.read(64 * 1024):
                        size += len(chunk)
                        digest.update(chunk)
                if size != member.file_size:
                    raise ValueError("incomplete ZIP member")
                entries.append(dict(name=name, bytes=size, sha256=digest.hexdigest()))
    except (zipfile.BadZipFile, OSError, RuntimeError, EOFError, zlib.error) as exc:
        raise ValueError("invalid ZIP data") from exc
    if not any(item["bytes"] for item in entries):
        raise ValueError("empty ZIP data")
    return json.dumps(entries, indent=2, sort_keys=True)


def json_fence(text: str) -> str:
    import re

    fence = "`" * max(3, 1 + max((len(m) for m in re.findall(r"`+", text)), default=0))
    return f"{fence}json\n{text}\n{fence}\n"


def document(raw: bytes) -> str:
    return (
        "ZIP inventory with uncompressed sizes and SHA-256 hashes. Member contents are unparsed.\n\n"
        + json_fence(inventory(raw))
    )


if __name__ == "__main__":
    import sys
    from pathlib import Path

    from agentic_mbse.extraction.frontmatter import build_frontmatter

    path, dest = map(Path, sys.argv[1:])
    try:
        raw = path.read_bytes()
        suffix = path.suffix.lower()
        if suffix in (".xlsx", ".xlsm"):
            from agentic_mbse.extraction.workbook import document as workbook

            _, body = workbook(raw, suffix[1:])
            backend = "workbook-inventory"
        else:
            body = document(raw)
            backend = "zip-inventory"
        header = build_frontmatter(
            source=path.name,
            source_type="local_file",
            backend=backend,
            content_hash=hashlib.sha256(raw).hexdigest(),
        )
        (dest / "output.md").write_text(header + "\n\n" + body, encoding="utf-8")
    except (ValueError, OSError) as exc:
        sys.exit(str(exc))
