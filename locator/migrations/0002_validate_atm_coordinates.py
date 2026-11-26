import django.core.validators
from django.db import migrations, models


class Migration(migrations.Migration):

    dependencies = [
        ("locator", "0001_initial"),
    ]

    operations = [
        migrations.AlterField(
            model_name="atm",
            name="latitude",
            field=models.FloatField(
                validators=[django.core.validators.MinValueValidator(-90), django.core.validators.MaxValueValidator(90)]
            ),
        ),
        migrations.AlterField(
            model_name="atm",
            name="longitude",
            field=models.FloatField(
                validators=[django.core.validators.MinValueValidator(-180), django.core.validators.MaxValueValidator(180)]
            ),
        ),
    ]
