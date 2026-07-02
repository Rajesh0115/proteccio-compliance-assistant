import re
from collections import defaultdict

PATTERNS = {
    "Aadhaar Number": [

        re.compile(r"\b[2-9]\d{3}\s\d{4}\s\d{4}\b"),

        re.compile(r"\b[2-9]\d{3}\d{4}\d{4}\b"),

        re.compile(r"\b[2-9]\d{3}-\d{4}-\d{4}\b"),
    ],
    "PAN Number": [

        re.compile(r"\b[A-Z]{5}\d{4}[A-Z]\b"),
    ],
    "Email Address": [
        re.compile(r"\b[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Z|a-z]{2,}\b"),
    ],
    "Phone Number": [

        re.compile(r"\b(?:\+91[\s-]?)?[6-9]\d{9}\b"),
        re.compile(r"\b\+91[\s-]?\d{5}[\s-]?\d{5}\b"), 
        re.compile(r"\b0\d{2,4}[\s-]?\d{6,8}\b"),
    ],
    "Credit Card Number": [
        re.compile(r"\b4\d{3}[\s-]?\d{4}[\s-]?\d{4}[\s-]?\d{4}\b"),
        re.compile(r"\b5[1-5]\d{2}[\s-]?\d{4}[\s-]?\d{4}[\s-]?\d{4}\b"),
        re.compile(r"\b3[47]\d{2}[\s-]?\d{6}[\s-]?\d{5}\b"),
    ],
    "Bank Details (IFSC)": [
        re.compile(r"\b[A-Z]{4}0[A-Z0-9]{6}\b"),
    ],
    "Bank Account Number": [
        re.compile(r"\b(?:account\s*(?:no|number|#|:)\s*[:\s]?\s*)(\d{9,18})\b", re.IGNORECASE),
    ],
    "API Key / Password": [
        re.compile(r"\bsk-[A-Za-z0-9]{20,}\b"),
        re.compile(r"(?:api[_-]?key|apikey|api_secret|secret_key)\s*[=:]\s*['\"]?([A-Za-z0-9_\-\.]{8,})['\"]?", re.IGNORECASE),
        re.compile(r"(?:password|passwd|pwd)\s*[=:]\s*['\"]?([^\s'\"]{4,})['\"]?", re.IGNORECASE),
        re.compile(r"Bearer\s+[A-Za-z0-9_\-\.]{20,}", re.IGNORECASE),
        re.compile(r"\bAKIA[0-9A-Z]{16}\b"),
    ],
    "Employee ID": [
        re.compile(r"\b(?:EMP|EID|EMPID)[-_]?\d{3,8}\b", re.IGNORECASE),
        re.compile(r"(?:employee\s*(?:id|no|number))\s*[:#]?\s*(\d{3,8})", re.IGNORECASE),
    ],
}

CONFIDENTIAL_KEYWORDS = [
    "confidential", "proprietary", "trade secret", "internal only",
    "do not distribute", "restricted", "classified",
    "revenue", "net profit", "gross margin", "ebitda",
    "salary", "compensation", "annual package", "ctc",
    "nda", "non-disclosure", "merger", "acquisition",
    "board meeting", "investor", "valuation",
]


def scan_document(text):
    findings = defaultdict(list)

    for category, patterns in PATTERNS.items():
        seen_values = set()

        for pattern in patterns:
            for match in pattern.finditer(text):
                value = match.group(1) if match.lastindex else match.group(0)
                value_clean = value.strip()

                if value_clean not in seen_values:
                    seen_values.add(value_clean)
                    findings[category].append({
                        "match": value_clean,
                        "position": match.span(),
                    })

    text_lower = text.lower()
    for keyword in CONFIDENTIAL_KEYWORDS:
        if keyword in text_lower:
            idx = text_lower.find(keyword)
            snippet_start = max(0, idx - 20)
            snippet_end = min(len(text), idx + len(keyword) + 20)
            context = text[snippet_start:snippet_end].strip()

            findings["Confidential Business Info"].append({
                "match": keyword,
                "context": f"...{context}...",
                "position": (idx, idx + len(keyword)),
            })

    return dict(findings)


def get_summary_stats(findings):
    stats = {}
    total = 0
    for category, items in findings.items():
        count = len(items)
        stats[category] = count
        total += count
    stats["_total"] = total
    return stats
