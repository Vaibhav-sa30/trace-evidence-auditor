import unittest

from src.validator import validate_prediction


class ValidatorTests(unittest.TestCase):
    def test_exact_quote_and_known_url_pass(self):
        record = {
            "response_evidence_quote_excerpt": "The company deployed a monitoring update.",
            "response_source_urls": "https://example.org/report",
        }
        prediction = {
            "attribution": "Explicit attribution",
            "action_level": "Substantive",
            "supporting_quote": "deployed a monitoring update",
            "source_url": "https://example.org/report",
        }
        result = validate_prediction(record, prediction)
        self.assertTrue(result["all_checks_passed"])

    def test_invented_quote_fails(self):
        record = {
            "response_evidence_quote_excerpt": "The company deployed a monitoring update.",
            "response_source_urls": "https://example.org/report",
        }
        prediction = {
            "attribution": "Explicit attribution",
            "action_level": "Substantive",
            "supporting_quote": "The company fixed every issue.",
            "source_url": "https://example.org/report",
        }
        result = validate_prediction(record, prediction)
        self.assertFalse(result["quote_check_passed"])
        self.assertFalse(result["all_checks_passed"])

    def test_no_response_record_can_have_empty_quote(self):
        record = {"response_evidence_quote_excerpt": "", "response_source_urls": ""}
        prediction = {
            "attribution": "No response located",
            "action_level": "None",
            "supporting_quote": "",
            "source_url": "",
        }
        result = validate_prediction(record, prediction)
        self.assertTrue(result["all_checks_passed"])


if __name__ == "__main__":
    unittest.main()
