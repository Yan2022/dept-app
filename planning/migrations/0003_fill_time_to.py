from django.db import migrations
import datetime

def fill_time_to(apps, schema_editor):
    Schedule = apps.get_model('planning', 'Schedule')
    # Проставим time_to = time_from + 1 час там, где оно NULL
    for s in Schedule.objects.filter(time_to__isnull=True).iterator():
        base = datetime.datetime.combine(datetime.date(2000, 1, 1), s.time_from)
        s.time_to = (base + datetime.timedelta(hours=1)).time()
        s.save(update_fields=['time_to'])

class Migration(migrations.Migration):

    # ВАЖНО: зависим от 0002 (там поле time_to добавлено nullable)
    dependencies = [
        ('planning', '0002_alter_discipline_options_alter_group_options_and_more'),
    ]

    operations = [
        migrations.RunPython(fill_time_to, migrations.RunPython.noop),
    ]
