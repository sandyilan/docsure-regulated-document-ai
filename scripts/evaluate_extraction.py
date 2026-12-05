"""Evaluate local Ollama extraction and confidence-based review routing."""
import argparse
import json
import os
import re
import sys
from datetime import date
from datetime import datetime
from decimal import Decimal, InvalidOperation
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(PROJECT_ROOT))

from app.api import REVIEW_THRESHOLD, calculate_confidence, call_local_ai

FIELDS = ("document_number", "subject_name", "document_date", "amount")


def standard_cases():
    """30 regular layouts retained only as a baseline, not a headline score."""
    cases = []
    for index in range(1, 31):
        invoice_date = f"2026-11-{(index % 28) + 1:02d}"
        expected = {
            "document_number": f"INV-{index:03}",
            "subject_name": "Sample Customer",
            "document_date": invoice_date,
            "amount": f"${index * 10}.00",
        }
        cases.append({
            "name": f"standard_{index:02d}",
            "group": "standard",
            "text": (
                f"Invoice Number: {expected['document_number']}\n"
                f"Customer: {expected['subject_name']}\n"
                f"Date: {invoice_date}\nTotal: {expected['amount']}"
            ),
            "expected": expected,
        })
    return cases


# Different labels, order, formatting, omissions, and source warnings.
# These are separate from the original regular-layout fixtures.
MESSY_CASES = [
    ("messy_01", "Invoice INV-A101\nBill To: Asha Retail\nIssued: 2026-10-01\nBalance Due $315.50", {"document_number": "INV-A101", "subject_name": "Asha Retail", "document_date": "2026-10-01", "amount": "$315.50"}),
    ("messy_02", "Customer name - BluePeak Stores\nTotal payable: $88.00\nDocument ID: DOC-B202\nDate: 2026-10-02", {"document_number": "DOC-B202", "subject_name": "BluePeak Stores", "document_date": "2026-10-02", "amount": "$88.00"}),
    ("messy_03", "TAX INVOICE\nNo. INV-C303\nIssued date: 2026-10-03\nMember: CityMart\nAmount: $1,250.00", {"document_number": "INV-C303", "subject_name": "CityMart", "document_date": "2026-10-03", "amount": "$1250.00"}),
    ("messy_04", "Invoice reference: INV-D404\nName: Delta Traders\n2026-10-04\nAmount due: $72.00", {"document_number": "INV-D404", "subject_name": "Delta Traders", "document_date": "2026-10-04", "amount": "$72.00"}),
    ("messy_05", "Invoice ID: INV-E505\nCustomer: Echo Supplies\nIssued: 05/10/2026\nGrand total: $420.00", {"document_number": "INV-E505", "subject_name": "Echo Supplies", "document_date": "2026-10-05", "amount": "$420.00"}),
    ("messy_06", "Invoice: INV-F606\nBuyer: Foxtrot Foods\nDate of issue: 2026-10-06\nNet payable: $99.00", {"document_number": "INV-F606", "subject_name": "Foxtrot Foods", "document_date": "2026-10-06", "amount": "$99.00"}),
    ("messy_07", "Invoice Number: INV-G707\nCustomer: Greenline\nTotal: $210.00\nDocument date: pending verification", {"document_number": "INV-G707", "subject_name": "Greenline", "document_date": None, "amount": "$210.00"}),
    ("messy_08", "Invoice number: INV-H808\nCustomer: Harbor Market\nDate: 2026-10-08\nAmount pending verification", {"document_number": "INV-H808", "subject_name": "Harbor Market", "document_date": "2026-10-08", "amount": None}),
    ("messy_09", "Invoice no: INV-I909\nCustomer: Indigo Ltd\nDate: 2026-10-09\nTotal: $45.00\nCustomer address pending verification", {"document_number": "INV-I909", "subject_name": "Indigo Ltd", "document_date": "2026-10-09", "amount": "$45.00"}),
    ("messy_10", "INVOICE / INV-J010\nRecipient: Juniper Co\nIssued on 2026-10-10\nDue: $180.00", {"document_number": "INV-J010", "subject_name": "Juniper Co", "document_date": "2026-10-10", "amount": "$180.00"}),
    ("messy_11", "Invoice No. INV-K111\nCustomer: Kaveri Textiles\nDate: 2026-10-11\nBalance: $0.00", {"document_number": "INV-K111", "subject_name": "Kaveri Textiles", "document_date": "2026-10-11", "amount": "$0.00"}),
    ("messy_12", "Reference INV-L212 | Client: Lotus Pharma | Issued: 2026-10-12 | Total invoice value: $650.00", {"document_number": "INV-L212", "subject_name": "Lotus Pharma", "document_date": "2026-10-12", "amount": "$650.00"}),
]


