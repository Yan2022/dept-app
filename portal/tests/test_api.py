from django.test import TestCase, Client
from django.urls import reverse

from monitoring.models import ReportAvg, ReportSatisfaction
from planning.models import Discipline

class ReportsApiTests(TestCase):
    @classmethod
    def setUpTestData(cls):
        d = Discipline.objects.create(name="Алгебра", semester=1, hours_lect=16, hours_lab=0, hours_prac=16)
        ReportAvg.objects.create(period="2025-1", discipline=d, avg_grade=4.4, n=25)
        ReportSatisfaction.objects.create(period="2025-1", discipline=d, index_value=81)

    def setUp(self):
        self.c = Client()

    def test_api_report_avg(self):
        url = reverse("portal:api_report_avg")
        resp = self.c.get(url, {"period": "2025-1"})
        self.assertEqual(resp.status_code, 200)
        data = resp.json()
        self.assertIsInstance(data, list)
        self.assertGreaterEqual(len(data), 1)
        self.assertIn("discipline", data[0])
        self.assertIn("avg_grade", data[0])
        self.assertIn("n", data[0])

    def test_api_report_satisfaction(self):
        url = reverse("portal:api_report_satisfaction")
        resp = self.c.get(url, {"period": "2025-1"})
        self.assertEqual(resp.status_code, 200)
        data = resp.json()
        self.assertIsInstance(data, list)
        self.assertGreaterEqual(len(data), 1)
        self.assertIn("discipline", data[0])
        self.assertIn("index_value", data[0])
