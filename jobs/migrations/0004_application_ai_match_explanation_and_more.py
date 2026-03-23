from django.db import migrations, models


class Migration(migrations.Migration):

    dependencies = [
        ('jobs', '0003_alter_application_options_and_more'),
    ]

    operations = [
        migrations.AddField(
            model_name='application',
            name='ai_match_explanation',
            field=models.TextField(blank=True, help_text='Brief explanation from the AI agent about the match score.'),
        ),
        migrations.AlterField(
            model_name='application',
            name='match_score',
            field=models.FloatField(default=0.0, help_text='AI-calculated match percentage for this candidate against the job requirements.'),
        ),
    ]
