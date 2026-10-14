from pathlib import Path
from django import forms
from django.conf import settings
from .models import Atividade
from funcionarios.models import Funcionario

from .models import TipoAtividade

class TipoAtividadeForm(forms.ModelForm):
    class Meta:
        model = TipoAtividade
        fields = ['nome', 'cor']
        widgets = {
            'nome': forms.TextInput(attrs={'class': 'form-control'}),
            'cor': forms.TextInput(attrs={'class': 'form-control form-control-color', 'type': 'color'}),
        }


def carregar_escolas():
    """Lê o arquivo escolas.txt na raiz do projeto e retorna a lista de opções."""
    caminho_txt = Path(settings.BASE_DIR) / "escolas.txt"
    choices = [("", "- Selecione a escola ou local -")]

    if caminho_txt.exists():
        with open(caminho_txt, "r", encoding="utf-8") as file:
            escolas = [line.strip() for line in file if line.strip()]
            for escola in escolas:
                choices.append((escola, escola))
    return choices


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
            "data_inicio": forms.DateInput(attrs={"type": "date", "class": "form-control"}),
            "data_fim": forms.DateInput(attrs={"type": "date", "class": "form-control"}),
            "descricao": forms.Textarea(attrs={"class": "form-control", "rows": 2}),
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)

        # Exclui quem for da Tecsystem da escolha de funcionários
        self.fields["funcionario"].queryset = Funcionario.objects.filter(
            ativo=True
        ).exclude(cargo__icontains="Tecsystem").order_by("nome")

        # Deixa a data de fim opcional
        self.fields["data_fim"].required = False

        # Carrega a lista de escolas dinâmica a partir do escolas.txt
        self.fields["local"].choices = carregar_escolas()