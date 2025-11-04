# monitoring/models.py
from django.db import models

# ВАЖНО: импортируем все нужные модели из planning
from planning.models import Discipline, Group, Teacher


# ----- СЫРЬЁ (входные данные) -----

class Grade(models.Model):
    """Оценки студентов по дисциплинам"""
    discipline = models.ForeignKey(Discipline, on_delete=models.CASCADE)
    group = models.ForeignKey(Group, on_delete=models.CASCADE)
    teacher = models.ForeignKey(Teacher, on_delete=models.CASCADE)
    student_id = models.CharField(max_length=50)
    value = models.IntegerField()  # 2..5 (пример)
    date = models.DateField()
    period = models.CharField(max_length=20)  # например, "2025-1"

    class Meta:
        indexes = [
            models.Index(fields=["period", "discipline"]),
            models.Index(fields=["group", "discipline"]),
        ]

    def __str__(self):
        return f"{self.student_id} {self.discipline} {self.value}"


class SurveyResponse(models.Model):
    """Анкетирование удовлетворенности/качества по дисциплинам"""
    discipline = models.ForeignKey(Discipline, on_delete=models.CASCADE)
    group = models.ForeignKey(Group, on_delete=models.CASCADE)
    teacher = models.ForeignKey(Teacher, on_delete=models.CASCADE)
    question_code = models.CharField(max_length=30)  # например, Q1..Q5
    score = models.DecimalField(max_digits=4, decimal_places=2)  # 1.00..5.00
    date = models.DateField()
    period = models.CharField(max_length=20)

    class Meta:
        indexes = [
            models.Index(fields=["period", "discipline"]),
        ]

    def __str__(self):
        return f"{self.discipline} {self.question_code}={self.score}"


# ----- АГРЕГАТЫ (итоговые таблицы) -----

class ReportAvg(models.Model):
    discipline = models.ForeignKey(Discipline, on_delete=models.CASCADE)
    period = models.CharField(max_length=20)
    avg_grade = models.DecimalField(max_digits=4, decimal_places=2)
    n = models.IntegerField()

    class Meta:
        unique_together = ("discipline", "period")

    def __str__(self):
        return f"{self.discipline} {self.period} avg={self.avg_grade} (n={self.n})"


class ReportSatisfaction(models.Model):
    discipline = models.ForeignKey(Discipline, on_delete=models.CASCADE)
    period = models.CharField(max_length=20)
    index_value = models.DecimalField(max_digits=5, decimal_places=2)

    class Meta:
        unique_together = ("discipline", "period")

    def __str__(self):
        return f"{self.discipline} {self.period} idx={self.index_value}"
