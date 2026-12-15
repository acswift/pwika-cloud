"""Move "cache active" to URL & Settings and delete the Control model."""

from django.db import migrations, models


def copy_from_control(apps, schema_editor):
    """Keep each site's cache setting.

    cached_h is the value that was really in use: the visible field only
    counted after a password was typed into the admin.
    """
    control = apps.get_model("svija", "Control").objects.first()
    if control is not None:
        apps.get_model("svija", "Settings").objects.update(cached=control.cached_h)


class Migration(migrations.Migration):
    dependencies = [
        ("svija", "0331_alter_control_mail_srv"),
    ]

    operations = [
        migrations.AddField(
            model_name="settings",
            name="cached",
            field=models.BooleanField(
                default=False, help_text="descCached", verbose_name="cache active"
            ),
        ),
        migrations.RunPython(copy_from_control, migrations.RunPython.noop),
        migrations.DeleteModel(name="Control"),
    ]
