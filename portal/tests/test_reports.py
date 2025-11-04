from django.test import TestCase, Client
from django.urls import reverse
from django.conf import settings
import os

from monitoring.models import ReportAvg, ReportSatisfaction
from planning.models import Discipline

class ReportsPageTests(TestCase):
    @classmethod
    def setUpTestData(cls):
        # дисциплины
        d1 = Discipline.objects.create(name="Математика", semester=1, hours_lect=16, hours_lab=0, hours_prac=16)
        d2 = Discipline.objects.create(name="Информатика", semester=1, hours_lect=16, hours_lab=16, hours_prac=0)
        # данные мониторинга за 2025-1
        ReportAvg.objects.create(period="2025-1", discipline=d1, avg_grade=4.2, n=30)
        ReportAvg.objects.create(period="2025-1", discipline=d2, avg_grade=4.6, n=28)
        ReportSatisfaction.objects.create(period="2025-1", discipline=d1, index_value=78)
        ReportSatisfaction.objects.create(period="2025-1", discipline=d2, index_value=85)

    def setUp(self):
        self.c = Client()

    def test_reports_page_ok(self):
        url = reverse("portal:reports")
        resp = self.c.get(url, {"period": "2025-1"})
        self.assertEqual(resp.status_code, 200)
        self.assertContains(resp, "Отчёты за период")
        self.assertContains(resp, "Математика")
        self.assertContains(resp, "Информатика")

    def test_reports_page_period_validation(self):
        # неверный формат периода -> форма покажет ошибку, но страница 200
        url = reverse("portal:reports")
        resp = self.c.get(url, {"period": "2025/Q1"})
        self.assertEqual(resp.status_code, 200)
        # либо отображается последняя доступная выборка, либо пусто — главное, что не 500
        self.assertIn("form", resp.context)
        form = resp.context["form"]
        self.assertFalse(form.is_valid())

    def test_export_avg_csv(self):
        url = reverse("portal:export_report_avg_csv")
        resp = self.c.get(url, {"period": "2025-1"})
        self.assertEqual(resp.status_code, 200)
        self.assertTrue(resp["Content-Type"].startswith("text/csv"))
        self.assertIn("attachment; filename=", resp["Content-Disposition"])
        self.assertIn("Математика", resp.content.decode("utf-8"))

    def test_export_combined_xlsx(self):
        url = reverse("portal:export_reports_combined_xlsx")
        resp = self.c.get(url, {"period": "2025-1"})
        self.assertEqual(resp.status_code, 200)
        self.assertEqual(
            resp["Content-Type"],
            "application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
        )
        self.assertIn("attachment; filename=", resp["Content-Disposition"])
        # бинарный ответ — без further asserts

    def test_export_pdf_if_available(self):
        # PDF проверяем, только если есть wkhtmltopdf
        wk = getattr(settings, "WKHTMLTOPDF_CMD", "")
        if not wk or not os.path.exists(wk):
            self.skipTest("WKHTMLTOPDF_CMD отсутствует или недоступен")
        url = reverse("portal:export_reports_pdf")
        resp = self.c.get(url, {"period": "2025-1"})
        self.assertEqual(resp.status_code, 200)
        self.assertIn("application/pdf", resp["Content-Type"])
