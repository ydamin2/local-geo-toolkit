
# Local GEO Toolkit

Free, zero-dependency tools that help a local business get understood and
cited by AI assistants and search engines — generative engine
optimization (GEO) for shops, restaurants and services that cannot pay
for an agency or a SaaS dashboard.

Built from real work running GEO for a small dessert shop in Quincy, MA:
the same checklist, structured data and FAQ patterns, packaged so any
local business can reuse them.

## What it does

- **Audit** a business profile JSON and score how complete and citable it
  is (name, address, phone, hours, website, category, geo, profiles).
- **Generate schema.org JSON-LD** (`LocalBusiness` / `Restaurant`) ready
  to paste into a website.
- **Generate FAQPage JSON-LD** from a simple question/answer list — the
  format AI assistants quote most often.
- **Generate `llms.txt`**, a plain-text fact sheet an AI assistant can
  cite verbatim.

## Quick start

No dependencies; Python 3.9+.

```bash
git clone <this-repo>
cd local-geo-toolkit
PYTHONPATH=src python3 -m local_geo.cli audit examples/business.json
PYTHONPATH=src python3 -m local_geo.cli business-schema examples/business.json
PYTHONPATH=src python3 -m local_geo.cli faq-schema examples/faq.json
PYTHONPATH=src python3 -m local_geo.cli llms-txt examples/business.json examples/faq.json
```

Or install it:

```bash
pip install .
local-geo audit examples/business.json
```

## Why GEO, not just SEO

Customers increasingly ask an AI assistant "best dessert near me" instead
of scrolling search results. Assistants cite businesses whose facts are
complete, consistent everywhere, and machine-readable. This toolkit
covers the free, do-it-yourself part of that: one source of truth for
your facts, structured data, FAQ markup and an `llms.txt`.

## Tests

```bash
python3 -m unittest discover -s tests -v
```

## Roadmap

- Consistency checker: compare name/address/phone/hours across a list of
  listing URLs.
- AI-citation tracker: log answers to a fixed set of prompts over time.
- WordPress / static-site snippets for the generated markup.

## License

MIT — use it for your own shop freely.
