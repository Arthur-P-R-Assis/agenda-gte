from functools import lru_cache
from pathlib import Path
from django import forms
from django.conf import settings
from django.db.models import Case, When, Value, IntegerField
from .models import Atividade, TipoAtividade
from funcionarios.models import Funcionario


class TipoAtividadeForm(forms.ModelForm):
    class Meta:
        model = TipoAtividade
        fields = ['nome', 'categoria', 'cor', 'cor_texto']
        widgets = {
            'nome': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Ex: Reunião, Abono'}),
            'categoria': forms.RadioSelect(),
            'cor': forms.TextInput(attrs={'class': 'form-control form-control-color', 'type': 'color'}),
            'cor_texto': forms.TextInput(attrs={'class': 'form-control form-control-color', 'type': 'color'}),
        }


@lru_cache(maxsize=1)
def _ler_escolas(caminho, mtime):
    """Lê o escolas.txt. O cache é invalidado quando o arquivo muda (mtime)."""
    choices = [("", "- Selecione a escola ou local -")]
    arquivo = Path(caminho)
    if arquivo.exists():
        with open(arquivo, "r", encoding="utf-8") as file:
            for line in file:
                escola = line.strip()
                if escola:
                    choices.append((escola, escola))
    return tuple(choices)


def carregar_escolas():
    """Retorna as opções de escolas do escolas.txt (raiz do projeto), com cache."""
    caminho = Path(settings.BASE_DIR) / "escolas.txt"
    try:
        mtime = caminho.stat().st_mtime
    except OSError:
        mtime = 0
    return list(_ler_escolas(str(caminho), mtime))


class AtividadeForm(forms.ModelForm):
    local = forms.ChoiceField(
        choices=[],
        required=False,
        widget=forms.Select(attrs={"class": "form-select"}),
        label="Local / Escola"
    )

    class Meta:
        model = Atividade
        fields = ["funcionario", "tipo", "data_inicio", "data_fim", "local", "descricao"]
        widgets = {
            "funcionario": forms.Select(attrs={"class": "form-select"}),
            "tipo": forms.Select(attrs={"class": "form-select"}),
            "data_inicio": forms.DateInput(
                format="%Y-%m-%d",
                attrs={"type": "date", "class": "form-control"}
            ),
            "data_fim": forms.DateInput(
                format="%Y-%m-%d",
                attrs={"type": "date", "class": "form-control"}
            ),
            "descricao": forms.Textarea(attrs={"class": "form-control", "rows": 2}),
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)

        # Exclui Tecsystem e coloca 'GTE' com prioridade de ordenação (0), seguido dos demais por ordem alfabética (1)
        self.fields["funcionario"].queryset = Funcionario.objects.filter(
            ativo=True
        ).exclude(cargo__icontains="Tecsystem").annotate(
            prioridade=Case(
                When(nome__iexact="GTE", then=Value(0)),
                default=Value(1),
                output_field=IntegerField(),
            )
        ).order_by("prioridade", "nome")

        # Deixa a data de fim opcional
        self.fields["data_fim"].required = False

        # Carrega a lista de escolas dinâmica a partir do escolas.txt (com cache)
        self.fields["local"].choices = carregar_escolas()