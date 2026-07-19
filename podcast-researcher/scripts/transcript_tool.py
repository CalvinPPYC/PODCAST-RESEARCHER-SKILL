#!/usr/bin/env python3
"""Normalize and search timestamped transcripts using only the standard library."""

from __future__ import annotations

import argparse
import json
import re
from html import unescape
from pathlib import Path
from typing import Any


TIMING = re.compile(r"(?P<start>\d{1,2}:\d{2}(?::\d{2})?[,.]\d{3})\s*-->\s*(?P<end>\d{1,2}:\d{2}(?::\d{2})?[,.]\d{3})")
TAG = re.compile(r"<[^>]+>")


def seconds(value: str) -> float:
    parts = value.replace(",", ".").split(":")
    if len(parts) == 2:
        parts.insert(0, "0")
    hours, minutes, secs = parts
    return int(hours) * 3600 + int(minutes) * 60 + float(secs)


def stamp(value: float | None) -> str:
    if value is None:
        return "--:--"
    total = max(0, int(value))
    hours, rem = divmod(total, 3600)
    minutes, secs = divmod(rem, 60)
    return f"{hours:02d}:{minutes:02d}:{secs:02d}" if hours else f"{minutes:02d}:{secs:02d}"


def clean_text(value: str) -> str:
    value = TAG.sub("", value)
    value = unescape(value).replace("\u00a0", " ")
    return " ".join(value.split()).strip()


def from_json(path: Path) -> list[dict[str, Any]]:
    raw = json.loads(path.read_text(encoding="utf-8-sig"))
    if isinstance(raw, dict) and isinstance(raw.get("events"), list):
        out = []
        for item in raw["events"]:
            if not isinstance(item, dict):
                continue
            text = clean_text("".join(
                str(segment.get("utf8") or "")
                for segment in item.get("segs", [])
                if isinstance(segment, dict)
            ))
            if not text:
                continue
            start_ms = item.get("tStartMs")
            duration_ms = item.get("dDurationMs")
            start = float(start_ms) / 1000 if start_ms is not None else None
            end = start + float(duration_ms) / 1000 if start is not None and duration_ms is not None else None
            out.append({"start": start, "end": end, "text": text})
        return out
    if isinstance(raw, dict):
        raw = raw.get("segments") or raw.get("items") or []
    if not isinstance(raw, list):
        raise ValueError("JSON transcript must be a list or contain a segments/items list")
    out = []
    for item in raw:
        if not isinstance(item, dict):
            continue
        text = clean_text(str(item.get("text") or item.get("content") or ""))
        if not text:
            continue
        start = item.get("start")
        end = item.get("end")
        out.append({"start": float(start) if start is not None else None, "end": float(end) if end is not None else None, "text": text})
    return out


def from_jsonl(path: Path) -> list[dict[str, Any]]:
    out = []
    for line in path.read_text(encoding="utf-8-sig").splitlines():
        if not line.strip():
            continue
        item = json.loads(line)
        text = clean_text(str(item.get("text") or ""))
        if text:
            start = item.get("start")
            end = item.get("end")
            out.append({
                "start": float(start) if start is not None else None,
                "end": float(end) if end is not None else None,
                "text": text,
            })
    return out


def from_subtitles(path: Path) -> list[dict[str, Any]]:
    lines = path.read_text(encoding="utf-8-sig", errors="replace").splitlines()
    out: list[dict[str, Any]] = []
    i = 0
    while i < len(lines):
        match = TIMING.search(lines[i])
        if not match:
            i += 1
            continue
        start, end = seconds(match.group("start")), seconds(match.group("end"))
        i += 1
        text_lines = []
        while i < len(lines) and lines[i].strip():
            if not TIMING.search(lines[i]):
                text_lines.append(lines[i])
            i += 1
        text = clean_text(" ".join(text_lines))
        if text:
            out.append({"start": start, "end": end, "text": text})
    return out


def from_tsv(path: Path) -> list[dict[str, Any]]:
    out = []
    for line in path.read_text(encoding="utf-8-sig", errors="replace").splitlines():
        cols = line.split("\t", 2)
        if len(cols) != 3 or not cols[0].strip().isdigit() or not cols[1].strip().isdigit():
            continue
        text = clean_text(cols[2])
        if text:
            out.append({"start": int(cols[0]) / 1000, "end": int(cols[1]) / 1000, "text": text})
    return out


def load(path: Path) -> list[dict[str, Any]]:
    suffix = path.suffix.lower()
    if suffix in {".json", ".json3"}:
        return from_json(path)
    if suffix == ".jsonl":
        return from_jsonl(path)
    if suffix in {".vtt", ".srt"}:
        return from_subtitles(path)
    if suffix == ".tsv":
        return from_tsv(path)
    if suffix == ".txt":
        return [{"start": None, "end": None, "text": clean_text(line)} for line in path.read_text(encoding="utf-8-sig").splitlines() if clean_text(line)]
    raise ValueError(f"Unsupported transcript format: {suffix}")


def dedupe(items: list[dict[str, Any]]) -> list[dict[str, Any]]:
    out = []
    previous = None
    for item in items:
        if item["text"] == previous:
            continue
        out.append(item)
        previous = item["text"]
    return out


def normalize(args: argparse.Namespace) -> int:
    src = Path(args.input).expanduser().resolve()
    out_dir = Path(args.output).expanduser().resolve()
    out_dir.mkdir(parents=True, exist_ok=True)
    items = dedupe(load(src))
    jsonl = out_dir / "transcript.normalized.jsonl"
    markdown = out_dir / "transcript.normalized.md"
    jsonl.write_text("".join(json.dumps(item, ensure_ascii=False) + "\n" for item in items), encoding="utf-8")
    markdown.write_text("\n".join(f"- [{stamp(item['start'])}] {item['text']}" for item in items) + "\n", encoding="utf-8")
    duration = max((item["end"] or 0 for item in items), default=0)
    print(json.dumps({"segments": len(items), "duration_seconds": duration, "jsonl": str(jsonl), "markdown": str(markdown)}, ensure_ascii=False, indent=2))
    return 0


def search(args: argparse.Namespace) -> int:
    items = load(Path(args.input).expanduser().resolve())
    terms = [term.casefold() for term in args.terms.split(",") if term.strip()]
    matches = []
    for index, item in enumerate(items):
        if any(term in item["text"].casefold() for term in terms):
            start = max(0, index - args.context)
            end = min(len(items), index + args.context + 1)
            matches.append({"match_index": index, "segments": items[start:end]})
    print(json.dumps(matches, ensure_ascii=False, indent=2))
    return 0


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    sub = parser.add_subparsers(dest="command", required=True)
    p = sub.add_parser("normalize")
    p.add_argument("input")
    p.add_argument("--output", required=True)
    p = sub.add_parser("search")
    p.add_argument("input")
    p.add_argument("--terms", required=True, help="Comma-separated case-insensitive terms")
    p.add_argument("--context", type=int, default=1)
    args = parser.parse_args()
    return normalize(args) if args.command == "normalize" else search(args)


if __name__ == "__main__":
    raise SystemExit(main())
