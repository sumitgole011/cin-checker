# CIN Checker

Validate and decode any Indian company's 21-character Corporate Identity
Number (CIN), part by part, in plain English. Built for the FileSure
AI Builder internship project.

> **Disclaimer:** This tool is not affiliated with the MCA (Ministry of
> Corporate Affairs). It only checks the format and codes inside a CIN.
> It cannot confirm that a company exists or is active, and it cannot show
> the company name, directors, address, filings or any other MCA record.

## What it does
- **Single check** — paste a CIN, get a valid/invalid verdict with a
  per-part table: listing status (L/U), industry code, state, incorporation
  year **and company age in years**, ownership type, registration number.
- **All errors at once** — every problem is listed together in plain words
  (wrong length, bad listing letter, unknown state/ownership code, future
  year, internal spaces or punctuation).
- **Input handling** — surrounding spaces are trimmed and lowercase is
  accepted; spaces or punctuation *inside* the CIN make it invalid.
- **State codes** — exactly the FileSure spec list:
  AN AP AR AS BR CH CT DN DD DL GA GJ HR HP JK JH KA KL LA LD MP MH MN ML
  MZ NL OR PY PB RJ SK TN TS TR UP UR WB (with state names).
- **Ownership codes** — PLC, PTC, OPC, NPL, ULL, ULT, GOC, SGC, FLT shown
  with meanings; FLC, FTC, GAP, GAT, GOI recognised as codes only.
- **Batch mode** — paste many CINs (one per line), get a valid/invalid
  table with reasons, and copy the results.
- Examples on the page: valid `U62013MH2023PTC411571`, listed
  `L17110MH1973PLC019786`, invalid `X12345ZZ2099ABC000000`.

## How a CIN is built
`U 62013 MH 2023 PTC 411571` = unlisted · industry 62013 · Maharashtra ·
incorporated 2023 · private limited · registration 411571.
A CIN has no checksum, so this validates format and codes only.

## Two versions, same logic
- **Static (GitHub Pages):** `index.html` at the repo root is fully
  self-contained (HTML + CSS + JS, no server). Enable GitHub Pages from
  the repo root and it just works.
- **Flask:** `app.py` + `cin.py` serve the same checker with a JSON API:
  `POST /api/check {"cin": "..."}` and `POST /api/batch {"text": "..."}`.

## Run locally
```bash
# Static: just open index.html in a browser
# Flask:
python3 -m venv .venv && .venv/bin/pip install -r requirements.txt
.venv/bin/python app.py        # http://127.0.0.1:5000
```

## Tests
```bash
.venv/bin/pip install pytest && .venv/bin/python -m pytest -q
```

## Deploy
- GitHub Pages: push this repo, Settings → Pages → deploy from branch
  (root). Live URL will be `https://<username>.github.io/<repo>/`.
- Or Render (Flask): build `pip install -r requirements.txt`,
  start `gunicorn app:app`.

## FileSure submission checklist
- [ ] Live URL working (open it in a private/incognito window to confirm)
- [ ] GitHub repo link (public, README visible)
- [ ] AI chat share links — share links for the AI conversations used to
      build this (FileSure allows AI tools; include every chat used)
- [ ] Walkthrough video — screen + face + voice, **maximum 10 minutes**:
      show a valid CIN, an invalid CIN with all errors, batch mode, and
      briefly explain how the checker works
- [ ] Submit everything on the FileSure project page before
      **Saturday 26 Dec 2026, 11:59 PM IST**
- [ ] ⚠️ Submission is **one-time** — double-check every link opens
      correctly before pressing submit; it cannot be edited afterwards

Stack: Python, Flask, vanilla JS. No database, no external API.
