import django.core.validators
from django.db import migrations, models


class Migration(migrations.Migration):
    dependencies = [
        ("projects", "0004_installationbranding"),
    ]

    operations = [
        migrations.AddField(
            model_name="installationbranding",
            name="accent_color",
            field=models.CharField(
                default="#2457A7",
                max_length=7,
                validators=[
                    django.core.validators.RegexValidator(
                        r"\A#[0-9A-Fa-f]{6}\Z", "Use #RRGGBB."
                    )
                ],
            ),
        ),
    ]
