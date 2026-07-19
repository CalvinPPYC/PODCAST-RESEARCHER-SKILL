#!/usr/bin/env python3
"""Acquire metadata, subtitles, audio/ASR, and optional low-res video."""

from __future__ import annotations

import argparse
import importlib.util
import json
import platform
import shutil
import subprocess
import sys
from datetime import datetime, timezone
from pathlib import Path


def downloader() -> list[str] | None:
    binary = shutil.which("yt-dlp")
    if binary:
        return [binary]
    if importlib.util.find_spec("yt_dlp"):
        return [sys.executable, "-m", "yt_dlp"]
    return None


def tool_status() -> dict[str, object]:
    python_ok = sys.version_info >= (3, 10)
    return {
        "yt_dlp": downloader() or False,
        "ffmpeg": shutil.which("ffmpeg") or False,
        "whisper": shutil.which("whisper") or False,
        "python": sys.executable,
        "python_version": platform.python_version(),
        "python_ok": python_ok,
    }


def run(cmd: list[str], dry_run: bool = False, capture: bool = False) -> subprocess.CompletedProcess[str] | None:
    print("+ " + " ".join(json.dumps(part) for part in cmd))
    if dry_run:
        return None
    return subprocess.run(cmd, check=True, text=True, capture_output=capture)


def auth_args(browser: str | None) -> list[str]:
    return ["--cookies-from-browser", browser] if browser else []


def newest_files(root: Path, patterns: tuple[str, ...]) -> list[str]:
    found: set[Path] = set()
    for pattern in patterns:
        found.update(root.glob(pattern))
    return [str(p.resolve()) for p in sorted(found, key=lambda p: p.stat().st_mtime)]


