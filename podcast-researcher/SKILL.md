---
name: podcast-researcher
description: "Research a user-provided podcast, video, interview, webinar, or earnings call end to end: acquire or generate a timestamped transcript, repair names and claims against the source, extract insight and company/entity ledgers, verify every material claim with current primary-source web research, and deliver a cited strategic report. Use for Bilibili, YouTube, podcast, or local-media research when the user asks for transcript-grounded understanding, company/product mapping, fact-checking, technical-stack analysis, competitive research, or startup insights. Do not use for a simple media summary when no transcript-grounded research is needed."
compatibility: "Requires Python 3.10+, network access, and web search. URL ingestion needs yt-dlp. ASR and frame extraction need ffmpeg; ASR also needs the openai-whisper CLI. Install with python3 -m pip install yt-dlp openai-whisper and a system-package-manager ffmpeg."
metadata:
  version: "1.2"
---

# Podcast Researcher

Turn one accessible media source into an evidence-separated research report. Treat the transcript as a map of claims, not as ground truth.

Resolve every bundled path against the skill directory supplied by the runtime; do not assume the current working directory is the skill directory. Replace `<skill-dir>` in commands below with that absolute directory.

## Inputs

Accept any combination of:

- video/podcast URL or local media path;
- research focus or questions;
- preferred language and output format/path;
- existing subtitles, transcript, show notes, or company list.

If no source is available, ask for a URL, local media file, or transcript. If focus is missing, infer likely research questions from the request and state them before research. Default the report language to the user's language.

## Workflow

### 1. Set scope and evidence rules

1. State the research questions and intended deliverable.
2. Create a plan when the task is multi-step.
3. Analyze only content the user supplied or can normally access. Do not bypass DRM, paywalls, authentication, or platform controls.
4. Keep downloaded media and raw transcripts as local working artifacts. Do not reproduce a copyrighted full transcript; use short excerpts and paraphrase.
5. Separate every material conclusion into one of:
   - **Transcript claim** — what the speaker said;
   - **Verified fact** — supported by a current primary source;
   - **Inference** — reasoned synthesis, labeled as such;
   - **Unverified** — no adequate public support found.

Read [references/research-protocol.md](references/research-protocol.md) before web verification. Read [references/transcript-quality.md](references/transcript-quality.md) when captions are absent, names are noisy, or burnt-in subtitles need inspection.

### 2. Acquire the best transcript

Prefer sources in this order:

1. user-supplied transcript;
2. creator/platform subtitles or show notes;
3. audio ASR;
4. visual reading of burnt-in subtitles for targeted repairs.

Run the dependency check:

```bash
python3 "<skill-dir>/scripts/video_ingest.py" doctor
```

If doctor reports missing tools or an unsupported Python version, install them before ingesting: `python3 -m pip install yt-dlp openai-whisper`, and install `ffmpeg` with the system package manager (`apt-get install ffmpeg` / `brew install ffmpeg`). Subtitle-only ingestion needs only yt-dlp; ASR additionally needs ffmpeg and whisper. If installation is impossible, continue with any user-supplied transcript instead of failing the task.

For a URL, ingest into a task-specific work directory:

```bash
python3 "<skill-dir>/scripts/video_ingest.py" ingest "<URL>" \
  --output "<work-dir>" --language auto --model small
```

Use `--cookies-from-browser <browser>` only after public access fails and the user authorizes access to that browser profile. Use `--skip-asr` when reliable subtitles already exist. Add `--download-video` only when frame verification or burnt-in subtitle inspection is likely. Use `--dry-run` to inspect commands without downloading.

For a local media file without a transcript, run Whisper directly:

```bash
mkdir -p "<work-dir>/asr"
whisper "<local-media>" --model small --output_dir "<work-dir>/asr" \
  --output_format all --device cpu --fp16 False
```

Add `--language <code>` when the spoken language is known. On a supported GPU, select the appropriate device and omit `--fp16 False` when half precision is available.

