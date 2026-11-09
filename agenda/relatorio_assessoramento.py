"""Planilha Excel das respostas de Assessoramento, no mesmo formato da planilha do Google Forms."""
from io import BytesIO

from django.utils import timezone
from openpyxl import Workbook
from openpyxl.styles import Alignment, Font, PatternFill
from openpyxl.utils import get_column_letter

CABECALHO = [
    "Carimbo de data/hora",
    "Unidade de Ensino/ Outros Setores",
    "Data",
    "Origem do Chamado/ Atendimento",
    "Descrição das Atividades/Demandas",
]
LARGURAS = [22, 46, 13, 32, 110]

COR_CABECALHO = "5B3A8E"   # roxo do cabeçalho
COR_ZEBRA = "F3F3F3"       # linhas alternadas


def gerar_xlsx_assessoramento(respostas):
    wb = Workbook()
    ws = wb.active
    ws.title = "Respostas ao formulário 1"
    ws.sheet_view.showGridLines = False

    fonte = Font(name="Arial", size=10, color="000000")
    fonte_cab = Font(name="Arial", size=10, bold=True, color="FFFFFF")
    fundo_cab = PatternFill("solid", fgColor=COR_CABECALHO)
    fundo_zebra = PatternFill("solid", fgColor=COR_ZEBRA)

    ws.append(CABECALHO)
    for col in range(1, len(CABECALHO) + 1):
        c = ws.cell(row=1, column=col)
        c.font = fonte_cab
        c.fill = fundo_cab
        c.alignment = Alignment(horizontal="left", vertical="center")
        ws.column_dimensions[get_column_letter(col)].width = LARGURAS[col - 1]
    ws.row_dimensions[1].height = 24

    linha = 1
    for r in respostas:
        linha += 1
        carimbo = timezone.localtime(r.criado_em).replace(tzinfo=None, microsecond=0)
        ws.append([carimbo, r.unidade, r.data, r.origem, r.descricao_texto])

        for col in range(1, 6):
            c = ws.cell(row=linha, column=col)
            c.font = fonte
            if linha % 2 == 1:  # linhas 3, 5, 7... recebem o cinza claro
                c.fill = fundo_zebra
            c.alignment = Alignment(
                horizontal="right" if col == 1 else "left",
                vertical="center",
                wrap_text=(col in (2, 5)),
            )
        ws.cell(row=linha, column=1).number_format = "m/d/yyyy hh:mm:ss"
        ws.cell(row=linha, column=3).number_format = "dd/mm/yyyy"

    ws.freeze_panes = "A2"
    ws.auto_filter.ref = f"A1:{get_column_letter(len(CABECALHO))}{max(linha, 2)}"

    buffer = BytesIO()
    wb.save(buffer)
    return buffer.getvalue()
