# Contract clause extraction with checked citations

Read a commercial contract PDF and answer 12 review questions (parties, dates, renewal, governing law, and six
yes/no clauses such as change of control or non-compete). Every answer comes with quotes and page numbers. The
code then checks each quote against the PDF text, so a reviewer can trust a citation without opening the
document, and flags the fields a person should look at.

Measured on 60 held-out contracts from CUAD, run once:

| | value |
|---|---|
| field accuracy against CUAD labels as given | **89.6%** (713 fields) |
| ... after checking all 74 disagreements by hand, ambiguous cases counted as errors | **94.1%** |
| clear model errors found by that check | 15 of 713 fields |
| quotes not found in the PDF | 3 of 456 |
| quotes on a different page than the model cited (page corrected automatically) | 27 of 456 |
| tokens per contract (in / out) | 24.4k / 2.4k, one call per contract |
| latency per contract (median / max) | 10.5 s / 23.6 s |

The hand check is in [reports/test-audit.md](reports/test-audit.md), one line per disagreement, so it can be
disputed row by row.

## What a result looks like

```
python -m contract_extract extract "ACCURAYINC_09_01_2010-EX-10.31-DISTRIBUTOR AGREEMENT.PDF"
```

```json
"governing_law": {
  "present": true, "answer": "Germany", "confidence": "high",
  "quotes": [{"text": "This Agreement shall be governed by, and construed in accordance with, the laws of
              the Federal Republic of Germany", "page": 19, "claimed_page": 19, "status": "ok"}],
  "flags": []
}
```

`status` is `ok` (found on the cited page), `page_corrected` (found, on another page; `page` is fixed) or
`not_found`. `flags` lists why a field needs a person: `quote_not_found`, `no_quote`, `low_confidence`,
`medium_confidence`, `unreadable_answer`, `missing_in_reply`.

## How it works

1. **Text.** pypdf reads each page. Scanned PDFs with no text layer are refused (OCR them first).
2. **One call per contract.** The whole contract goes to the model with `=== Page N ===` markers, plus the 12
   questions. It replies in JSON: present, answer, confidence, and up to two verbatim quotes with page numbers
   for each field. Test contracts average 24k tokens, so no chunking or retrieval is needed.
3. **Check every quote.** Quote and pages are reduced to lowercase letters and digits, and the quote must occur
   in the document. A quote shortened with "..." passes only if every piece is at least 12 characters and the
   pieces occur in order. Page numbers are taken from where the quote is found, not from the model.
4. **Parse answers.** Dates, durations ("thirty (30) days", "perpetual"), places and party names are
   normalised so they can be compared and used downstream. A value that cannot be parsed is flagged.
5. **Review policy.** Two are reported:
   - **strict**: flag missing or unfound quotes, unreadable answers and low confidence. Sends 2.7% of correct
     fields to a person; on test it caught 8 of the 15 clear model errors.
   - **wide**: also flag medium confidence. Caught all 15 clear model errors, at the cost of sending 28.5% of
     correct fields to a person.

## Evaluation

- **Data:** CUAD v1, 510 contracts labelled by lawyers. 19 are scans with no text layer and 2 PDFs could not be
  matched to their labels, which leaves 489. A fixed seed draws 30 for development and 60 for test
  (`data/splits/`; skipped files and the reason are listed in `skipped.json`).
- **Scoring:** yes/no fields are right when present matches the label. Value fields are compared after
  normalisation: dates exactly, durations within 5%, places by containment, parties all-found with no extras.
  Labels that cannot be read (e.g. "06/[]/2010") are excluded, 7 on test. Every disagreement is listed in the
  report.
- **Discipline:** prompt changes were made on dev only. The test split was run once, after the prompt was
  frozen; the CLI refuses a second test run without `--force`. The scorer was not changed after the test run;
  the hand check is a separate file.
- **Run-to-run noise:** two dev runs of the same prompt at temperature 0 scored the same 90.4%, but 10 field
  outcomes differed between them. Differences of about 1.5 points on 30 contracts are noise.

### Dev history

| prompt | dev field accuracy | change |
|---|---|---|
| v1 | 91.3% | baseline |
| v2 | 90.4% (two runs) | agreement date = the date in the preamble, not a separate effective date; renewals that need both parties' consent are not a renewal term |

v2 fixed the two definition errors it targeted (agreement date and renewal term both reached 100% on dev). The
net drop comes from yes/no fields whose questions did not change, which is within the noise above. On test, the
renewal rule cost one field (test-046: a renewal needing the other side's consent "not unreasonably withheld",
which CUAD counts).

### By field (test)

| field | correct |
|---|---|
| notice period to terminate renewal | 100% |
| renewal term | 97% |
| governing law | 97% |
| anti-assignment | 97% |
| agreement date | 94% |
| cap on liability | 93% |
| change of control | 92% |
| termination for convenience | 87% |
| exclusivity | 87% |
| non-compete | 85% |
| expiration date | 76% |
| parties | 72% |

Parties and the yes/no clauses are where the labels disagree with the text most often: of the 16 party
mismatches, 8 are label strings the scorer cannot parse and 5 are labels with typos or placeholders where the
model named the real party. Expiration date is the weakest field for the model itself: terms that run from an
event outside the text (a launch date, an in-service date) have no date to compute.

Full reports: [dev v1](reports/eval-dev-occ_claude-haiku-5-5-v1.md),
[dev v2](reports/eval-dev-occ_claude-haiku-5-5-v2.md), [test](reports/eval-test-occ_claude-haiku-5-5-v2.md),
[test audit](reports/test-audit.md). Raw model replies are in `runs/`, so every number can be re-scored with
no API calls.

## Limits

- Text PDFs only. Scans need OCR first, which this repo does not do.
- One reviewer, not a lawyer, did the hand check. The headline number is the one against CUAD as given.
- 60 test contracts is a small sample: a field with 60 cases moves about 1.7 points per error.
- One model (Claude Haiku 5.5 through an OpenAI-compatible endpoint). Contracts longer than the model's context
  would need chunking, which is not built.
- Twelve of CUAD's 41 categories.

## Run it

```
python -m venv .venv
.venv\Scripts\pip install -r requirements.txt      # or .venv/bin/pip on macOS/Linux
copy .env.example .env                             # then fill in endpoint, key and model
```

Any OpenAI-compatible chat endpoint works. Download CUAD v1 from
[Zenodo](https://zenodo.org/records/4595826) and unzip it to `data/raw/CUAD_v1/` (or set `CUAD_DIR`). Then:

```
python -m contract_extract prepare                       # build the dev/test splits
python -m contract_extract eval --split dev              # run, score, write reports/
python -m contract_extract eval --split test --rescore   # re-score the cached test run, no API calls
python -m pytest -q
```

Reported cost (`cost per contract` in the reports) uses the per-million-token prices set in `.env`. Token
counts are the portable number.

## Data and licence

Contracts and labels: **CUAD v1** by The Atticus Project, licensed CC BY 4.0
(Hendrycks et al., 2021, "CUAD: An Expert-Annotated NLP Dataset for Legal Contract Review"). `data/splits/`
and the quotes in `runs/` and `reports/` are derived from it. The PDFs are not in this repo.

Code: MIT.
