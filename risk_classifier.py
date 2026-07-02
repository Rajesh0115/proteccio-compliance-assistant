HIGH_RISK_CATEGORIES = {
    "Aadhaar Number",
    "PAN Number",
    "Credit Card Number",
    "Bank Details (IFSC)",
    "Bank Account Number",
    "API Key / Password",
}

MEDIUM_RISK_CATEGORIES = {
    "Email Address",
    "Phone Number",
    "Employee ID",
}

LOW_RISK_CATEGORIES = {
    "Confidential Business Info",
}


def classify_risk(findings):
    if not findings:
        return {
            "overall_risk": "Low",
            "category_risks": {},
            "risk_score": 5,
            "reason": "No sensitive data detected in the document.",
        }

    category_risks = {}
    high_count = 0
    medium_count = 0
    low_count = 0

    for category, items in findings.items():
        n = len(items)
        if n == 0:
            continue

        if category in HIGH_RISK_CATEGORIES:
            category_risks[category] = "High"
            high_count += n
        elif category in MEDIUM_RISK_CATEGORIES:
            category_risks[category] = "Medium"
            medium_count += n
        else:
            category_risks[category] = "Low"
            low_count += n


    if high_count > 0:
        overall = "High"
        score = min(95, 60 + high_count * 5)
        reason = (
            f"Found {high_count} high-risk item(s) including "
            f"{', '.join(c for c in findings if c in HIGH_RISK_CATEGORIES)}. "
            "Immediate attention required."
        )
    elif medium_count > 0:
        overall = "Medium"
        score = min(55, 30 + medium_count * 5)
        reason = (
            f"Found {medium_count} medium-risk item(s) such as "
            f"{', '.join(c for c in findings if c in MEDIUM_RISK_CATEGORIES)}. "
            "Review recommended."
        )
    else:
        overall = "Low"
        score = min(25, 10 + low_count * 3)
        reason = (
            "Only low-risk items found (e.g., confidential keywords). "
            "Minimal immediate risk but review suggested."
        )

    return {
        "overall_risk": overall,
        "category_risks": category_risks,
        "risk_score": score,
        "reason": reason,
    }


def get_risk_color(risk_level):
    colors = {
        "High": "#e74c3c",
        "Medium": "#f39c12",
        "Low": "#27ae60",
    }
    return colors.get(risk_level, "#95a5a6")


def get_risk_emoji(risk_level):
    emojis = {
        "High": "🔴",
        "Medium": "🟡",
        "Low": "🟢",
    }
    return emojis.get(risk_level, "⚪")
