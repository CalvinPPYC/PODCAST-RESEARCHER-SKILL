#!/usr/bin/env python3
"""Extract video frames at explicit timestamps with ffmpeg."""

from __future__ import annotations

import argparse
import json
import re
import shutil
import subprocess
from pathlib import Path


def parse_timestamp(value: str) -> float:
    parts = value.strip().split(":")
    if len(parts) == 2:
        parts.insert(0, "0")
    if len(parts) != 3:
        raise ValueError(f"Invalid timestamp: {value}")
    return int(parts[0]) * 3600 + int(parts[1]) * 60 + float(parts[2])


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("video")
    parser.add_argument("--timestamps", required=True, help="Comma-separated HH:MM:SS timestamps")
    parser.add_argument("--output", required=True)
    parser.add_argument("--dry-run", action="store_true")
    args = parser.parse_args()

    ffmpeg = shutil.which("ffmpeg")
    if not ffmpeg:
        print("ERROR: ffmpeg is unavailable")
        return 2
    video = Path(args.video).expanduser().resolve()
    if not video.exists() and not args.dry_run:
        print(f"ERROR: video not found: {video}")
        return 2
    out = Path(args.output).expanduser().resolve()
    if not args.dry_run:
        out.mkdir(parents=True, exist_ok=True)

    manifest = []
    for raw in [item.strip() for item in args.timestamps.split(",") if item.strip()]:
        value = parse_timestamp(raw)
        slug = re.sub(r"[^0-9]+", "-", raw).strip("-")
        target = out / f"frame-{slug}.jpg"
        cmd = [ffmpeg, "-hide_banner", "-loglevel", "error", "-ss", str(value), "-i", str(video), "-frames:v", "1", "-q:v", "2", "-y", str(target)]
        print("+ " + " ".join(json.dumps(part) for part in cmd))
        if not args.dry_run:
            subprocess.run(cmd, check=True)
        manifest.append({"timestamp": raw, "seconds": value, "file": str(target)})
    print(json.dumps(manifest, ensure_ascii=False, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
