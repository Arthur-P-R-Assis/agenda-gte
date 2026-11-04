"""
Geração do relatório Excel da Agenda GTE.

Este módulo não conhece o ORM: recebe uma lista de dicionários simples
(ver `montar_linhas` na view) e devolve os bytes de um .xlsx.
Isso facilita testar e manter.

Dependência: openpyxl  (adicione `openpyxl` ao requirements.txt)
"""
import re
from collections import defaultdict
from datetime import timedelta
from io import BytesIO
from math import ceil

from openpyxl import Workbook
from openpyxl.chart import BarChart, Reference
from openpyxl.styles import Alignment, Border, Font, PatternFill, Side
from openpyxl.utils import get_column_letter
from openpyxl.worksheet.properties import PageSetupProperties

FONTE = "Arial"
AZUL = "1E3A8A"
CINZA_TEXTO = "6B7280"
CINZA_BORDA = "D1D5DB"
ZEBRA = "F9FAFB"
LABEL_GLOBAL = "Equipe (evento global)"

_lado = Side(style="thin", color=CINZA_BORDA)
BORDA = Border(left=_lado, right=_lado, top=_lado, bottom=_lado)


# --------------------------------------------------------------------------
# Utilidades
# --------------------------------------------------------------------------
def dias_uteis(inicio, fim):
    """Conta dias de segunda a sexta entre duas datas (inclusive)."""
    total = (fim - inicio).days + 1
    return sum(1 for i in range(total) if (inicio + timedelta(days=i)).weekday() < 5)


def _hex(cor, padrao):
    cor = (cor or "").lstrip("#")
    return cor.upper() if re.fullmatch(r"[0-9A-Fa-f]{6}", cor) else padrao


def _txt(valor):
    """Texto seguro: evita que um texto começando com '=' vire fórmula."""
    valor = "" if valor is None else str(valor)
    return " " + valor if valor[:1] in ("=", "+", "-", "@") else valor


def _fmt(d):
    return d.strftime("%d/%m/%Y")


def _fonte(**kw):
    kw.setdefault("name", FONTE)
    kw.setdefault("size", 10)
    return Font(**kw)


def _cabecalho(ws, linha, titulos):
    for i, titulo in enumerate(titulos, 1):
        c = ws.cell(row=linha, column=i, value=titulo)
        c.font = _fonte(bold=True, color="FFFFFF", size=10)
        c.fill = PatternFill("solid", fgColor=AZUL)
        c.alignment = Alignment(horizontal="center", vertical="center", wrap_text=True)
        c.border = BORDA
    ws.row_dimensions[linha].height = 26


def _secao(ws, linha, titulo, colunas=4):
    c = ws.cell(row=linha, column=1, value=titulo)
    c.font = _fonte(bold=True, size=11, color=AZUL)
    for col in range(1, colunas + 1):
        ws.cell(row=linha, column=col).border = Border(bottom=Side(style="medium", color=AZUL))


def _config_impressao(ws, titulo_linhas=None, paisagem=True):
    ws.page_setup.orientation = "landscape" if paisagem else "portrait"
    ws.page_setup.paperSize = ws.PAPERSIZE_A4
    ws.page_setup.fitToWidth = 1
    ws.page_setup.fitToHeight = 0
    ws.sheet_properties.pageSetUpPr = PageSetupProperties(fitToPage=True)
    ws.page_margins.left = ws.page_margins.right = 0.4
    ws.oddFooter.center.text = "Página &P de &N"
    ws.oddFooter.right.text = "Agenda GTE"
    if titulo_linhas:
        ws.print_title_rows = titulo_linhas


