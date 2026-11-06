# Renomeie para o próximo número da sequência de migrations do app "agenda"
# (ex.: 0012_tipoatividade_categoria.py) e ajuste `dependencies` para apontar
# para a sua última migration.
from django.db import migrations, models


PALAVRAS_AFASTAMENTO = ("abono", "férias", "ferias", "tre")


def classificar_tipos_existentes(apps, schema_editor):
    """Preserva o comportamento atual: tipos com os nomes que antes eram
    tratados "na mão" viram AFASTAMENTO. Os demais continuam ATIVIDADE."""
    TipoAtividade = apps.get_model("agenda", "TipoAtividade")
    for tipo in TipoAtividade.objects.all():
        nome = tipo.nome.lower()
        if any(p in nome for p in PALAVRAS_AFASTAMENTO):
            tipo.categoria = "afastamento"
            tipo.save(update_fields=["categoria"])


class Migration(migrations.Migration):

    dependencies = [
        ("agenda", "0009_indices_desempenho"),  # <-- ajuste
    ]

    operations = [
        migrations.AddField(
            model_name="tipoatividade",
            name="categoria",
            field=models.CharField(
                choices=[("atividade", "Atividade"), ("afastamento", "Afastamento")],
                default="atividade",
                max_length=20,
                verbose_name="Categoria",
                help_text="Afastamentos (abono, férias, TRE, atestado...) não contam como tarefa e aparecem na situação da equipe com o nome do tipo.",
            ),
        ),
        migrations.RunPython(classificar_tipos_existentes, migrations.RunPython.noop),
    ]
