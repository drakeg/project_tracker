from django.db import migrations, models


class Migration(migrations.Migration):
    dependencies = [
        ("projects", "0003_developerapikey_last_used_at"),
    ]

    operations = [
        migrations.CreateModel(
            name="InstallationBranding",
            fields=[
                (
                    "id",
                    models.PositiveSmallIntegerField(
                        default=1, editable=False, primary_key=True, serialize=False
                    ),
                ),
                (
                    "product_name",
                    models.CharField(default="Project Tracker", max_length=100),
                ),
                (
                    "company_name",
                    models.CharField(blank=True, default="", max_length=100),
                ),
            ],
            options={
                "verbose_name_plural": "Installation branding",
                "constraints": [
                    models.CheckConstraint(
                        condition=models.Q(id=1), name="single_branding"
                    ),
                ],
            },
        ),
    ]
