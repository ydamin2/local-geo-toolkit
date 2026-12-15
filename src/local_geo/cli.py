
"""Command line interface: python -m local_geo.cli <command> ..."""
from __future__ import annotations

import argparse
import json
import sys

from .core import audit_business, business_jsonld, faq_jsonld, llms_txt


def _load(path: str):
    with open(path, encoding="utf-8") as fh:
        return json.load(fh)


def main(argv=None) -> int:
    parser = argparse.ArgumentParser(prog="local-geo", description=__doc__)
    sub = parser.add_subparsers(dest="command", required=True)
    for name, help_text in [
        ("audit", "Score a business profile JSON for GEO completeness"),
        ("business-schema", "Emit LocalBusiness JSON-LD"),
        ("faq-schema", "Emit FAQPage JSON-LD from a FAQ JSON list"),
        ("llms-txt", "Emit llms.txt (profile JSON, optional FAQ JSON)"),
    ]:
        p = sub.add_parser(name, help=help_text)
        p.add_argument("profile")
        if name == "llms-txt":
            p.add_argument("faq", nargs="?")
    args = parser.parse_args(argv)
    if args.command == "faq-schema":
        print(json.dumps(faq_jsonld(_load(args.profile)), indent=2, ensure_ascii=False))
    elif args.command == "audit":
        result = audit_business(_load(args.profile))
        print(json.dumps(result, indent=2, ensure_ascii=False))
        return 0 if result["ready_for_citation"] else 1
    elif args.command == "business-schema":
        print(json.dumps(business_jsonld(_load(args.profile)), indent=2, ensure_ascii=False))
    elif args.command == "llms-txt":
        faqs = _load(args.faq) if args.faq else None
        sys.stdout.write(llms_txt(_load(args.profile), faqs))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