def write_manifest(path: Path, payload: dict[str, object]) -> None:
    path.write_text(json.dumps(payload, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")


def ingest(args: argparse.Namespace) -> int:
    dl = downloader()
    if not dl:
        print("ERROR: yt-dlp is unavailable. Install yt-dlp or its Python module.", file=sys.stderr)
        return 2

    out = Path(args.output).expanduser().resolve()
    if not args.dry_run:
        out.mkdir(parents=True, exist_ok=True)
    overwrite = ["--force-overwrites"] if args.force else ["--no-overwrites"]
    common = dl + ["--no-warnings", *overwrite, *auth_args(args.cookies_from_browser)]
    manifest: dict[str, object] = {
        "source_url": args.url,
        "created_at": datetime.now(timezone.utc).isoformat(),
        "language": args.language,
        "asr_model": args.model,
        "commands_only": bool(args.dry_run),
        "metadata": {},
        "subtitle_files": [],
        "audio_files": [],
        "asr_files": [],
        "video_files": [],
        "notes": [],
    }

    try:
        result = run(common + ["--dump-single-json", args.url], args.dry_run, capture=True)
        if result:
            metadata = json.loads(result.stdout)
            manifest["metadata"] = {
                key: metadata.get(key)
                for key in ("id", "title", "description", "uploader", "channel", "duration", "timestamp", "webpage_url")
            }
            write_manifest(out / "metadata.json", metadata)
    except (subprocess.CalledProcessError, json.JSONDecodeError) as exc:
        manifest["notes"].append(f"metadata failed: {exc}")

    subtitle_pattern = str(out / "source.%(ext)s")
    try:
        run(
            common
            + [
                "--skip-download",
                "--write-subs",
                "--write-auto-subs",
                "--sub-langs",
                args.subtitle_languages,
                "--sub-format",
                "vtt/srt/best",
                "-o",
                subtitle_pattern,
                args.url,
            ],
            args.dry_run,
        )
    except subprocess.CalledProcessError as exc:
        manifest["notes"].append(f"subtitle acquisition failed: {exc}")

    if not args.dry_run:
        manifest["subtitle_files"] = newest_files(out, ("source*.vtt", "source*.srt", "source*.json3"))

    need_asr = not args.skip_asr and (args.force_asr or not manifest["subtitle_files"])
    if need_asr:
        if not shutil.which("ffmpeg"):
            manifest["notes"].append("audio extraction skipped: ffmpeg unavailable")
        else:
            try:
                run(
                    common
                    + [
                        "-f",
                        "bestaudio/best",
                        "-x",
                        "--audio-format",
                        "wav",
                        "-o",
                        str(out / "source-audio.%(ext)s"),
                        args.url,
                    ],
                    args.dry_run,
                )
            except subprocess.CalledProcessError as exc:
                manifest["notes"].append(f"audio acquisition failed: {exc}")

            if args.dry_run:
                # Preview the ASR command that would run on the extracted audio.
                preview = ["whisper", str(out / "source-audio.wav"), "--model", args.model,
                           "--output_dir", str(out / "asr"), "--output_format", "all",
                           "--device", args.device]
                if args.language != "auto":
                    preview += ["--language", args.language]
                run(preview, dry_run=True)
            else:
                audio = newest_files(out, ("source-audio.*",))
                manifest["audio_files"] = audio
                whisper = shutil.which("whisper")
                if audio and whisper:
                    asr_dir = out / "asr"
                    asr_dir.mkdir(exist_ok=True)
                    cmd = [
                        whisper,
                        audio[-1],
                        "--model",
                        args.model,
                        "--output_dir",
                        str(asr_dir),
                        "--output_format",
                        "all",
                        "--device",
                        args.device,
                    ]
                    if args.language != "auto":
                        cmd += ["--language", args.language]
                    if args.initial_prompt:
                        cmd += ["--initial_prompt", args.initial_prompt]
                    if args.device == "cpu":
                        cmd += ["--fp16", "False"]
                    try:
                        run(cmd)
                    except subprocess.CalledProcessError as exc:
                        manifest["notes"].append(f"ASR failed: {exc}")
                    manifest["asr_files"] = newest_files(asr_dir, ("*",))
                elif not whisper:
                    manifest["notes"].append("ASR skipped: whisper CLI unavailable")

    if args.download_video:
        try:
            run(
                common
                + [
                    "-f",
                    "bv*[height<=480]+ba/b[height<=480]/best[height<=480]",
                    "--merge-output-format",
                    "mp4",
                    "-o",
                    str(out / "source-video.%(ext)s"),
                    args.url,
                ],
                args.dry_run,
            )
        except subprocess.CalledProcessError as exc:
            manifest["notes"].append(f"video acquisition failed: {exc}")
        if not args.dry_run:
            manifest["video_files"] = newest_files(out, ("source-video.*",))

    if args.dry_run:
        print(json.dumps(manifest, ensure_ascii=False, indent=2))
    else:
        acquired = any(
            manifest[key]
            for key in ("subtitle_files", "audio_files", "asr_files", "video_files")
        )
        if not acquired:
            manifest["notes"].append(
                "no usable media or transcript was acquired; provide a local file, "
                "platform subtitle, or rerun with user-authorized --cookies-from-browser"
            )
        write_manifest(out / "ingest-manifest.json", manifest)
        print(f"Manifest: {out / 'ingest-manifest.json'}")
        if not acquired:
            return 3
    return 0


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(description=__doc__)
    sub = parser.add_subparsers(dest="command", required=True)
    sub.add_parser("doctor", help="Report required and optional dependencies")
    p = sub.add_parser("ingest", help="Acquire metadata, transcript inputs, and optional video")
    p.add_argument("url")
    p.add_argument("--output", required=True)
    p.add_argument("--language", default="auto")
    p.add_argument("--subtitle-languages", default="zh-Hans,zh-CN,zh.*,en.*")
    p.add_argument("--model", default="small")
    p.add_argument("--device", default="cpu")
    p.add_argument("--initial-prompt", default="")
    p.add_argument("--cookies-from-browser")
    p.add_argument("--skip-asr", action="store_true")
    p.add_argument("--force-asr", action="store_true")
    p.add_argument("--download-video", action="store_true")
    p.add_argument("--force", action="store_true")
    p.add_argument("--dry-run", action="store_true")
    return parser


def main() -> int:
    args = build_parser().parse_args()
    if args.command == "doctor":
        status = tool_status()
        print(json.dumps(status, ensure_ascii=False, indent=2))
        return 0 if status["python_ok"] and status["yt_dlp"] and status["ffmpeg"] else 1
    return ingest(args)


if __name__ == "__main__":
    raise SystemExit(main())
