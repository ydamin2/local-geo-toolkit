
"""Core helpers: audit a local-business profile and emit structured data.

GEO (generative engine optimization) is about making a business easy for
AI assistants and search engines to understand and cite. That starts with
complete, consistent facts (name, address, phone, hours) and machine-
readable structured data (schema.org JSON-LD, FAQ markup, llms.txt).
Everything here uses only the Python standard library.
"""
from __future__ import annotations

REQUIRED_FIELDS = ["name", "address", "phone", "hours", "website", "category"]
RECOMMENDED_FIELDS = ["description", "geo", "same_as", "price_range", "menu_url"]


def audit_business(profile: dict) -> dict:
    """Score how complete a business profile is for AI/search citation."""
    missing_required = [f for f in REQUIRED_FIELDS if not profile.get(f)]
    missing_recommended = [f for f in RECOMMENDED_FIELDS if not profile.get(f)]
    total = len(REQUIRED_FIELDS) * 2 + len(RECOMMENDED_FIELDS)
    earned = total - len(missing_required) * 2 - len(missing_recommended)
    score = round(100 * earned / total) if total else 0
    issues = []
    for field in missing_required:
        issues.append(f"Missing required field: {field}")
    for field in missing_recommended:
        issues.append(f"Missing recommended field: {field}")
    phone = str(profile.get("phone", ""))
    if phone and sum(ch.isdigit() for ch in phone) < 7:
        issues.append("Phone number looks too short to be dialable")
    website = str(profile.get("website", ""))
    if website and not website.startswith(("http://", "https://")):
        issues.append("Website should be a full URL starting with https://")
    return {
        "score": score,
        "missing_required": missing_required,
        "missing_recommended": missing_recommended,
        "issues": issues,
        "ready_for_citation": not missing_required,
    }


def business_jsonld(profile: dict) -> dict:
    """Build schema.org LocalBusiness JSON-LD from a profile dict."""
    data = {
        "@context": "https://schema.org",
        "@type": profile.get("schema_type", "LocalBusiness"),
        "name": profile.get("name"),
        "address": profile.get("address"),
        "telephone": profile.get("phone"),
        "url": profile.get("website"),
        "openingHours": profile.get("hours"),
        "description": profile.get("description"),
        "priceRange": profile.get("price_range"),
        "sameAs": profile.get("same_as"),
    }
    geo = profile.get("geo") or {}
    if geo.get("lat") is not None and geo.get("lng") is not None:
        data["geo"] = {
            "@type": "GeoCoordinates",
            "latitude": geo["lat"],
            "longitude": geo["lng"],
        }
    return {k: v for k, v in data.items() if v not in (None, "", [])}


def faq_jsonld(faqs: list[dict]) -> dict:
    """Build schema.org FAQPage JSON-LD from [{'question':..., 'answer':...}]."""
    entities = []
    for item in faqs:
        question = str(item.get("question", "")).strip()
        answer = str(item.get("answer", "")).strip()
        if not question or not answer:
            continue
        entities.append({
            "@type": "Question",
            "name": question,
            "acceptedAnswer": {"@type": "Answer", "text": answer},
        })
    return {"@context": "https://schema.org", "@type": "FAQPage", "mainEntity": entities}


def llms_txt(profile: dict, faqs: list[dict] | None = None) -> str:
    """Render an llms.txt summary an AI assistant can cite verbatim."""
    lines = [f"# {profile.get('name', 'Local business')}", ""]
    if profile.get("description"):
        lines += [f"> {profile['description']}", ""]
    for label, key in [("Category", "category"), ("Address", "address"),
                       ("Phone", "phone"), ("Hours", "hours"),
                       ("Website", "website")]:
        if profile.get(key):
            lines.append(f"- {label}: {profile[key]}")
    for url in profile.get("same_as") or []:
        lines.append(f"- Profile: {url}")
    if faqs:
        lines += ["", "## FAQ", ""]
        for item in faqs:
            if item.get("question") and item.get("answer"):
                lines += [f"### {item['question']}", "", str(item["answer"]), ""]
    return "\n".join(lines).rstrip() + "\n"
