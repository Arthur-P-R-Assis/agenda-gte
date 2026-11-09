"""
Apoio ao formulário de Assessoramento: opções padrão (as mesmas do Google Forms
da equipe) e leitura das opções ativas cadastradas no painel administrativo.
"""
from .models import OpcaoAssessoramento

DEMANDAS_PADRAO = [
    "AD: Criar, desbloquear, mover computadores/Usuários",
    "Chromebook: Configuração / Devolução ou Retirada",
    "Computadores: Instalação / Manutenção / Reparo / Formatação  ou  Retirada",
    "Edserraon: Atualização do site e orientações aos setores para atualizar o drive",
    "Educação Conectada: Suporte técnico e orientações junto às escolas/Regularização/Instalação do medidor",
    "Elaboração de Laudo de Inservíveis",
    "Empréstimos, Preparação de equipamentos e Preenchimento do Termo",
    "GTEBot",
    "Impressoras e Pastas: Configuração,  Instalação e/ou Compatilhamento",
    "Instalação de programas",
    "Liberação de acesso específicos de segurança: Bco do Brasil e outros",
    "Notebook: Manutenção / Reparo / Devolução ou Retirada",
    "Organização de espaços e equipamentos tecnológicos",
    "Orientação ao servidor em utilizar algum Sistema/Aplicativo",
    "Plataforma de Planejamento WEB - lançamento de dados por período",
    "Projeto Fust: Vistoria presencial",
    "Rede Fibra / RUCKUS : Manutenção, configuração e monitoramento",
    "Scanner: Configuração ou Instalação",
    "Telefonia: Troca de Fonte / Cabos / Configuração",
    "Transferência de Equipamento",
    "Outras demandas (identifique qual na pergunta seguinte):",
]

ORIGENS_PADRAO = ["Remoto", "Presencial"]


def garantir_opcoes_padrao():
    """Cria as opções padrão na primeira vez em que cada lista está vazia."""
    for categoria, nomes in (
        (OpcaoAssessoramento.CATEGORIA_DEMANDA, DEMANDAS_PADRAO),
        (OpcaoAssessoramento.CATEGORIA_ORIGEM, ORIGENS_PADRAO),
    ):
        if OpcaoAssessoramento.objects.filter(categoria=categoria).exists():
            continue
        OpcaoAssessoramento.objects.bulk_create(
            [
                OpcaoAssessoramento(categoria=categoria, nome=nome, ordem=i)
                for i, nome in enumerate(nomes, start=1)
            ],
            ignore_conflicts=True,
        )


def nomes_ativos(categoria):
    """Nomes das opções ativas de uma categoria, na ordem definida no painel."""
    return list(
        OpcaoAssessoramento.objects.filter(categoria=categoria, ativo=True)
        .order_by("ordem", "nome")
        .values_list("nome", flat=True)
    )



import os
from django.conf import settings
from agenda.models import OpcaoAssessoramento

def carregar_escolas():
    """Carrega a lista de unidades de ensino / setores a partir do arquivo escolas.txt."""
    caminhos_possiveis = [
        os.path.join(settings.BASE_DIR, "escolas.txt"),
        os.path.join(settings.BASE_DIR, "agenda", "escolas.txt"),
        os.path.join(settings.BASE_DIR, "agenda", "static", "escolas.txt"),
    ]
    
    for caminho in caminhos_possiveis:
        if os.path.exists(caminho):
            with open(caminho, "r", encoding="utf-8") as f:
                return [linha.strip() for linha in f if linha.strip()]
    
    return []


def garantir_opcoes_padrao():
    """Garante a existência das opções padrão do formulário se a tabela estiver vazia."""
    if not OpcaoAssessoramento.objects.exists():
        origens_padrao = [
            "Telefone / WhatsApp",
            "Presencial",
            "Ofício / Chamado GLPI",
            "E-mail",
        ]
        demandas_padrao = [
            "Suporte Técnico / Manutenção",
            "Configuração de Equipamentos",
            "Treinamento / Orientação",
            "Instalação de Redes / Sistemas",
        ]

        for i, nome in enumerate(origens_padrao, 1):
            OpcaoAssessoramento.objects.create(
                categoria=OpcaoAssessoramento.CATEGORIA_ORIGEM,
                nome=nome,
                ordem=i
            )

        for i, nome in enumerate(demandas_padrao, 1):
            OpcaoAssessoramento.objects.create(
                categoria=OpcaoAssessoramento.CATEGORIA_DEMANDA,
                nome=nome,
                ordem=i
            )