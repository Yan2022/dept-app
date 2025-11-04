from django.core.management.base import BaseCommand
from random import uniform, randint, seed as rndseed
from planning.models import Discipline
from monitoring.models import ReportAvg, ReportSatisfaction

class Command(BaseCommand):
    help = "Демо-наполнение отчётов мониторинга по дисциплинам на указанный период."

    def add_arguments(self, parser):
        parser.add_argument("--period", default="2025-1", help="Период вида YYYY-N (по умолчанию 2025-1)")
        parser.add_argument("--n-min", type=int, default=120, help="Мин. количество оценок N для средней")
        parser.add_argument("--n-max", type=int, default=400, help="Макс. количество оценок N для средней")

    def handle(self, *args, **opts):
        period = opts["period"]
        nmin = opts["n_min"]; nmax = opts["n_max"]

        rndseed(42)
        count_avg = 0
        count_sat = 0

        for d in Discipline.objects.order_by("name"):
            avg_grade = round(uniform(3.2, 4.9), 2)
            n = randint(nmin, nmax)
            ReportAvg.objects.update_or_create(
                period=period, discipline=d,
                defaults={"avg_grade": avg_grade, "n": n}
            )
            count_avg += 1

            index_value = round(uniform(3.0, 5.0), 2)
            ReportSatisfaction.objects.update_or_create(
                period=period, discipline=d,
                defaults={"index_value": index_value}
            )
            count_sat += 1

        self.stdout.write(self.style.SUCCESS(
            f"Сформировано для периода {period}: ReportAvg={count_avg}, ReportSatisfaction={count_sat}"
        ))
