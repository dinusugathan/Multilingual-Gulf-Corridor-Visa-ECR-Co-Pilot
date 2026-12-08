"""Explore fictional Gulf travel compliance scenarios in three languages."""
import argparse
import json
from pathlib import Path
import unicodedata


def normalize(text):
    return unicodedata.normalize("NFC", text).casefold()


def tokenize(text):
    # Keep combining marks with their base letters in Malayalam and Devanagari.
    cleaned = "".join(char if unicodedata.category(char)[0] in "LMN" else " "
                      for char in normalize(text))
    return cleaned.split()


def find_rules(query, bm25=False):
    rules = json.loads(Path(__file__).with_name("rules.json").read_text(encoding="utf-8"))
    documents = [tokenize(" ".join([item["country"]] + item["aliases"])) for item in rules]
    query_tokens = tokenize(query)
    phrase = " " + " ".join(query_tokens) + " "
    matches = [index for index, rule in enumerate(rules) if any(
        " " + " ".join(tokenize(alias)) + " " in phrase
        for alias in [rule["country"]] + rule["aliases"])]
    if bm25 and matches:
        from rank_bm25 import BM25Okapi

        scores = BM25Okapi(documents).get_scores(query_tokens)
        matches.sort(key=lambda index: scores[index], reverse=True)
    return [rules[index] for index in matches]


def validate(country, months, purpose, passport_status, clearance=False, otb=False,
             transit="", separate_pnr=False):
    if type(months) is not int or months < 0:
        raise ValueError("Passport months must be a non-negative integer")
    if purpose not in ("visit", "work") or passport_status not in ("ECR", "ECNR", "unknown"):
        raise ValueError("Enter a valid travel purpose and passport status")
    matches = [rule for rule in find_rules(country) if rule["country"] == country.upper()]
    if not matches:
        return {"status": "manual_review", "checks": ["Destination outside fixture dataset"]}
    rule = matches[0]
    checks = []
    if months < rule["passport_months"]:
        checks.append("Passport validity below fixture threshold")
    if purpose == "work" and passport_status == "unknown":
        checks.append("Verify passport ECR status")
    if purpose == "work" and passport_status == "ECR" and rule["work_clearance"] and not clearance:
        checks.append("Verify emigration clearance for the ECR work scenario")
    if rule["ok_to_board_check"] and not otb:
        checks.append("Confirm the airline OK-to-Board requirement for this fixture")
    if transit.upper() == "KW" and separate_pnr:
        checks.append("Confirm Kuwait entry and baggage recheck for separate PNRs")
    return {"status": "manual_review" if checks else "fixture_checks_passed",
            "rule_id": rule["id"], "checks": checks}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    actions = parser.add_subparsers(dest="action", required=True)
    search = actions.add_parser("search")
    search.add_argument("query")
    search.add_argument("--bm25", action="store_true")
    check = actions.add_parser("check")
    check.add_argument("country", help="Two-letter destination code")
    check.add_argument("months", type=int)
    check.add_argument("purpose", choices=("visit", "work"))
    check.add_argument("passport_status", choices=("ECR", "ECNR", "unknown"))
    check.add_argument("--clearance", action="store_true")
    check.add_argument("--otb", action="store_true")
    check.add_argument("--transit", default="")
    check.add_argument("--separate-pnr", action="store_true")
    args = vars(parser.parse_args())
    action = args.pop("action")
    try:
        result = find_rules(**args) if action == "search" else validate(**args)
    except ValueError as error:
        parser.error(str(error))
    print(json.dumps({"dataset": "synthetic", "result": result}, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
