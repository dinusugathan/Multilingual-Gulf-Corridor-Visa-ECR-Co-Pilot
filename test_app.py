import unittest

from app import find_rules, validate


class VisaTests(unittest.TestCase):
    def test_languages(self):
        for query in ("dubai visit", "ദുബായ് വിസ", "दुबई वीज़ा"):
            with self.subTest(query=query):
                self.assertEqual(find_rules(query)[0]["country"], "AE")

    def test_validity(self):
        self.assertEqual(validate("OM", 5, "visit", "ECNR")["status"], "manual_review")

    def test_ecr_work(self):
        self.assertIn("emigration clearance", validate("QA", 6, "work", "ECR")["checks"][0])

    def test_airline_check(self):
        self.assertIn("OK-to-Board", validate("AE", 6, "visit", "ECNR")["checks"][0])

    def test_kuwait_self_transfer(self):
        self.assertEqual(validate("BH", 6, "visit", "ECNR", transit="KW",
                                  separate_pnr=True)["status"], "manual_review")

    def test_cleared_work_scenario(self):
        self.assertEqual(validate("SA", 6, "work", "ECR", clearance=True)["status"],
                         "fixture_checks_passed")

    def test_unsupported_route(self):
        self.assertEqual(validate("US", 12, "visit", "ECNR")["status"], "manual_review")