# --------------------------------------------------------------------------
# Aba 1 — Resumo
# --------------------------------------------------------------------------
def _aba_resumo(wb, linhas, ctx):
    ws = wb.active
    ws.title = "Resumo"
    ws.sheet_view.showGridLines = False
    for col, largura in zip("ABCD", (30, 16, 16, 16)):
        ws.column_dimensions[col].width = largura

    ws.merge_cells("A1:D1")
    ws["A1"] = "Relatório de Atividades"
    ws["A1"].font = _fonte(bold=True, size=18, color=AZUL)
    ws.row_dimensions[1].height = 30
    ws.merge_cells("A2:D2")
    ws["A2"] = f"Agenda GTE  •  {_fmt(ctx['inicio'])} a {_fmt(ctx['fim'])}"
    ws["A2"].font = _fonte(size=11, color=CINZA_TEXTO)

    def par(linha, rotulo, valor):
        a = ws.cell(row=linha, column=1, value=rotulo)
        a.font = _fonte(bold=True, color=CINZA_TEXTO)
        a.alignment = Alignment(vertical="top")
        ws.merge_cells(start_row=linha, start_column=2, end_row=linha, end_column=4)
        b = ws.cell(row=linha, column=2, value=valor)
        b.font = _fonte()
        b.alignment = Alignment(wrap_text=True, vertical="top", horizontal="left")
        if isinstance(valor, str):
            ws.row_dimensions[linha].height = max(15, 14 * ceil(len(valor) / 52))

    _secao(ws, 4, "Filtros aplicados")
    par(5, "Período", f"{_fmt(ctx['inicio'])} a {_fmt(ctx['fim'])}")
    par(6, "Tipos de atividade", ctx["tipos_txt"])
    par(7, "Servidores", ctx["servidores_txt"])
    par(8, "Abrangência", ctx["escopo_txt"])
    par(9, "Gerado em", ctx["gerado_em"].strftime("%d/%m/%Y às %H:%M"))
    par(10, "Gerado por", ctx["gerado_por"])

    # Indicadores — fórmulas apontam para a aba Detalhamento (respeitam os dados)
    n = len(linhas)
    ultima = n + 1
    _secao(ws, 12, "Indicadores gerais")
    # Valores calculados em Python (e não fórmulas) para aparecerem também no
    # Modo de Exibição Protegido do Excel e em pré-visualizações do celular.
    par(13, "Total de registros", n)
    par(14, "Total de dias (corridos)", sum(l["dias"] for l in linhas))
    par(15, "Total de dias úteis", sum(l["uteis"] for l in linhas))
    servidores = {l["servidor"] for l in linhas if l["servidor"]}
    par(16, "Servidores envolvidos", len(servidores))
    for r in range(13, 17):
        ws.cell(row=r, column=2).font = _fonte(bold=True, size=11)
        ws.cell(row=r, column=2).alignment = Alignment(horizontal="left")

    # Distribuição por tipo
    _secao(ws, 18, "Distribuição por tipo")
    _cabecalho(ws, 19, ["Tipo", "Registros", "Dias", "Dias úteis"])
    por_tipo = {}
    for l in linhas:
        t = por_tipo.setdefault(
            l["tipo"], {"reg": 0, "dias": 0, "uteis": 0, "cor": l["cor"], "cor_texto": l["cor_texto"]}
        )
        t["reg"] += 1
        t["dias"] += l["dias"]
        t["uteis"] += l["uteis"]

    linha = 20
    for nome, t in sorted(por_tipo.items(), key=lambda kv: (-kv[1]["dias"], kv[0])):
        c = ws.cell(row=linha, column=1, value=_txt(nome))
        c.fill = PatternFill("solid", fgColor=_hex(t["cor"], "E5E7EB"))
        c.font = _fonte(bold=True, color=_hex(t["cor_texto"], "111827"))
        c.border = BORDA
        for col, chave in ((2, "reg"), (3, "dias"), (4, "uteis")):
            v = ws.cell(row=linha, column=col, value=t[chave])
            v.font = _fonte()
            v.alignment = Alignment(horizontal="center")
            v.border = BORDA
        linha += 1

    if por_tipo:
        ws.cell(row=linha, column=1, value="Total").font = _fonte(bold=True)
        for col, chave in ((2, "reg"), (3, "dias"), (4, "uteis")):
            c = ws.cell(row=linha, column=col, value=sum(t[chave] for t in por_tipo.values()))
            c.font = _fonte(bold=True)
            c.alignment = Alignment(horizontal="center")
        for col in range(1, 5):
            ws.cell(row=linha, column=col).border = Border(top=Side(style="medium", color=AZUL))

    if len(por_tipo) >= 2:
        grafico = BarChart()
        grafico.type = "bar"
        grafico.title = "Dias por tipo de atividade"
        grafico.style = 10
        grafico.legend = None
        grafico.add_data(Reference(ws, min_col=3, min_row=19, max_row=linha - 1), titles_from_data=True)
        grafico.set_categories(Reference(ws, min_col=1, min_row=20, max_row=linha - 1))
        grafico.height = max(6, 1.1 * len(por_tipo) + 3)
        grafico.width = 17
        ws.add_chart(grafico, f"A{linha + 2}")
    if not por_tipo:
        ws.merge_cells(start_row=20, start_column=1, end_row=20, end_column=4)
        c = ws.cell(row=20, column=1, value="Nenhuma atividade encontrada para os filtros selecionados.")
        c.font = _fonte(italic=True, color=CINZA_TEXTO)

    _config_impressao(ws, paisagem=False)


