# Transcript quality and entity repair

## Transcript hierarchy

1. user/creator transcript with timestamps;
2. platform subtitles;
3. ASR from clean audio;
4. OCR or visual inspection of burnt-in captions;
5. context-based inference, always marked uncertain until verified.

## Fast audit

Inspect:

- first 2–5 minutes for title, speaker names, accents, and ASR loops;
- last 2 minutes for truncation;
- one section every 10–15 minutes;
- every segment containing a material company, number, benchmark, acquisition, or product name.

Warning signs:

- repeated word loops over long spans;
- impossible or phonetic English names;
- sudden script/language switches;
- long zero-text gaps despite audible speech;
- timestamps that overlap or go backwards;
- numbers that conflict with nearby context;
- a company name that does not exist but resembles a known product.

## Repair procedure

1. Note timestamp and raw ASR text.
2. Listen to a short audio window or inspect one to three nearby frames.
3. Search plausible spellings with the surrounding category.
4. Confirm using official sources.
5. Store `raw -> normalized -> evidence -> confidence` in the entity ledger.
6. If unresolved, keep the raw form and mark it unresolved; never invent certainty.

## Burnt-in subtitle workflow

Use targeted frames rather than extracting the entire video. Select the moment when the name is first introduced, plus frames one or two seconds before/after. If subtitles are animated or covered, extract a short frame sequence.

## ASR strategy

- Prefer a small/medium model for first pass; use a stronger model only for low-quality audio or suspect windows.
- Pass the spoken language when known.
- Supply an initial prompt containing confirmed speaker and company names when rerunning a window.
- Do not condition indefinitely through a repetition loop; restart around the bad span.
- Preserve timestamps and model/settings in the manifest.

## Numbers and benchmarks

For every material number, capture:

- exact timestamp;
- unit and time period;
- whether it is speaker claim, company self-report, audited result, or benchmark;
- denominator and baseline;
- current source that confirms or contradicts it.
