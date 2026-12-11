"""CLI.

  python -m contract_extract prepare                 # build data/splits from CUAD
  python -m contract_extract extract contract.pdf    # fields + verified quotes as JSON
  python -m contract_extract eval --split dev        # run, score, write reports/
  python -m contract_extract eval --split dev --rescore   # re-score cached replies, no API calls
"""
from __future__ import annotations

import argparse
import json
import sys

from . import dataset, evaluate, llm, report
from .extract import extract
from .pdf_text import has_text_layer, read_pages
from .verify import check_contract


def main(argv: list[str] | None = None) -> None:
    ap = argparse.ArgumentParser(prog="contract_extract")
    sub = ap.add_subparsers(dest="cmd", required=True)
    sub.add_parser("prepare")
    ex = sub.add_parser("extract")
    ex.add_argument("pdf")
    ev = sub.add_parser("eval")
    ev.add_argument("--split", required=True, choices=["dev", "test"])
    ev.add_argument("--workers", type=int, default=4)
    ev.add_argument("--only", nargs="*", help="run only these doc ids (a partial run)")
    ev.add_argument("--force", action="store_true")
    ev.add_argument("--rescore", action="store_true")
    a = ap.parse_args(argv)

    if a.cmd == "prepare":
        print(dataset.prepare())
    elif a.cmd == "extract":
        pages = read_pages(a.pdf)
        if not has_text_layer(pages):
            sys.exit("This PDF has no text layer (a scan); OCR it first.")
        result = extract(pages, llm.Settings.from_env())
        print(json.dumps(check_contract(result["fields"], pages), indent=2, ensure_ascii=False))
    else:
        settings = llm.Settings.from_env()
        tag = evaluate._tag(a.split, settings) + ("-partial" if a.only else "")
        cache = evaluate.RUNS / f"{tag}.jsonl"
        if not a.rescore:
            cache = evaluate.run(a.split, a.workers, a.force, a.only)
        result = evaluate.score(a.split, cache)
        report.write(result, evaluate.REPORTS / f"eval-{tag}.md")
        summary = {k: v for k, v in result["summary"].items() if k != "by_field"}
        print(json.dumps(summary, indent=1))
        print(f"report: reports/eval-{tag}.md")


if __name__ == "__main__":
    main()
