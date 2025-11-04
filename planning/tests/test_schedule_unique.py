from django.test import TestCase
from django.db import IntegrityError, transaction

from planning.models import Teacher, Group, Discipline, Schedule

class ScheduleUniqueTests(TestCase):
    @classmethod
    def setUpTestData(cls):
        cls.t = Teacher.objects.create(fio="Иванов И.И.", degree="", position="", email="")
        cls.g = Group.objects.create(code="A-101")
        cls.d = Discipline.objects.create(name="Физика", semester=1, hours_lect=16, hours_lab=0, hours_prac=16)

    def test_unique_slot(self):
        # первый слот проходит
        Schedule.objects.create(
            teacher=self.t,
            group=self.g,
            discipline=self.d,
            weekday=1,
            time_from="09:00",
            time_to="10:00",
            room="101",
        )
        # второй с теми же ключами (teacher, group, discipline, weekday, time_from) должен упасть
        with self.assertRaises(IntegrityError):
            with transaction.atomic():
                Schedule.objects.create(
                    teacher=self.t,
                    group=self.g,
                    discipline=self.d,
                    weekday=1,
                    time_from="09:00",  # тот же ключ
                    time_to="10:00",
                    room="102",
                )