def normalize(field, value):
    if value is None:
        return None

    text = str(value).strip()
    if field == "amount":
        try:
            return str(Decimal(re.sub(r"[^0-9.-]", "", text)).quantize(Decimal("0.01")))
        except (InvalidOperation, ValueError):
            return re.sub(r"\s+", "", text).lower()
    if field == "document_date":
        for pattern in ("%Y-%m-%d", "%d/%m/%Y", "%Y/%m/%d"):
            try:
                return datetime.strptime(text, pattern).date().isoformat()
            except ValueError:
                continue
    if field == "subject_name":
        return re.sub(r"[^a-z0-9]", "", text.lower())
    return re.sub(r"\s+", "", text).upper()


def evaluate_case(case, require_ollama):
    extracted, ai_used = call_local_ai(case["text"])
    if require_ollama and not ai_used:
        raise RuntimeError("Ollama was unavailable; no fallback score was recorded.")

    field_matches = {
        field: normalize(field, extracted.get(field)) == normalize(field, case["expected"][field])
        for field in FIELDS
    }
    correct_fields = sum(field_matches.values())
    extraction_is_correct = correct_fields == len(FIELDS)
    confidence = calculate_confidence(extracted, ai_used, case["text"])
    sent_to_review = confidence < REVIEW_THRESHOLD
    return {
        "correct_fields": correct_fields,
        "is_correct": extraction_is_correct,
        "sent_to_review": sent_to_review,
        "ai_used": ai_used,
        "confidence": confidence,
        "field_matches": field_matches,
        "expected": case["expected"],
        "extracted": {field: extracted.get(field) for field in FIELDS},
    }


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--require-ollama", action="store_true")
    parser.add_argument("--output", default="docs/extraction_evaluation_results.json")
    arguments = parser.parse_args()

    cases = standard_cases() + [
        {"name": name, "group": "messy", "text": text, "expected": expected}
        for name, text, expected in MESSY_CASES
    ]
    totals = {"standard": {"documents": 0, "correct_fields": 0}, "messy": {"documents": 0, "correct_fields": 0}}
    routing = {"wrong_sent_to_review": 0, "wrong_not_sent_to_review": 0, "correct_sent_to_review": 0, "correct_not_sent_to_review": 0}
    all_ai_used = True
    wrong_case_samples = []
    correct_confidences = []
    wrong_confidences = []

    for case in cases:
        result = evaluate_case(case, arguments.require_ollama)
        totals[case["group"]]["documents"] += 1
        totals[case["group"]]["correct_fields"] += result["correct_fields"]
        all_ai_used = all_ai_used and result["ai_used"]
        if result["is_correct"]:
            correct_confidences.append(result["confidence"])
        else:
            wrong_confidences.append(result["confidence"])
            if len(wrong_case_samples) < 10:
                wrong_case_samples.append({"name": case["name"], "group": case["group"], **result})
        if result["is_correct"] and result["sent_to_review"]:
            routing["correct_sent_to_review"] += 1
        elif result["is_correct"]:
            routing["correct_not_sent_to_review"] += 1
        elif result["sent_to_review"]:
            routing["wrong_sent_to_review"] += 1
        else:
            routing["wrong_not_sent_to_review"] += 1

    for group in totals.values():
        group["field_accuracy"] = round(group["correct_fields"] / (group["documents"] * len(FIELDS)), 4)

    results = {
        "evaluated_at": date.today().isoformat(),
        "provider": "ollama" if all_ai_used else "fallback",
        "model": os.getenv("OLLAMA_MODEL", "qwen2.5:1.5b") if all_ai_used else None,
        "document_count": len(cases),
        "standard_layouts": totals["standard"],
        "messy_layouts": totals["messy"],
        "review_routing": routing,
        "confidence_summary": {
            "correct_document_average": round(sum(correct_confidences) / len(correct_confidences), 4) if correct_confidences else None,
            "incorrect_document_average": round(sum(wrong_confidences) / len(wrong_confidences), 4) if wrong_confidences else None,
        },
        "wrong_case_samples": wrong_case_samples,
    }
    output = Path(arguments.output)
    output.parent.mkdir(parents=True, exist_ok=True)
    output.write_text(json.dumps(results, indent=2), encoding="utf-8")
    print(json.dumps(results, indent=2))


if __name__ == "__main__":
    main()
