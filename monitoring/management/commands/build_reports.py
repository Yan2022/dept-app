from django.core.management.base import BaseCommand
from django.db import transaction
from django.db.models import Avg, Count
from monitoring.models import Grade, SurveyResponse, ReportAvg, ReportSatisfaction

class Command(BaseCommand):
    help = "Строит агрегаты ReportAvg и ReportSatisfaction по --period."

    def add_arguments(self, parser):
        parser.add_argument("--period", required=True)

    def handle(self, *args, **opts):
        period = opts["period"]
        with transaction.atomic():
            ReportAvg.objects.filter(period=period).delete()
            ReportSatisfaction.objects.filter(period=period).delete()

            for row in (Grade.objects.filter(period=period)
                        .values("discipline").annotate(avg=Avg("value"), n=Count("id"))):
                ReportAvg.objects.create(
                    discipline_id=row["discipline"], period=period,
                    avg_grade=round(row["avg"],2), n=row["n"]
                )

            for row in (SurveyResponse.objects.filter(period=period)
                        .values("discipline").annotate(idx=Avg("score"))):
                ReportSatisfaction.objects.create(
                    discipline_id=row["discipline"], period=period,
                    index_value=round(row["idx"],2)
                )
        self.stdout.write(self.style.SUCCESS(f"Агрегаты построены для периода {period}"))
