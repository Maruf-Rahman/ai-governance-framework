"""Validate a synthetic AI risk register and generate readiness reports."""
import argparse
import datetime as dt
import json
from pathlib import Path
import sys

VERSION = "0.1.0"
STATUS = {"open", "mitigated", "accepted"}
REQUIRED = {"id", "system", "title", "description", "owner", "likelihood", "impact",
            "status", "mitigation", "evidence", "review_date", "approver"}

def risk_level(score):
    if score >= 20: return "critical"
    if score >= 12: return "high"
    if score >= 6: return "medium"
    return "low"

def validate(data):
    if not isinstance(data, list) or not data:
        raise ValueError("risk register must be a nonempty JSON array")
    errors, ids = [], set()
    for index, risk in enumerate(data, 1):
        prefix = f"Risk #{index}: "
        if not isinstance(risk, dict):
            errors.append(prefix + "must be an object")
            continue
        missing = REQUIRED - risk.keys()
        extra = risk.keys() - REQUIRED
        if missing or extra:
            errors.append(prefix + "missing or unknown fields: " +
                          ", ".join(sorted(missing | extra)))
            continue
        for key in ("id", "system", "title", "description", "owner", "mitigation"):
            if not isinstance(risk[key], str) or not risk[key].strip():
                errors.append(prefix + key + " must be a nonempty string")
        if isinstance(risk["id"], str):
            if risk["id"] in ids:
                errors.append(prefix + "duplicate ID")
            ids.add(risk["id"])
        for key in ("likelihood", "impact"):
            if type(risk[key]) is not int or not 1 <= risk[key] <= 5:
                errors.append(prefix + key + " must be an integer from 1 to 5")
        if not isinstance(risk["status"], str) or risk["status"] not in STATUS:
            errors.append(prefix + "invalid status")
        if not isinstance(risk["evidence"], list) or any(
            not isinstance(x, str) or not x.strip() for x in risk["evidence"]
        ):
            errors.append(prefix + "evidence must contain reference strings")
        try:
            if not isinstance(risk["review_date"], str):
                raise ValueError
            date = dt.date.fromisoformat(risk["review_date"])
            if date.isoformat() != risk["review_date"]:
                raise ValueError
        except ValueError:
            errors.append(prefix + "review_date must be YYYY-MM-DD")
        if not isinstance(risk["approver"], str):
            errors.append(prefix + "approver must be a string (empty if not accepted)")
        if risk["status"] == "accepted":
            if not isinstance(risk["approver"], str) or not risk["approver"].strip():
                errors.append(prefix + "accepted risk requires a named approver")
            elif risk["approver"].strip().casefold() == str(risk["owner"]).strip().casefold():
                errors.append(prefix + "accepted risk requires a different approver from owner")
        if risk["status"] in ("accepted", "mitigated") and not risk["evidence"]:
            errors.append(prefix + "accepted or mitigated risk requires evidence references")
    if errors:
        raise ValueError("; ".join(errors))
    return data

def report(data, as_of):
    risks = []
    for item in validate(data):
        score = item["likelihood"] * item["impact"]
        level = risk_level(score)
        overdue = dt.date.fromisoformat(item["review_date"]) < as_of
        blockers = []
        if item["status"] == "open" and level in ("critical", "high"):
            blockers.append("open high or critical risk")
        if overdue:
            blockers.append("review date expired")
        risks.append({"id": item["id"], "system": item["system"], "title": item["title"],
                      "owner": item["owner"], "status": item["status"], "score": score,
                      "level": level, "review_date": item["review_date"], "blockers": blockers})
    counts = {level: sum(r["level"] == level for r in risks)
              for level in ("critical", "high", "medium", "low")}
    return {"version": VERSION, "as_of": as_of.isoformat(), "risk_count": len(risks),
            "level_counts": counts, "release_gate": "review-required" if any(
                r["blockers"] for r in risks) else "register-checks-passed",
            "risks": risks, "disclaimer": "Advisory register checks only; not a release approval or legal certification."}

def markdown(result):
    lines = ["# AI risk register report", "", f"As of: {result['as_of']}",
             f"Advisory gate: **{result['release_gate']}**", "", result["disclaimer"], "",
             "| ID | System | Risk | Owner | Status | Score | Level | Blocker |",
             "| --- | --- | --- | --- | --- | --- | --- | --- |"]
    def cell(x):
        return str(x).replace("|", "&#124;").replace("\n", " ")
    for r in result["risks"]:
        values = [r[k] for k in ("id", "system", "title", "owner", "status", "score", "level")]
        values.append("; ".join(r["blockers"]) or "None")
        lines.append("| " + " | ".join(map(cell, values)) + " |")
    return "\n".join(lines)

def parse_date(value):
    try:
        date = dt.date.fromisoformat(value)
        if date.isoformat() != value:
            raise ValueError
        return date
    except ValueError as exc:
        raise argparse.ArgumentTypeError("use YYYY-MM-DD") from exc

def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("register", type=Path)
    parser.add_argument("--as-of", type=parse_date, default=dt.date.today(),
                        help="Set review date explicitly for reproducible reports")
    parser.add_argument("--format", choices=("json", "markdown"), default="json")
    args = parser.parse_args(argv)
    try:
        with args.register.open(encoding="utf-8") as f:
            result = report(json.load(f), args.as_of)
    except (OSError, ValueError) as exc:
        print(f"Input error: {exc}", file=sys.stderr)
        return 2
    print(json.dumps(result, indent=2) if args.format == "json" else markdown(result))
    return 1 if result["release_gate"] == "review-required" else 0

if __name__ == "__main__":
    raise SystemExit(main())
