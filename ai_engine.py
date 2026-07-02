import os
from groq import Groq
from dotenv import load_dotenv

load_dotenv()


_api_key = os.getenv("GROQ_API_KEY", "")
_client = None

if _api_key and _api_key != "your_groq_api_key_here":
    _client = Groq(api_key=_api_key)


MODEL_NAME = "llama-3.3-70b-versatile"


def is_configured():
    """Check if the API key is set up properly."""
    return _client is not None


def _call_groq(prompt, max_tokens=2048):
    """
    Send a prompt to Groq and get a response back.
    Handles the chat completion API format.
    """
    response = _client.chat.completions.create(
        model=MODEL_NAME,
        messages=[
            {
                "role": "system",
                "content": "You are a data compliance and security expert. Be concise, professional, and actionable."
            },
            {
                "role": "user",
                "content": prompt
            }
        ],
        temperature=0.3,
        max_tokens=max_tokens,
    )
    return response.choices[0].message.content


def generate_compliance_summary(document_text, findings, risk_info):
    """
    Ask the LLM to generate a structured compliance and security summary
    based on the document content and our detection results.

    Returns the summary as a markdown string.
    """
    if not is_configured():
        return _fallback_summary(findings, risk_info)


    findings_text = _format_findings_for_prompt(findings)

    prompt = f"""Analyze the following document and the sensitive data findings detected in it.
Provide a structured compliance report.

DOCUMENT CONTENT (first 3000 chars):
{document_text[:3000]}

DETECTED SENSITIVE DATA:
{findings_text}

RISK LEVEL: {risk_info['overall_risk']} (Score: {risk_info['risk_score']}/100)
REASON: {risk_info['reason']}

Please provide your analysis in this exact format:

## Compliance Observations
- List each compliance concern found
- Reference specific data types and regulations (DPDPA, PCI-DSS, etc.)

## Security Risks
- List each security risk identified
- Explain potential impact if this data were exposed

## Suggested Remediation Steps
- Provide actionable steps to fix each issue
- Prioritize by severity (address high-risk items first)

Keep the response professional, specific, and actionable. Use bullet points."""

    try:
        return _call_groq(prompt, max_tokens=2048)
    except Exception as e:
        print(f"Groq API error: {e}")
        return _fallback_summary(findings, risk_info)


def ask_question(question, document_text, findings):
    """
    Let the user ask a natural language question about their document.
    We pass the document + findings as context to the LLM.
    """
    if not is_configured():
        return ("⚠️ Groq API key not configured. Please add your API key "
                "to the .env file to enable Q&A. See .env.example for setup.")

    findings_text = _format_findings_for_prompt(findings)

    prompt = f"""You are a helpful assistant that answers questions about a document that was
scanned for sensitive data. Use the document content and detection results below to
answer the user's question accurately.

DOCUMENT CONTENT:
{document_text[:4000]}

DETECTED SENSITIVE DATA:
{findings_text}

USER QUESTION: {question}

Answer concisely and accurately based on the information above. If the answer isn't
in the provided context, say so honestly."""

    try:
        return _call_groq(prompt, max_tokens=1024)
    except Exception as e:
        err_msg = str(e).lower()
        if "429" in err_msg or "rate" in err_msg or "limit" in err_msg:
            return ("⏳ **Rate limit reached.** Too many requests in a short time. "
                    "Please wait a moment and try again.")
        elif "401" in err_msg or "invalid" in err_msg or "auth" in err_msg:
            return ("🔑 **Invalid API key.** Please double-check the key in your `.env` file. "
                    "Get a valid key from [console.groq.com](https://console.groq.com).")
        else:
            return f"⚠️ **Could not reach the AI service.** Please check your internet connection and try again."


def _format_findings_for_prompt(findings):
    """Turn our findings dict into a readable string for the LLM prompt."""
    if not findings:
        return "No sensitive data was detected."

    lines = []
    for category, items in findings.items():
        count = len(items)
        examples = [item["match"] for item in items[:3]]
        examples_str = ", ".join(examples)
        if count > 3:
            examples_str += f" ... and {count - 3} more"
        lines.append(f"- {category}: {count} found (e.g., {examples_str})")

    return "\n".join(lines)


def _fallback_summary(findings, risk_info):
    """
    Generate a basic summary without the API — useful when the user
    hasn't set up their key yet, or the API is down.
    """
    lines = [
        "## Compliance Observations",
        "",
    ]

    if not findings:
        lines.append("- No sensitive data detected. Document appears clean.")
        lines.append("")
        lines.append("## Security Risks")
        lines.append("- No immediate security risks identified.")
        lines.append("")
        lines.append("## Suggested Remediation Steps")
        lines.append("- No action required at this time.")
        return "\n".join(lines)

    for category, items in findings.items():
        count = len(items)
        if category == "Aadhaar Number":
            lines.append(f"- Found {count} Aadhaar number(s). Falls under India's Digital "
                        f"Personal Data Protection Act (DPDPA) 2023. Requires explicit consent for processing.")
        elif category == "PAN Number":
            lines.append(f"- Found {count} PAN number(s). Subject to Income Tax Act regulations. "
                        f"Must be stored securely with restricted access.")
        elif category == "Credit Card Number":
            lines.append(f"- Found {count} credit card number(s). PCI-DSS compliance required. "
                        f"Card numbers must not be stored in plain text.")
        elif category == "Email Address":
            lines.append(f"- Found {count} email address(es). Personal data under DPDPA. "
                        f"Ensure consent for storage and usage.")
        elif category == "Phone Number":
            lines.append(f"- Found {count} phone number(s). Personal data requiring consent under DPDPA.")
        elif category in ("Bank Details (IFSC)", "Bank Account Number"):
            lines.append(f"- Found {count} banking detail(s). Highly sensitive financial information "
                        f"requiring encryption and access controls.")
        elif category == "API Key / Password":
            lines.append(f"- Found {count} API key(s) or password(s). Critical security vulnerability — "
                        f"credentials should never appear in documents.")
        elif category == "Employee ID":
            lines.append(f"- Found {count} employee ID(s). Internal data that should have "
                        f"restricted distribution.")
        elif category == "Confidential Business Info":
            lines.append(f"- Found {count} confidential keyword(s). Document may contain "
                        f"business-sensitive information.")

    lines.append("")
    lines.append("## Security Risks")
    lines.append("")

    if risk_info["overall_risk"] == "High":
        lines.append("- **CRITICAL**: High-risk personal/financial data found in plain text.")
        lines.append("- Data exposure could lead to identity theft, financial fraud, or regulatory penalties.")
        lines.append("- Unauthorized access to this document poses serious liability risk.")
    elif risk_info["overall_risk"] == "Medium":
        lines.append("- Medium-risk personal identifiers found that could be used for social engineering.")
        lines.append("- Document should be handled with care and restricted distribution.")
    else:
        lines.append("- Low immediate risk, but confidential keywords suggest restricted content.")

    lines.append("")
    lines.append("## Suggested Remediation Steps")
    lines.append("")
    lines.append("- Redact or mask all detected sensitive data before sharing.")
    lines.append("- Apply encryption to documents containing personal/financial information.")
    lines.append("- Implement access controls — restrict who can view this document.")
    lines.append("- If API keys/passwords were found, rotate them immediately.")
    lines.append("- Review data handling policies to ensure DPDPA compliance.")
    lines.append("- Conduct a thorough audit of similar documents in your organization.")

    return "\n".join(lines)