For an existing local transcript, skip ingestion. Never rerun expensive ASR when a usable timestamped transcript already exists.

### 3. Normalize and audit the transcript

Normalize JSON, YouTube JSON3, JSONL, VTT, SRT, TSV, or TXT:

```bash
python3 "<skill-dir>/scripts/transcript_tool.py" normalize "<input>" --output "<transcript-dir>"
```

Audit before analysis:

- inspect the beginning, end, and several evenly spaced sections;
- flag repetition loops, impossible language, missing spans, and low-confidence names;
- search every material company, person, product, model, acronym, and number, using the bundled search command to pull each mention with surrounding context:

```bash
python3 "<skill-dir>/scripts/transcript_tool.py" search "<transcript>" --terms "name1,name2" --context 2
```

- compare uncertain entities with video frames or official context;
- rerun ASR only for short suspect windows when needed.

Extract frames at disputed timestamps:

```bash
python3 "<skill-dir>/scripts/extract_frames.py" "<video>" \
  --timestamps "00:07:16,00:09:04,00:10:51" --output "<frames-dir>"
```

Do not silently correct the speaker. Record both the heard/visible wording and the normalized entity when they differ.

### 4. Build two ledgers before searching

Create an **insight ledger** with:

- timestamp;
- short excerpt or faithful paraphrase;
- claim;
- why it matters to the user's focus;
- verification needed;
- provisional product/strategy implication.

Create an **entity ledger** with:

- timestamp and transcript spelling;
- normalized company/person/product;
- role in the discussion;
- verification query;
- official URL;
- current product/status;
- evidence grade;
- insight for the user.

Include passing references, but distinguish them from true comparables.

### 5. Search and verify entity by entity

For every material entity:

1. identify the exact entity;
2. find the official homepage, product page, documentation, paper, repository, filing, or announcement;
3. verify what it currently does and what it did at the podcast date if the distinction matters;
4. test the podcast's specific claim;
5. use reputable reporting only when primary sources are unavailable or the fact concerns a shutdown, controversy, or acquisition;
6. record sources and rejected/uncertain results in a search ledger.

For technical claims, use official documentation or original papers. For current product, corporate, legal, price, funding, leadership, or acquisition facts, browse even if the answer seems familiar.

Search narrowly. Prefer several precise queries over one broad landscape prompt. Do not cite search-result pages.

### 6. Synthesize around the user's decision

Do more than summarize. Derive:

- product/category taxonomy;
- company and competitor map;
- workflow and value-chain position;
- technical architecture and data loop;
- business model, pricing unit, distribution, moat, and services burden;
- contradictions, exaggerations, and missing evidence;
- startup wedges, white spaces, and falsifiable next research steps.

When comparing a named product, define the comparison dimensions first. Avoid treating interface similarity as product equivalence.

### 7. Write the report

Use [assets/report-template.md](assets/report-template.md) as the default structure and adapt it to the user's focus. Read [references/report-schema.md](references/report-schema.md) for table fields and quality gates.

The report must include:

- executive answer;
- methodology and limitations;
- timestamped transcript insights;
- exhaustive material-entity/company map with official links;
- claim corrections and confidence labels;
- current product paradigms or category map;
- requested technical/business analysis;
- concrete next-step research or experiments;
- source-linked claims near the supported text;
- search summary listing sites, queries, useful-result counts, and skipped/failed sources.

Save a user-facing report when local outputs are useful. Keep raw media, intermediate transcripts, frames, and scratch ledgers outside the deliverables directory.

### 8. Run completion audit

Before delivering, verify:

- every user question has a visible answer;
- every material named entity is normalized or explicitly unresolved;
- current facts have primary-source links;
- transcript claims are not presented as verified facts;
- timestamps trace major insights back to the source;
- short quotes stay short and the report is mostly original synthesis;
- sources actually support adjacent claims;
- the search summary is complete;
- working files and final deliverables are clearly separated.

If acquisition, transcription, or browsing fails, deliver the strongest partial result only when it is still useful, and state exactly which layer failed and what input would unblock it.
