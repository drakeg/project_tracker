from django.db import migrations, models


class Migration(migrations.Migration):
    dependencies = [
        ("projects", "0005_installationbranding_accent_color"),
    ]

    operations = [
        migrations.AddField(
            model_name="installationbranding",
            name="logo_png",
            field=models.BinaryField(blank=True, default=bytes),
        ),
        migrations.AddField(
            model_name="installationbranding",
            name="favicon_png",
            field=models.BinaryField(blank=True, default=bytes),
        ),
    ]
