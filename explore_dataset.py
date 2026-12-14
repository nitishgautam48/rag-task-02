"""Task 02 - Explore the NCERT Biology dataset (RAG Under Pressure).

Checks that:
  1. every chapter PDF listed in data/manifest.json exists and opens,
  2. each PDF's real page count matches `physical_page_count` in the manifest,
  3. data/pages.jsonl has exactly one Page ID per physical page (no missing or duplicate entries),
  4. no two pages share a Page ID.

Prints totals per class and overall. Expected with the original files:
32 PDFs, 480 pages, 480 unique Page IDs, no problems.

Usage:
    python explore_dataset.py --repo <path to RAGUnderPressure clone> [--data <path to NCERT_RAG_DATA>]
    python explore_dataset.py --repo ../RAGUnderPressure --lookup ncert-bio-v1-C11-BIO-CH01-kebo101-P0002
"""

import argparse
import json
from collections import Counter, defaultdict
from pathlib import Path

import pymupdf  # PyMuPDF


def load_manifest(repo: Path) -> list[dict]:
    """One entry per chapter: document_id, class, relative_path, physical_page_count, ..."""
    with open(repo / "data" / "manifest.json", encoding="utf-8") as f:
        return json.load(f)["documents"]


def load_pages(repo: Path) -> list[dict]:
    """One line per physical page: page_id, document_id, physical_page_number."""
    with open(repo / "data" / "pages.jsonl", encoding="utf-8") as f:
        return [json.loads(line) for line in f if line.strip()]


def count_pdf_pages(pdf_path: Path) -> int | None:
    """Real page count from the PDF itself, or None if the file is missing or unreadable."""
    if not pdf_path.is_file():
        return None
    try:
        with pymupdf.open(pdf_path) as doc:
            return doc.page_count
    except Exception:
        return None


def main() -> None:
    parser = argparse.ArgumentParser(description="Verify the NCERT Biology dataset.")
    parser.add_argument("--repo", type=Path, required=True, help="Path to your RAGUnderPressure clone")
    parser.add_argument("--data", type=Path, help="Path to NCERT_RAG_DATA (default: <repo>/NCERT_RAG_DATA)")
    parser.add_argument("--lookup", nargs="*", default=[], help="Page IDs to trace back to a PDF and page")
    args = parser.parse_args()

    repo = args.repo.resolve()
    data_dir = (args.data or repo / "NCERT_RAG_DATA").resolve()
    documents = load_manifest(repo)
    pages = load_pages(repo)
    problems: list[str] = []

    # ---- 1 + 2: open every PDF and compare page counts ----
    totals = defaultdict(lambda: {"pdfs_listed": 0, "pdfs_opened": 0, "pages_counted": 0})
    for doc in documents:
        cls = f"Class {doc['class']}"
        totals[cls]["pdfs_listed"] += 1
        # relative_path starts with "NCERT_RAG_DATA/", so resolve it against --data
        pdf_path = data_dir / Path(doc["relative_path"]).relative_to("NCERT_RAG_DATA")
        actual = count_pdf_pages(pdf_path)
        if actual is None:
            problems.append(f"MISSING PDF: {doc['document_id']} ({doc['chapter_title']}) -> {pdf_path}")
            continue
        totals[cls]["pdfs_opened"] += 1
        totals[cls]["pages_counted"] += actual
        if actual != doc["physical_page_count"]:
            problems.append(
                f"PAGE COUNT MISMATCH: {doc['document_id']} has {actual} pages, "
                f"manifest says {doc['physical_page_count']}"
            )

    # ---- 3: every physical page 1..N appears exactly once in pages.jsonl ----
    seen = Counter((p["document_id"], p["physical_page_number"]) for p in pages)
    for doc in documents:
        for n in range(1, doc["physical_page_count"] + 1):
            count = seen.get((doc["document_id"], n), 0)
            if count == 0:
                problems.append(f"MISSING PAGE ENTRY: {doc['document_id']} page {n}")
            elif count > 1:
                problems.append(f"DUPLICATE PAGE ENTRY: {doc['document_id']} page {n} appears {count} times")
    known_ids = {d["document_id"] for d in documents}
    for p in pages:
        if p["document_id"] not in known_ids:
            problems.append(f"UNKNOWN DOCUMENT in pages.jsonl: {p['page_id']}")

    # ---- 4: no two pages share a Page ID ----
    id_counts = Counter(p["page_id"] for p in pages)
    for page_id, count in id_counts.items():
        if count > 1:
            problems.append(f"DUPLICATE PAGE ID: {page_id} appears {count} times")

    # ---- summary ----
    print(f"Dataset folder: {data_dir}\n")
    print(f"{'Collection':<10} {'PDFs listed':>11} {'PDFs opened':>11} {'Pages counted':>13}")
    grand = {"pdfs_listed": 0, "pdfs_opened": 0, "pages_counted": 0}
    for cls in sorted(totals):
        t = totals[cls]
        print(f"{cls:<10} {t['pdfs_listed']:>11} {t['pdfs_opened']:>11} {t['pages_counted']:>13}")
        for key in grand:
            grand[key] += t[key]
    print(f"{'Total':<10} {grand['pdfs_listed']:>11} {grand['pdfs_opened']:>11} {grand['pages_counted']:>13}")
    print(f"\nPage entries in pages.jsonl: {len(pages)}")
    print(f"Unique Page IDs:             {len(id_counts)}")

    if problems:
        print(f"\nProblems found ({len(problems)}):")
        for p in problems:
            print("  -", p)
    else:
        print("\nNo problems found: all PDFs present, page counts match, no missing or duplicate Page IDs.")

    # ---- optional: trace Page IDs back to the exact PDF and page ----
    by_id = {p["page_id"]: p for p in pages}
    by_doc = {d["document_id"]: d for d in documents}
    for page_id in args.lookup:
        p = by_id.get(page_id)
        if p is None:
            print(f"\nLookup {page_id}: not found in pages.jsonl")
            continue
        d = by_doc[p["document_id"]]
        print(
            f"\nLookup {page_id}:\n"
            f"  Class {d['class']}, Chapter {d['chapter_number']}: {d['chapter_title']}\n"
            f"  File: {d['relative_path']}\n"
            f"  Open physical page {p['physical_page_number']} of that PDF"
        )


if __name__ == "__main__":
    main()
