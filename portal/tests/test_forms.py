from django.test import SimpleTestCase
from portal.forms import ReportPeriodForm

class ReportPeriodFormTests(SimpleTestCase):
    def test_valid(self):
        f = ReportPeriodForm({"period": "2025-1"})
        self.assertTrue(f.is_valid())
        self.assertEqual(f.cleaned_data["period"], "2025-1")

    def test_empty_ok(self):
        f = ReportPeriodForm({"period": ""})
        self.assertTrue(f.is_valid())
        self.assertEqual(f.cleaned_data["period"], "")

    def test_invalid(self):
        f = ReportPeriodForm({"period": "2025/Q1"})
        self.assertFalse(f.is_valid())
        self.assertIn("Формат периода", f.errors["period"][0])
