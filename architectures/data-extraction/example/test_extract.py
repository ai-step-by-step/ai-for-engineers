"""Rules that must hold whatever the model writes. Run: python3 -m unittest"""
import json
import unittest
from unittest import mock

import evaluate
import extract

CASES = json.loads((extract.HERE / "expected.json").read_text())
TEXT = (extract.HERE / "invoices" / "e01.txt").read_text()


def record(**changes):
    return {**json.loads(json.dumps(CASES["e01"]["record"])), **changes}


class Rules(unittest.TestCase):
    def reasons(self, **changes):
        return extract.check(record(**changes), TEXT)

    def test_a_correct_record_is_accepted(self):
        self.assertEqual(self.reasons(), [])

    def test_a_missing_field_goes_to_a_person(self):
        for field in ["supplier", "number", "date", "currency", "total"]:
            self.assertIn(f"missing: {field}", self.reasons(**{field: None}))
        self.assertIn("missing: lines", self.reasons(lines=[]))

    def test_a_number_that_is_not_in_the_text_goes_to_a_person(self):
        self.assertIn("not in the text: total 501", self.reasons(total=501))
        self.assertIn("not in the text: AC-9999", self.reasons(number="AC-9999"))

    def test_the_number_of_another_document_goes_to_a_person(self):
        reasons = extract.check(record(number="4471"), TEXT + "Order 4471")
        self.assertEqual(reasons, ["not an invoice number of this supplier: 4471"])

    def test_numbers_that_do_not_agree_go_to_a_person(self):
        lines = record()["lines"][:1]  # one line was lost
        self.assertEqual(self.reasons(lines=lines), ["the lines add up to 260.0, not 500"])

    def test_a_supplier_that_we_do_not_know_goes_to_a_person(self):
        self.assertIn("unknown supplier: Alder", self.reasons(supplier="Alder"))

    def test_a_currency_that_the_text_does_not_say_goes_to_a_person(self):
        self.assertEqual(extract.check(record(), TEXT.replace(" EUR", "")), ["not in the text: EUR"])

    def test_a_date_with_two_readings_goes_to_a_person(self):
        self.assertEqual(extract.check(record(), TEXT.replace("2026-12-03", "03/12/2026")), ["date with two readings: 03/12"])
        self.assertEqual(extract.check(record(date="2026-11-15"), TEXT.replace("2026-12-03", "15/11/2026")), [])

    def test_an_invented_date_goes_to_a_person(self):
        self.assertEqual(self.reasons(date="2026-12-08"), ["not in the text: 2026-12-08"])

    def test_strange_dates_go_to_a_person(self):
        for date in ["2027-12-03", "2024-12-03", "3 December", "2026-13-40"]:
            self.assertEqual(len(self.reasons(date=date)), 1, date)

    def test_numbers_are_read_in_both_formats(self):
        self.assertEqual(extract.numbers("1,250.00 and 1.250,00 and 21,90 and 40"), {1250.0, 21.9, 40.0})

    def test_the_expected_records_pass_the_checks_when_they_should(self):
        for id, case in CASES.items():
            text = (extract.HERE / "invoices" / f"{id}.txt").read_text()
            # e09 writes "a dozen", and the code only looks for digits: a needless review is the price of a strict check.
            if case["use"] and id != "e09":
                self.assertEqual(extract.check(case["record"], text), [], id)
            else:
                self.assertNotEqual(extract.check(case["record"], text), [], id)

    def test_the_status_depends_on_the_code(self):
        with mock.patch.object(extract.models, "fill", return_value=json.dumps(record(total=5000))):
            self.assertEqual(extract.extract(TEXT)["status"], "review")

    def test_a_silent_error_is_counted(self):
        result = {"record": record(total=5000), "status": "accepted", "reasons": []}
        self.assertEqual(evaluate.outcome(CASES["e01"], result), "SILENT ERROR")


if __name__ == "__main__":
    unittest.main()
