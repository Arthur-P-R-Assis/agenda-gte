from django.db import migrations, models


class Migration(migrations.Migration):

    dependencies = [
        ("agenda", "0008_alter_reservasala_solicitante"),
    ]

    operations = [
        migrations.AlterField(
            model_name="logsistema",
            name="data_hora",
            field=models.DateTimeField(
                auto_now_add=True, db_index=True, verbose_name="Data/Hora"
            ),
        ),
        migrations.AddIndex(
            model_name="atividade",
            index=models.Index(
                fields=["data_inicio", "data_fim"], name="atividade_periodo_idx"
            ),
        ),
    ]
