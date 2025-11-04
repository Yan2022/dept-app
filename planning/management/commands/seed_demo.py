from django.core.management.base import BaseCommand
from django.db import transaction
from planning.models import Teacher, Discipline, Group, LoadPlan, Schedule
from portal.models import News
from random import randint, choice, seed
from datetime import time
from django.utils import timezone

class Command(BaseCommand):
    help = "Наполняет демо-данными: преподаватели, дисциплины, группы, нагрузка, расписание. Опции: --reset, --with-news"

    def add_arguments(self, parser):
        parser.add_argument("--reset", action="store_true", help="Очистить существующие данные перед генерацией")
        parser.add_argument("--with-news", action="store_true", help="Также сгенерировать новости портала")

    def handle(self, *args, **options):
        do_reset = options.get("reset", False)
        with_news = options.get("with_news", False)

        seed(42)  # воспроизводимость

        with transaction.atomic():
            if do_reset:
                self.stdout.write(self.style.WARNING("Очистка данных..."))
                Schedule.objects.all().delete()
                LoadPlan.objects.all().delete()
                Group.objects.all().delete()
                Discipline.objects.all().delete()
                Teacher.objects.all().delete()
                News.objects.all().delete()

            # ---------- Преподаватели ----------
            teacher_fios = [f"Преподаватель {i}" for i in range(1, 11)]
            teachers = []
            for fio in teacher_fios:
                t, _ = Teacher.objects.get_or_create(
                    fio=fio,
                    defaults={
                        "degree": choice(["к.т.н.", "к.п.н.", "без степени", "к.э.н."]),
                        "position": choice(["доцент", "старший преподаватель", "ассистент", "преподаватель"]),
                        "email": ""
                    }
                )
                teachers.append(t)

            # ---------- Дисциплины ----------
            disc_names = [f"Дисциплина {i}" for i in range(1, 11)]
            discs = []
            for name in disc_names:
                d, _ = Discipline.objects.get_or_create(
                    name=name,
                    defaults={
                        "semester": randint(1, 8),
                        "hours_lect": randint(16, 32),
                        "hours_lab": randint(0, 32),
                        "hours_prac": randint(0, 32)
                    }
                )
                discs.append(d)

            # ---------- Группы ----------
            group_codes = ["И-101", "И-102", "Э-201", "Э-202", "Э-203"]
            groups = []
            for code in group_codes:
                g, _ = Group.objects.get_or_create(code=code)
                groups.append(g)

            # ---------- Нагрузка (LoadPlan) ----------
            term = "2025-1"
            target_lp_count = 30
            created_lp = 0
            attempts = 0
            existing_lp_keys = set(
                LoadPlan.objects.values_list("teacher_id", "discipline_id", "group_id", "term")
            )
            while created_lp < target_lp_count and attempts < target_lp_count * 10:
                attempts += 1
                t = choice(teachers)
                d = choice(discs)
                g = choice(groups)
                key = (t.id, d.id, g.id, term)
                if key in existing_lp_keys:
                    continue
                LoadPlan.objects.create(
                    teacher=t, discipline=d, group=g, term=term, hours_assigned=randint(16, 72)
                )
                existing_lp_keys.add(key)
                created_lp += 1

            # ---------- Расписание (Schedule) ----------
            # Жёсткая уникальность по (teacher, group, discipline, weekday, time_from)
            target_sched_count = 80
            created_sched = 0
            attempts = 0
            time_slots = [(h, m) for h in range(8, 19) for m in (0, 30)]

            while created_sched < target_sched_count and attempts < target_sched_count * 80:
                attempts += 1
                t = choice(teachers)
                d = choice(discs)
                g = choice(groups)
                w = randint(1, 6)
                h, m = choice(time_slots)
                tf = time(h, m)
                tt = time(h + 1 if h < 23 else 23, m)  # +1 час, грубо
                room = f"Ауд.{randint(101, 510)}"

                obj, created = Schedule.objects.get_or_create(
                    teacher=t,
                    group=g,
                    discipline=d,
                    weekday=w,
                    time_from=tf,
                    defaults={"time_to": tt, "room": room}
                )
                if created:
                    created_sched += 1

            # ---------- Новости (опционально) ----------
            if with_news:
                now = timezone.now()
                news_data = [
                    ("Запуск портала кафедры", "Доступны расписание и новости.", now),
                    ("Опубликованы отчёты", "Размещены агрегированные показатели качества.", now),
                    ("Изменение расписания", "Обновлены пары для групп И-101 и Э-201.", now),
                ]
                for title, body, dt in news_data:
                    News.objects.get_or_create(
                        title=title,
                        defaults={"body": body, "created_at": dt, "author": None}
                    )

            self.stdout.write(self.style.SUCCESS(
                f"Teachers: {Teacher.objects.count()}, Disciplines: {Discipline.objects.count()}, "
                f"Groups: {Group.objects.count()}, LoadPlan: {LoadPlan.objects.count()}, "
                f"Schedule: {Schedule.objects.count()}."
            ))
            if with_news:
                self.stdout.write(self.style.SUCCESS(f"News: {News.objects.count()}"))
            self.stdout.write(self.style.SUCCESS("Сид-данные готовы."))
