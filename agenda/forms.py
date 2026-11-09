from functools import lru_cache
from pathlib import Path
from django import forms
from django.conf import settings
from django.db.models import Case, When, Value, IntegerField
from django.utils import timezone
from .assessoramento import garantir_opcoes_padrao, nomes_ativos
from .models import Atividade, OpcaoAssessoramento, RespostaAssessoramento, TipoAtividade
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


class AssessoramentoForm(forms.ModelForm):
    """Formulário de Assessoramento (mesmas perguntas do Google Forms da equipe)."""

    unidade = forms.ChoiceField(
        required=False,
        label="Unidade de Ensino / Outros Setores",
        widget=forms.Select(attrs={"class": "form-select"}),
    )
    origem = forms.ChoiceField(
        required=True,
        label="Origem do Chamado / Atendimento",
        widget=forms.Select(attrs={"class": "form-select"}),
    )
    demandas = forms.MultipleChoiceField(
        required=False,
        label="Descrição das Atividades / Demandas",
        widget=forms.CheckboxSelectMultiple(attrs={"class": "form-check-input"}),
    )

    class Meta:
        model = RespostaAssessoramento
        fields = ["unidade", "data", "origem", "demandas", "outro"]
        labels = {"data": "Data", "outro": "Outro:"}
        widgets = {
            "data": forms.DateInput(
                format="%Y-%m-%d",
                attrs={"type": "date", "class": "form-control"},
            ),
            "outro": forms.TextInput(
                attrs={"class": "form-control", "placeholder": "Outro (descreva)", "maxlength": 255}
            ),
        }

    @staticmethod
    def _com_valor_atual(nomes, atuais):
        """Mantém na lista valores já salvos que foram ocultados/removidos (edição de respostas antigas)."""
        extras = [v for v in atuais if v and v not in nomes]
        return list(nomes) + extras

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        garantir_opcoes_padrao()

        resposta = self.instance if self.instance.pk else None
        unidade_atual = [resposta.unidade] if resposta else []
        origem_atual = [resposta.origem] if resposta else []
        demandas_atuais = list(resposta.demandas or []) if resposta else []

        # Unidades: vêm do escolas.txt (primeira opção é o placeholder)
        escolas = [valor for valor, _ in carregar_escolas() if valor]
        escolas = self._com_valor_atual(escolas, unidade_atual)
        self.fields["unidade"].choices = [("", "Escolher")] + [(e, e) for e in escolas]

        origens = self._com_valor_atual(nomes_ativos(OpcaoAssessoramento.CATEGORIA_ORIGEM), origem_atual)
        self.fields["origem"].choices = [("", "Escolher")] + [(o, o) for o in origens]

        demandas = self._com_valor_atual(nomes_ativos(OpcaoAssessoramento.CATEGORIA_DEMANDA), demandas_atuais)
        self.fields["demandas"].choices = [(d, d) for d in demandas]
        self._ordem_demandas = {nome: i for i, nome in enumerate(demandas)}

        if not resposta and not self.is_bound:
            self.initial.setdefault("data", timezone.localdate())

    def clean_demandas(self):
        escolhidas = self.cleaned_data.get("demandas") or []
        # Mantém a mesma ordem em que as opções aparecem no formulário
        return sorted(escolhidas, key=lambda n: self._ordem_demandas.get(n, 9999))

    def clean_outro(self):
        return (self.cleaned_data.get("outro") or "").strip()

    def clean(self):
        dados = super().clean()
        if not dados.get("demandas") and not dados.get("outro"):
            self.add_error("demandas", "Selecione ao menos uma opção ou preencha o campo \"Outro\".")
        return dados
