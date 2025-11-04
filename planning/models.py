from django.db import models

# Псевдо-display для дней недели (если у поля нет choices)
WEEKDAY_MAP = {
    1: "Пн", 2: "Вт", 3: "Ср", 4: "Чт", 5: "Пт", 6: "Сб"
}


class Teacher(models.Model):
    fio = models.CharField("ФИО", max_length=150, unique=True)
    degree = models.CharField("Степень/звание", max_length=50, blank=True)
    position = models.CharField("Должность", max_length=50, blank=True)
    email = models.EmailField("E-mail", blank=True)

    class Meta:
        verbose_name = "Преподаватель"
        verbose_name_plural = "Преподаватели"
        ordering = ["fio"]

    def __str__(self) -> str:
        return self.fio


class Discipline(models.Model):
    name = models.CharField("Наименование", max_length=150, unique=True)
    semester = models.PositiveSmallIntegerField("Семестр", default=1)
    hours_lect = models.PositiveSmallIntegerField("Часы лекций", default=0)
    hours_lab = models.PositiveSmallIntegerField("Часы лаб.", default=0)
    hours_prac = models.PositiveSmallIntegerField("Часы пр.", default=0)

    class Meta:
        verbose_name = "Дисциплина"
        verbose_name_plural = "Дисциплины"
        ordering = ["name"]

    def __str__(self) -> str:
        return self.name


class Group(models.Model):
    code = models.CharField("Группа", max_length=20, unique=True)

    class Meta:
        verbose_name = "Группа"
        verbose_name_plural = "Группы"
        ordering = ["code"]

    def __str__(self) -> str:
        return self.code


class LoadPlan(models.Model):
    teacher = models.ForeignKey(Teacher, on_delete=models.CASCADE, verbose_name="Преподаватель")
    discipline = models.ForeignKey(Discipline, on_delete=models.CASCADE, verbose_name="Дисциплина")
    group = models.ForeignKey(Group, on_delete=models.CASCADE, verbose_name="Группа")
    term = models.CharField("Период/Триместр", max_length=20, default="2025-1")
    hours_assigned = models.PositiveSmallIntegerField("Выделенные часы", default=0)

    class Meta:
        verbose_name = "Нагрузка"
        verbose_name_plural = "Нагрузка"
        ordering = ["term", "group", "discipline", "teacher"]
        constraints = [
            models.UniqueConstraint(
                fields=["teacher", "discipline", "group", "term"],
                name="uniq_loadplan_t_d_g_term",
            ),
        ]
        indexes = [
            models.Index(fields=["term"]),
            models.Index(fields=["group", "term"]),
            models.Index(fields=["teacher", "term"]),
        ]

    def __str__(self) -> str:
        return f"{self.term}: {self.group} — {self.discipline} ({self.teacher})"


class Schedule(models.Model):
    teacher = models.ForeignKey(Teacher, on_delete=models.CASCADE, verbose_name="Преподаватель")
    group = models.ForeignKey(Group, on_delete=models.CASCADE, verbose_name="Группа")
    discipline = models.ForeignKey(Discipline, on_delete=models.CASCADE, verbose_name="Дисциплина")

    # 1..6 (Пн..Сб). Если хочешь «красивый» get_weekday_display из коробки — можно добавить choices.
    weekday = models.IntegerField("День недели")
    time_from = models.TimeField("Время от")
    time_to = models.TimeField("Время до")
    room = models.CharField("Аудитория", max_length=50, blank=True, null=True)

    class Meta:
        verbose_name = "Пара"
        verbose_name_plural = "Расписание"
        ordering = ["weekday", "time_from", "group", "discipline", "teacher"]
        # Жёстко запрещаем дубли одного и того же слота
        constraints = [
            models.UniqueConstraint(
                fields=["teacher", "group", "discipline", "weekday", "time_from"],
                name="uniq_schedule_slot",
            ),
        ]
        indexes = [
            models.Index(fields=["weekday", "time_from"]),
            models.Index(fields=["group", "weekday"]),
            models.Index(fields=["teacher", "weekday"]),
        ]

    def __str__(self) -> str:
        return f"{self.get_weekday_display()} {self.time_from}-{self.time_to} {self.group} {self.discipline} {self.teacher}"

    def get_weekday_display(self) -> str:
        """Безопасный аналог стандартного get_<field>_display(), если нет choices."""
        try:
            return WEEKDAY_MAP.get(int(self.weekday), str(self.weekday))
        except Exception:
            return str(self.weekday)
