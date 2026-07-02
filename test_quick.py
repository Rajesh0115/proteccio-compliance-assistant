"""Quick test to verify detection engine works."""
from document_parser import extract_text
from detector import scan_document, get_summary_stats
from risk_classifier import classify_risk


with open("sample_data/test_document.txt", "rb") as f:
    text = f.read().decode("utf-8")

findings = scan_document(text)
stats = get_summary_stats(findings)
risk = classify_risk(findings)

print("=== Detection Results ===")
for category, items in findings.items():
    print(f"  {category}: {len(items)} found")
    for item in items[:2]:
        print(f"    -> {item['match']}")

print(f"\nTotal: {stats['_total']} items")
print(f"Risk: {risk['overall_risk']} (score: {risk['risk_score']})")
print(f"Reason: {risk['reason']}")
print("\nAll good!")
