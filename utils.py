import json
from datetime import datetime


def mask_sensitive_value(value, category):
    if not value:
        return value

    if category in ("Aadhaar Number",):

        clean = value.replace(" ", "").replace("-", "")
        if len(clean) >= 8:
            return clean[:4] + " **** " + clean[-4:]

    elif category == "PAN Number":

        if len(value) >= 5:
            return value[:2] + "***" + value[-1]

    elif category == "Credit Card Number":
        clean = value.replace(" ", "").replace("-", "")
        if len(clean) >= 8:
            return clean[:4] + " **** **** " + clean[-4:]

    elif category == "Email Address":

        parts = value.split("@")
        if len(parts) == 2:
            user = parts[0]
            if len(user) > 2:
                return user[0] + "*" * (len(user) - 2) + user[-1] + "@" + parts[1]

    elif category in ("API Key / Password",):

        if len(value) > 6:
            return value[:4] + "****" + value[-2:]

    elif category == "Phone Number":
        clean = value.replace(" ", "").replace("-", "")
        if len(clean) >= 6:
            return clean[:3] + "****" + clean[-3:]


    if len(value) > 4:
        return value[:2] + "*" * (len(value) - 4) + value[-2:]

    return "****"


def generate_report_text(findings, risk_info, summary_text):
    now = datetime.now().strftime("%Y-%m-%d %H:%M:%S")

    lines = [
        "=" * 60,
        "  SENSITIVE DATA DETECTION & COMPLIANCE REPORT",
        "=" * 60,
        f"  Generated: {now}",
        f"  Overall Risk Level: {risk_info['overall_risk']}",
        f"  Risk Score: {risk_info['risk_score']}/100",
        "=" * 60,
        "",
        "DETECTION RESULTS",
        "-" * 40,
    ]

    if not findings:
        lines.append("  No sensitive data detected.")
    else:
        for category, items in findings.items():
            lines.append(f"\n  [{category}] — {len(items)} found")
            for item in items:
                masked = mask_sensitive_value(item["match"], category)
                lines.append(f"    • {masked}")

    lines.append("")
    lines.append("=" * 60)
    lines.append("AI COMPLIANCE SUMMARY")
    lines.append("=" * 60)
    lines.append(summary_text)
    lines.append("")
    lines.append("-" * 60)
    lines.append("End of Report")

    return "\n".join(lines)


def truncate_text(text, max_length=200):
    if len(text) <= max_length:
        return text
    return text[:max_length - 3] + "..."
