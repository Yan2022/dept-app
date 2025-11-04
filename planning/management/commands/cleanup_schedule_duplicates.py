from django.core.management.base import BaseCommand
from django.db.models import Count, Min
from planning.models import Schedule

class Command(BaseCommand):
    help = "Удаляет дубли расписания по ключу (teacher, group, discipline, weekday, time_from), оставляя запись с минимальным id."

    def handle(self, *args, **opts):
        groups = (Schedule.objects
                  .values("teacher_id", "group_id", "discipline_id", "weekday", "time_from")
                  .annotate(n=Count("id"), keep=Min("id"))
                  .filter(n__gt=1))

        keep_map = {
            (g["teacher_id"], g["group_id"], g["discipline_id"], g["weekday"], str(g["time_from"])): g["keep"]
            for g in groups
        }

        to_delete = []
        qs = Schedule.objects.all().only("id", "teacher_id", "group_id", "discipline_id", "weekday", "time_from")
        for s in qs:
            key = (s.teacher_id, s.group_id, s.discipline_id, s.weekday, str(s.time_from))
            keep_id = keep_map.get(key)
            if keep_id and s.id != keep_id:
                to_delete.append(s.id)

        if to_delete:
            Schedule.objects.filter(id__in=to_delete).delete()
            self.stdout.write(self.style.SUCCESS(f"Удалено дублей: {len(to_delete)}"))
        else:
            self.stdout.write("Дубликатов не найдено.")
