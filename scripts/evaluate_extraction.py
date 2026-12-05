"""Evaluate field extraction on 30 synthetic invoice texts."""
import re
from datetime import date


def extract(text):
    def match(pattern):
        found = re.search(pattern, text, re.IGNORECASE)
        return found.group(1).strip() if found else None
    return {
        "document_number": match(r"(?:invoice|document)\s*(?:number|no\.?|id)?\s*[:#-]\s*([A-Z0-9-]+)"),
        "subject_name": match(r"(?:customer|name)\s*[:#-]\s*([A-Za-z .'-]+)"),
        "document_date": match(r"(?:date|issued)\s*[:#-]\s*(\d{4}-\d{2}-\d{2})"),
        "amount": match(r"(?:total|amount|balance)\s*[:#-]?\s*(\$?\s?\d+(?:\.\d{2})?)"),
    }


def cases():
    return [{
        "text": f"Invoice Number: INV-{index:03}\nCustomer: Sample Customer\nDate: 2026-11-{(index % 28) + 1:02}\nTotal: ${index * 10}.00",
        "expected": {"document_number": f"INV-{index:03}", "subject_name": "Sample Customer", "document_date": f"2026-11-{(index % 28) + 1:02}", "amount": f"${index * 10}.00"},
    } for index in range(1, 31)]


def main():
    total = correct = 0
    for case in cases():
        actual = extract(case["text"])
        for field, expected in case["expected"].items():
            total += 1
            correct += actual[field] == expected
    print(f"evaluated_at={date.today().isoformat()} documents=30 fields={total} field_accuracy={correct / total:.2%}")


if __name__ == "__main__":
    main()