# --------------------------------------------------------------------------
# Aba 2 — Detalhamento
# --------------------------------------------------------------------------
def _aba_detalhamento(wb, linhas):
    ws = wb.create_sheet("Detalhamento")
    titulos = [
        "Data início", "Data fim", "Dias no período", "Dias úteis",
        "Servidor", "Cargo", "Tipo", "Local / Escola", "Descrição",
    ]
    larguras = [13, 13, 12, 11, 30, 22, 24, 28, 55]
    for i, w in enumerate(larguras, 1):
        ws.column_dimensions[get_column_letter(i)].width = w
    _cabecalho(ws, 1, titulos)

    for idx, l in enumerate(linhas):
        r = idx + 2
        valores = [
            l["ini"], l["fim"], l["dias"], l["uteis"],
            _txt(l["servidor"] or LABEL_GLOBAL), _txt(l["cargo"]), _txt(l["tipo"]),
            _txt(l["local"]), _txt(l["descricao"]),
        ]
        for col, v in enumerate(valores, 1):
            c = ws.cell(row=r, column=col, value=v)
            c.font = _fonte()
            c.border = BORDA
            c.alignment = Alignment(
                vertical="center",
                horizontal="center" if col <= 4 else "left",
                wrap_text=col >= 5,
            )
            if idx % 2:
                c.fill = PatternFill("solid", fgColor=ZEBRA)
            if col <= 2:
                c.number_format = "DD/MM/YYYY"
        tipo = ws.cell(row=r, column=7)
        tipo.fill = PatternFill("solid", fgColor=_hex(l["cor"], "E5E7EB"))
        tipo.font = _fonte(bold=True, color=_hex(l["cor_texto"], "111827"))
        tipo.alignment = Alignment(horizontal="center", vertical="center", wrap_text=True)
        if not l["servidor"]:
            ws.cell(row=r, column=5).font = _fonte(italic=True, color=CINZA_TEXTO)

    n = len(linhas)
    if n:
        ultima = n + 1
        total = n + 3
        ws.cell(row=total, column=1, value="TOTAL (acompanha os filtros da tabela)").font = _fonte(bold=True)
        for col in (3, 4):
            letra = get_column_letter(col)
            c = ws.cell(row=total, column=col, value=f"=SUBTOTAL(109,{letra}2:{letra}{ultima})")
            c.font = _fonte(bold=True)
            c.alignment = Alignment(horizontal="center")
        c = ws.cell(row=total, column=5, value=f'=SUBTOTAL(103,E2:E{ultima})&" registro(s)"')
        c.font = _fonte(bold=True)
        for col in range(1, 10):
            ws.cell(row=total, column=col).border = Border(top=Side(style="medium", color=AZUL))
        ws.auto_filter.ref = f"A1:I{ultima}"
    else:
        ws.merge_cells("A2:I2")
        c = ws["A2"]
        c.value = "Nenhuma atividade encontrada para os filtros selecionados."
        c.font = _fonte(italic=True, color=CINZA_TEXTO)

    ws.freeze_panes = "A2"
    _config_impressao(ws, titulo_linhas="1:1")


