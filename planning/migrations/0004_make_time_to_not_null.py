from django.db import migrations, models

class Migration(migrations.Migration):

    dependencies = [
        ('planning', '0003_fill_time_to'),
    ]

    operations = [
        migrations.AlterField(
            model_name='schedule',
            name='time_to',
            field=models.TimeField(verbose_name='Время до'),
        ),
    ]
