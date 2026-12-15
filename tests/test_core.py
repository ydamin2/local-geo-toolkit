
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))

from local_geo.core import audit_business, business_jsonld, faq_jsonld, llms_txt

PROFILE = {
    "name": "Example Coconut Desserts",
    "address": "1 Main St, Quincy, MA",
    "phone": "617-555-0100",
    "hours": "Mo-Su 11:00-22:00",
    "website": "https://example.com",
    "category": "Dessert shop",
    "description": "Fresh coconut jelly and Asian desserts.",
    "geo": {"lat": 42.25, "lng": -71.0},
    "same_as": ["https://instagram.com/example"],
}


class AuditTests(unittest.TestCase):
    def test_complete_profile_scores_high(self):
        result = audit_business(PROFILE)
        self.assertTrue(result["ready_for_citation"])
        self.assertGreaterEqual(result["score"], 80)

    def test_missing_fields_are_reported(self):
        result = audit_business({"name": "Only Name"})
        self.assertFalse(result["ready_for_citation"])
        self.assertIn("phone", result["missing_required"])

    def test_bad_website_and_phone_flagged(self):
        bad = dict(PROFILE, website="example.com", phone="123")
        issues = audit_business(bad)["issues"]
        self.assertTrue(any("https://" in i for i in issues))
        self.assertTrue(any("Phone" in i for i in issues))


class SchemaTests(unittest.TestCase):
    def test_business_jsonld(self):
        data = business_jsonld(PROFILE)
        self.assertEqual(data["@type"], "LocalBusiness")
        self.assertEqual(data["geo"]["latitude"], 42.25)

    def test_faq_jsonld_skips_incomplete(self):
        data = faq_jsonld([
            {"question": "Do you deliver?", "answer": "Yes, within 5 miles."},
            {"question": "", "answer": "ignored"},
        ])
        self.assertEqual(len(data["mainEntity"]), 1)

    def test_llms_txt_contains_facts_and_faq(self):
        text = llms_txt(PROFILE, [{"question": "Hours?", "answer": "11-22 daily."}])
        self.assertIn("# Example Coconut Desserts", text)
        self.assertIn("11-22 daily.", text)


if __name__ == "__main__":
    unittest.main()