# --------------------------------------------------------------------------
# Aba 3 — Por servidor (matriz servidor x tipo, em dias)
# --------------------------------------------------------------------------
def _aba_por_servidor(wb, linhas):
    individuais = [l for l in linhas if l["servidor"]]
    if not individuais:
        return
    ws = wb.create_sheet("Por servidor")
    tipos = sorted({l["tipo"] for l in individuais})
    cores = {l["tipo"]: (l["cor"], l["cor_texto"]) for l in individuais}

    matriz = defaultdict(lambda: defaultdict(int))
    cargos = {}
    for l in individuais:
        matriz[l["servidor"]][l["tipo"]] += l["dias"]
        cargos[l["servidor"]] = l["cargo"]

    titulos = ["Servidor", "Cargo"] + tipos + ["Total de dias"]
    ws.column_dimensions["A"].width = 32
    ws.column_dimensions["B"].width = 22
    for i in range(3, len(titulos) + 1):
        ws.column_dimensions[get_column_letter(i)].width = 16
    _cabecalho(ws, 1, titulos)
    for j, t in enumerate(tipos, 3):
        cor, cor_texto = cores[t]
        c = ws.cell(row=1, column=j)
        c.fill = PatternFill("solid", fgColor=_hex(cor, "E5E7EB"))
        c.font = _fonte(bold=True, color=_hex(cor_texto, "111827"))

    col_total = len(titulos)
    for idx, nome in enumerate(sorted(matriz), 0):
        r = idx + 2
        ws.cell(row=r, column=1, value=_txt(nome)).font = _fonte(bold=True)
        ws.cell(row=r, column=2, value=_txt(cargos.get(nome))).font = _fonte(color=CINZA_TEXTO)
        for j, t in enumerate(tipos, 3):
            c = ws.cell(row=r, column=j, value=matriz[nome].get(t, 0))
            c.number_format = '0;-0;"–"'
            c.alignment = Alignment(horizontal="center")
            c.font = _fonte()
        c = ws.cell(row=r, column=col_total, value=sum(matriz[nome].values()))
        c.font = _fonte(bold=True)
        c.alignment = Alignment(horizontal="center")
        for col in range(1, col_total + 1):
            cel = ws.cell(row=r, column=col)
            cel.border = BORDA
            if idx % 2:
                cel.fill = PatternFill("solid", fgColor=ZEBRA)

    ultima = len(matriz) + 1
    total = ultima + 1
    ws.cell(row=total, column=1, value="Total").font = _fonte(bold=True)
    for col in range(3, col_total + 1):
        if col == col_total:
            soma = sum(sum(m.values()) for m in matriz.values())
        else:
            soma = sum(m.get(tipos[col - 3], 0) for m in matriz.values())
        c = ws.cell(row=total, column=col, value=soma)
        c.font = _fonte(bold=True)
        c.alignment = Alignment(horizontal="center")
    for col in range(1, col_total + 1):
        ws.cell(row=total, column=col).border = Border(top=Side(style="medium", color=AZUL))

    nota = ws.cell(row=total + 2, column=1, value="Valores em dias corridos dentro do período filtrado. Eventos globais não entram nesta aba.")
    nota.font = _fonte(italic=True, color=CINZA_TEXTO, size=9)

    ws.freeze_panes = "C2"
    _config_impressao(ws, titulo_linhas="1:1")


# --------------------------------------------------------------------------
# API pública
# --------------------------------------------------------------------------
def gerar_xlsx(linhas, ctx):
    """
    linhas: lista de dicts com as chaves
        ini, fim (date), dias, uteis (int), servidor (str|None), cargo,
        tipo, cor, cor_texto, local, descricao
    ctx: inicio, fim (date), tipos_txt, servidores_txt, escopo_txt,
         gerado_em (datetime), gerado_por (str)
    Retorna bytes do arquivo .xlsx.
    """
    wb = Workbook()
    _aba_resumo(wb, linhas, ctx)
    _aba_detalhamento(wb, linhas)
    _aba_por_servidor(wb, linhas)
    wb.calculation.fullCalcOnLoad = True
    wb.properties.title = "Relatório de Atividades - Agenda GTE"
    wb.properties.creator = "Agenda GTE"
    buf = BytesIO()
    wb.save(buf)
    return buf.getvalue()