from django.db import migrations, models
import django.db.models.deletion


class Migration(migrations.Migration):

    dependencies = [
        ('academic', '0004_groupe'),
        ('users', '0002_alter_customuser_id_alter_etudiant_id_and_more'),
    ]

    operations = [
        migrations.AddField(
            model_name='etudiant',
            name='groupe',
            field=models.ForeignKey(
                blank=True, null=True,
                on_delete=django.db.models.deletion.SET_NULL,
                related_name='etudiants',
                to='academic.groupe',
            ),
        ),
    ]
