# Multilingual Gulf Corridor Visa & ECR Co-Pilot

A Python portfolio implementation with fictional fixtures for six GCC countries. Its search recognizes country aliases in English, Malayalam, and Hindi without a translation service. The structured check produces review reasons for passport validity, ECR work clearance, an airline OK-to-Board flag, and Kuwait separate-PNR transit.

## Run locally

Python 3.10 or newer. Default search and checks use the standard library.

```bash
python app.py search "ദുബായ് വിസ"
python app.py search "कुवैत वीज़ा"
python app.py check AE 5 work ECR
python app.py check BH 7 visit ECNR --transit KW --separate-pnr
python -m unittest -v
```

Use `--clearance` and `--otb` only to represent confirmed inputs in a fixture scenario. For optional BM25 ordering of queries with multiple matching destinations, install `requirements-ranking.txt` and pass `--bm25` to `search`.

The fixtures are illustrative and carry identifiers for traceability. They do not model official entry, visa, or eMigrate policy. A real itinerary requires verification with the relevant authority and carrier, including any separate-ticket transfer.
