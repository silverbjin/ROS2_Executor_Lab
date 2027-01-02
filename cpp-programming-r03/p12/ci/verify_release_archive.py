#!/usr/bin/env python3
"""Reassemble an ordered ZIP, verify SHA-256/CRC, extract only named root members."""
import argparse
import hashlib
import re
import shutil
import tempfile
import zipfile
from pathlib import Path


def verify(parts_dir, archive, expected_sha, count, output_dir, members):
    if not archive or Path(archive).name != archive or not archive.endswith(".zip"):
        raise ValueError("invalid archive basename")
    if not re.fullmatch(r"[0-9a-f]{64}", expected_sha) or not 1 <= count <= 1000:
        raise ValueError("invalid SHA-256 or part count")
    if len(set(members)) != len(members) or any(Path(m).name != m or m in ("", ".", "..", archive) for m in members):
        raise ValueError("invalid or duplicate root member name")
    parts_dir, output_dir = Path(parts_dir), Path(output_dir)
    expected = [parts_dir / f"{archive}.part{i:03d}" for i in range(count)]
    if set(parts_dir.glob(f"{archive}.part*")) != set(expected):
        raise ValueError("missing or unexpected archive parts")
    if output_dir.exists():
        raise ValueError("output directory already exists; refusing overwrite")
    output_dir.parent.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory(dir=output_dir.parent) as tmp:
        stage = Path(tmp) / "assets"
        stage.mkdir()
        path = stage / archive
        digest = hashlib.sha256()
        with path.open("wb") as dest:
            for part in expected:
                if not part.is_file() or part.stat().st_size == 0:
                    raise ValueError("invalid empty or missing part")
                with part.open("rb") as src:
                    for chunk in iter(lambda: src.read(1024 * 1024), b""):
                        digest.update(chunk)
                        dest.write(chunk)
        if digest.hexdigest() != expected_sha:
            raise ValueError("SHA-256 mismatch")
        with zipfile.ZipFile(path) as zf:
            if zf.testzip() is not None:
                raise ValueError("ZIP CRC check failed")
            names = zf.namelist()
            for member in members:
                if names.count(member) != 1 or zf.getinfo(member).is_dir():
                    raise ValueError(f"missing or ambiguous root member: {member}")
                with zf.open(member) as src, (stage / member).open("wb") as dst:
                    shutil.copyfileobj(src, dst)
        stage.rename(output_dir)
    print(f"PASS: {count} parts, SHA-256, ZIP CRC, {len(members)} requested members")


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--parts-dir", required=True)
    p.add_argument("--archive", required=True)
    p.add_argument("--sha256", required=True)
    p.add_argument("--part-count", required=True, type=int)
    p.add_argument("--output-dir", required=True)
    p.add_argument("--member", action="append", default=[])
    a = p.parse_args()
    verify(a.parts_dir, a.archive, a.sha256, a.part_count, a.output_dir, a.member)


if __name__ == "__main__":
    main()
