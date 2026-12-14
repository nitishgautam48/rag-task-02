# RAG Under Pressure - Task 02: Explore the NCERT Biology Dataset

A small Python script that checks the NCERT Biology dataset is complete and that every page can be traced back to its source PDF.

## Setup

Requires Python 3.12.10.

```sh
pip install PyMuPDF==1.28.2
git clone https://github.com/opencodeiiita/RAGUnderPressure.git
```

Download the `NCERT_RAG_DATA` folder from the project's Google Drive link and place it inside the `RAGUnderPressure` folder (next to `scripts/` and `data/`). The PDFs are not included in this repository.

## Run

```sh
python explore_dataset.py --repo ../RAGUnderPressure
```

Trace Page IDs back to a PDF and page:

```sh
python explore_dataset.py --repo ../RAGUnderPressure --lookup ncert-bio-v1-C11-BIO-CH01-kebo101-P0002
```

Empty-folder test (points the script at an empty folder instead of the PDFs):

```sh
mkdir empty_test
python explore_dataset.py --repo ../RAGUnderPressure --data empty_test
```

## What it checks

1. Every chapter PDF in `data/manifest.json` exists and opens.
2. Each PDF's real page count matches `physical_page_count`.
3. Every physical page appears exactly once in `data/pages.jsonl`.
4. No two pages share a Page ID.
