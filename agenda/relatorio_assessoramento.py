"""Planilha Excel das respostas de Assessoramento: painel anual, listagem e abas mensais.

Abas geradas
    1. "Ano Todo"        painel do ano: indicadores, tabelas e gráficos
    2. "Listagem Anual"  todas as respostas do ano, com cabeçalho fixo e filtro
    3. "Janeiro" ... "Dezembro"  indicadores, resumos, gráfico e registros de cada mês

Todos os números são gravados como valores (e não fórmulas) de propósito: o arquivo é um
relatório gerado pelo servidor e precisa abrir correto mesmo em "Modo Protegido" do Excel
e em visualizadores (celular, e-mail, navegador), que não recalculam fórmulas.
"""
from io import BytesIO
from math import ceil

from django.utils import timezone
from openpyxl import Workbook
from openpyxl.chart import BarChart, DoughnutChart, Reference
from openpyxl.chart.label import DataLabelList
from openpyxl.chart.layout import Layout, ManualLayout
from openpyxl.chart.series import DataPoint, SeriesLabel
from openpyxl.chart.shapes import GraphicalProperties
from openpyxl.chart.text import RichText, Text
from openpyxl.chart.title import Title
from openpyxl.drawing.line import LineProperties
from openpyxl.drawing.text import (
    CharacterProperties, Font as FonteDesenho, Paragraph, ParagraphProperties, RegularTextRun,
)
from openpyxl.styles import Alignment, Border, Font, PatternFill, Side
from openpyxl.utils import get_column_letter
from openpyxl.worksheet.hyperlink import Hyperlink
from openpyxl.worksheet.properties import PageSetupProperties

MESES_NOMES = [
    "Janeiro", "Fevereiro", "Março", "Abril", "Maio", "Junho",
    "Julho", "Agosto", "Setembro", "Outubro", "Novembro", "Dezembro"
]

CABECALHO = [
    "Carimbo de data/hora",
    "Unidade de Ensino/ Outros Setores",
    "Data",
    "Origem do Chamado/ Atendimento",
    "Descrição das Atividades/Demandas",
]

# Larguras das colunas da listagem (também usadas nas abas mensais)
LARGURAS_LISTA = [20, 42, 13, 30, 70]

NOME_PAINEL = "Ano Todo"
NOME_LISTAGEM = "Listagem Anual"

ROTULO_SEM_ORIGEM = "Outros / Não informado"
ROTULO_SEM_UNIDADE = "Não informada"

# Itens que NÃO são demandas e por isso ficam fora das contagens/gráficos de demanda
# (ex.: "Atribuído a: Fulano"). Compara o início do texto, sem diferenciar maiúsculas.
# Para contar tudo, deixe a tupla vazia: ().
# Obs.: um item igual à própria origem do atendimento (ex.: "Visita a escola") também é
# ignorado nas demandas, pois já aparece no resumo por Tipo / Origem.
DEMANDAS_IGNORAR_PREFIXOS = ("Atribuído a:",)

TOP_GRAFICO = 10  # nº máximo de barras nos gráficos de ranking

# Paleta (roxo institucional)
COR_ESCURA = "1E1B4B"
COR_CABECALHO = "4C1D95"
COR_SUB_CAB = "5B21B6"
COR_DESTAQUE = "6D28D9"
COR_CLARA = "DDD6FE"
COR_SUAVE = "F5F3FF"
COR_ZEBRA = "F9FAFB"
COR_LINHA = "E5E7EB"
COR_TEXTO = "111827"
COR_MUTED = "6B7280"
COR_TOTAL = "FEF3C7"
COR_TOTAL_TXT = "92400E"
PALETA_ROSCA = ["4C1D95", "7C3AED", "A78BFA", "C4B5FD", "F59E0B", "9CA3AF", "DDD6FE", "6D28D9"]

PT_POR_CM = 28.3465


# ---------------------------------------------------------------------------
# Utilitários de estilo e texto
# ---------------------------------------------------------------------------
def _f(tam=10, negrito=False, cor=COR_TEXTO, italico=False, sublinhado=None):
    return Font(name="Calibri", size=tam, bold=negrito, italic=italico, color=cor, underline=sublinhado)


def _fundo(cor):
    return PatternFill("solid", fgColor=cor)


def _lado(estilo="thin", cor=COR_LINHA):
    return Side(style=estilo, color=cor)


BORDA_LINHA = Border(bottom=_lado())
BORDA_TOTAL = Border(top=_lado("thin", "D97706"), bottom=_lado("double", "D97706"))


def _normalizar_quebras(texto):
    """Padroniza quebras de linha para \\n evitando artefatos (_x000D_) no Excel."""
    if texto is None:
        return ""
    return str(texto).replace("\r\n", "\n").replace("\r", "\n").strip()


def _descricao_formatada(r):
    """Monta a descrição preservando cada demanda e todos os parágrafos/linhas em branco de 'outro'."""
    demandas = [
        _normalizar_quebras(d)
        for d in (r.demandas or [])
        if d and str(d).strip()
    ]
    outro = _normalizar_quebras(getattr(r, "outro", ""))

    if demandas or outro:
        if outro:
            demandas = [
                d for d in demandas
                if not d.casefold().startswith("outras demandas")
            ]
        blocos = []
        if demandas:
            blocos.append("\n".join(demandas))
        if outro:
            blocos.append(outro)
        return "\n\n".join(blocos)

    return _normalizar_quebras(getattr(r, "descricao_texto", ""))


def _altura_texto(texto, largura_col, minimo=22):
    """Estima a altura (pt) de uma linha com texto quebrado, para os gráficos não colidirem."""
    texto = _normalizar_quebras(texto)
    por_linha = max(int(largura_col * 1.05), 1)
    linhas = sum(max(1, ceil(len(p) / por_linha)) for p in texto.split("\n"))
    return max(minimo, linhas * 14.5 + 10)


def _linha_fim_grafico(ws, lin_ini, altura_cm):
    """Última linha coberta por um gráfico ancorado em lin_ini com a altura dada."""
    alvo, soma, lin = altura_cm * PT_POR_CM, 0.0, lin_ini
    while True:
        soma += ws.row_dimensions[lin].height or 15
        if soma >= alvo:
            return lin
        lin += 1


def _soma_alturas(ws, lin_ini, lin_fim):
    return sum(ws.row_dimensions[r].height or 15 for r in range(lin_ini, lin_fim + 1))


def _rotulo(valor, padrao):
    texto = str(valor).strip() if valor else ""
    return texto or padrao


def _contar(rotulos):
    """Conta rótulos sem diferenciar maiúsculas; devolve [(rótulo, qtd)] do maior p/ o menor."""
    contagem, nomes = {}, {}
    for rot in rotulos:
        chave = rot.casefold()
        nomes.setdefault(chave, rot)
        contagem[chave] = contagem.get(chave, 0) + 1
    return sorted(((nomes[k], v) for k, v in contagem.items()), key=lambda x: (-x[1], x[0].casefold()))


def _demandas_da_resposta(r):
    itens = list(r.demandas or [])
    if r.outro:
        itens.append(_normalizar_quebras(r.outro))
    origem = _rotulo(r.origem, "").casefold()
    prefixos = tuple(p.casefold() for p in DEMANDAS_IGNORAR_PREFIXOS)
    saida = []
    for item in itens:
        texto = _normalizar_quebras(item)
        chave = texto.casefold()
        if not texto or (prefixos and chave.startswith(prefixos)) or (origem and chave == origem):
            continue
        saida.append(texto)
    return saida


def _carimbo(r):
    return timezone.localtime(r.criado_em).replace(tzinfo=None, microsecond=0) if r.criado_em else r.data


# ---------------------------------------------------------------------------
# Blocos de layout
# ---------------------------------------------------------------------------
def _banner(ws, titulo, subtitulo, ate_col):
    ws.row_dimensions[1].height = 38
    ws.row_dimensions[2].height = 22
    ws.row_dimensions[3].height = 10
    for col in range(1, ate_col + 1):
        ws.cell(row=1, column=col).fill = _fundo(COR_CABECALHO)
        ws.cell(row=2, column=col).fill = _fundo(COR_CABECALHO)
    c = ws.cell(row=1, column=1, value=titulo)
    c.font = _f(18, True, "FFFFFF")
    c.alignment = Alignment(vertical="center", indent=1)
    c = ws.cell(row=2, column=1, value=subtitulo)
    c.font = _f(10, False, COR_CLARA)
    c.alignment = Alignment(vertical="center", indent=1)


def _link_painel(ws, coord):
    c = ws[coord]
    c.value = "← Painel anual"
    c.hyperlink = Hyperlink(ref=coord, location=f"'{NOME_PAINEL}'!A1", display="← Painel anual")
    c.font = _f(10, True, "FFFFFF", sublinhado="single")
    c.alignment = Alignment(horizontal="right", vertical="center", indent=1)


def _secao(ws, lin, col_ini, col_fim, texto):
    for col in range(col_ini, col_fim + 1):
        ws.cell(row=lin, column=col).border = Border(bottom=_lado("medium", COR_SUB_CAB))
    c = ws.cell(row=lin, column=col_ini, value=texto)
    c.font = _f(12, True, COR_ESCURA)
    c.alignment = Alignment(vertical="center")
    ws.row_dimensions[lin].height = 26


def _cartao(ws, lin_rot, lin_val_ini, lin_val_fim, col_ini, col_fim, rotulo, valor,
            tam=20, formato=None, separador=False, quebra=False):
    """Cartão de indicador: rótulo pequeno em cima, valor grande embaixo."""
    lados = dict(top=_lado("thick", COR_DESTAQUE))
    lados_val = {}
    if separador:
        lados.update(left=_lado("thick", "FFFFFF"), right=_lado("thick", "FFFFFF"))
        lados_val.update(left=_lado("thick", "FFFFFF"), right=_lado("thick", "FFFFFF"))
    rot = ws.cell(row=lin_rot, column=col_ini, value=rotulo.upper())
    rot.font = _f(9, True, COR_MUTED)
    rot.fill = _fundo(COR_SUAVE)
    rot.alignment = Alignment(horizontal="center", vertical="center")
    rot.border = Border(**lados)
    val = ws.cell(row=lin_val_ini, column=col_ini, value=valor)
    val.font = _f(tam, True, COR_CABECALHO)
    val.fill = _fundo(COR_SUAVE)
    val.alignment = Alignment(horizontal="center", vertical="center", wrap_text=quebra)
    val.border = Border(**lados_val)
    if formato:
        val.number_format = formato
    if col_fim > col_ini:
        ws.merge_cells(start_row=lin_rot, start_column=col_ini, end_row=lin_rot, end_column=col_fim)
    if col_fim > col_ini or lin_val_fim > lin_val_ini:
        ws.merge_cells(start_row=lin_val_ini, start_column=col_ini, end_row=lin_val_fim, end_column=col_fim)


def _tabela(ws, lin, titulo, cab, itens, larg_label, total_ref, rotulo_total=None,
            pct_total=False, links=None):
    """Tabela de ranking nas colunas A:D -> [#, rótulo, quantidade, %]. Devolve o layout usado."""
    _secao(ws, lin, 1, 4, titulo)
    hdr = lin + 1
    ws.row_dimensions[hdr].height = 24
    for col, texto in enumerate(("#", cab[0], cab[1], cab[2]), start=1):
        c = ws.cell(row=hdr, column=col, value=texto)
        c.font = _f(10, True, "FFFFFF")
        c.fill = _fundo(COR_SUB_CAB)
        c.alignment = Alignment(horizontal="left" if col == 2 else "center", vertical="center",
                                indent=1 if col == 2 else 0, wrap_text=True)

    linha = hdr
    for i, (rot, qtd) in enumerate(itens, start=1):
        linha += 1
        ws.row_dimensions[linha].height = _altura_texto(rot, larg_label)
        zebra = _fundo(COR_ZEBRA) if i % 2 == 0 else None
        pct = (qtd / total_ref) if total_ref else 0
        for col, valor in enumerate((i, rot, qtd, pct), start=1):
            c = ws.cell(row=linha, column=col, value=valor)
            c.border = BORDA_LINHA
            if zebra:
                c.fill = zebra
            c.font = _f(10, negrito=(col == 3), cor=COR_MUTED if (col in (3, 4) and not qtd) else COR_TEXTO)
            c.alignment = Alignment(
                horizontal="left" if col == 2 else "center", vertical="center",
                wrap_text=(col == 2), indent=1 if col == 2 else 0)
        ws.cell(row=linha, column=4).number_format = "0.0%"
        if links and rot in links:
            c = ws.cell(row=linha, column=2)
            c.hyperlink = Hyperlink(ref=c.coordinate, location=f"'{links[rot]}'!A1", display=rot)
            c.font = _f(10, False, COR_DESTAQUE, sublinhado="single")

    fim_itens = linha
    if rotulo_total:
        linha += 1
        ws.row_dimensions[linha].height = 26
        total = sum(q for _, q in itens)
        valores = (None, rotulo_total, total, (total / total_ref if (pct_total and total_ref) else None))
        for col, valor in enumerate(valores, start=1):
            c = ws.cell(row=linha, column=col, value=valor)
            c.font = _f(11, True, COR_TOTAL_TXT)
            c.fill = _fundo(COR_TOTAL)
            c.border = BORDA_TOTAL
            c.alignment = Alignment(horizontal="left" if col == 2 else "center", vertical="center",
                                    indent=1 if col == 2 else 0)
        ws.cell(row=linha, column=4).number_format = "0.0%"

    return {"sec": lin, "hdr": hdr, "ini": hdr + 1, "fim": fim_itens, "ultima": linha}


def _configurar_impressao(ws, rodape_esq):
    ws.page_setup.orientation = "landscape"
    ws.page_setup.paperSize = ws.PAPERSIZE_A4
    ws.page_setup.fitToWidth = 1
    ws.page_setup.fitToHeight = 0
    ws.sheet_properties.pageSetUpPr = PageSetupProperties(fitToPage=True)
    ws.print_options.horizontalCentered = True
    ws.page_margins.left = ws.page_margins.right = 0.4
    ws.page_margins.top = 0.5
    ws.page_margins.bottom = 0.6
    ws.oddFooter.left.text = rodape_esq
    ws.oddFooter.left.size = 8
    ws.oddFooter.right.text = "Página &P de &N"
    ws.oddFooter.right.size = 8


# ---------------------------------------------------------------------------
# Gráficos
# ---------------------------------------------------------------------------
def _txt(tam=900, negrito=False, cor="374151"):
    cp = CharacterProperties(sz=tam, b=negrito, solidFill=cor, latin=FonteDesenho(typeface="Calibri"))
    return RichText(p=[Paragraph(pPr=ParagraphProperties(defRPr=cp), endParaRPr=cp)])


def _titulo_grafico(texto):
    cp = CharacterProperties(sz=1200, b=True, solidFill=COR_ESCURA, latin=FonteDesenho(typeface="Calibri"))
    par = Paragraph(pPr=ParagraphProperties(defRPr=cp), r=[RegularTextRun(rPr=cp, t=texto)])
    return Title(tx=Text(rich=RichText(p=[par])), overlay=False)


def _moldura(ch, titulo, largura, altura):
    ch.title = _titulo_grafico(titulo)
    ch.width, ch.height = largura, altura
    ch.roundedCorners = False
    ch.graphical_properties = GraphicalProperties(solidFill="FFFFFF", ln=LineProperties(solidFill=COR_LINHA, w=9525))


def _rotulos_valor(serie, posicao="outEnd"):
    """Rótulos de dados só com o NÚMERO (sem nome da série/categoria) e sem exibir zeros."""
    d = DataLabelList()
    d.showVal = True
    d.showSerName = False
    d.showCatName = False
    d.showLegendKey = False
    d.showPercent = False
    d.showBubbleSize = False
    d.position = posicao
    d.numFmt = "0;;;"
    d.txPr = _txt(1000, True, COR_ESCURA)
    serie.dLbls = d


def _grafico_barras(ws, titulo, col_cat, col_val, lin_ini, lin_fim, largura, altura,
                    horizontal=False, cor=COR_DESTAQUE, nome_serie="Quantidade"):
    valores = [ws.cell(row=r, column=col_val).value or 0 for r in range(lin_ini, lin_fim + 1)]
    maximo = max(valores) if valores else 0

    ch = BarChart()
    ch.type = "bar" if horizontal else "col"
    ch.legend = None
    ch.gapWidth = 45
    _moldura(ch, titulo, largura, altura)

    ch.add_data(Reference(ws, min_col=col_val, min_row=lin_ini, max_row=lin_fim), titles_from_data=False)
    ch.set_categories(Reference(ws, min_col=col_cat, min_row=lin_ini, max_row=lin_fim))
    s = ch.series[0]
    s.tx = SeriesLabel(v=nome_serie)
    s.graphicalProperties = GraphicalProperties(solidFill=cor)
    s.graphicalProperties.line.noFill = True
    s.invertIfNegative = False
    _rotulos_valor(s)

    ch.y_axis.delete = True
    ch.y_axis.majorGridlines = None
    ch.y_axis.scaling.min = 0
    ch.y_axis.scaling.max = maximo + max(1, ceil(maximo * 0.18))
    ch.y_axis.number_format = "0"

    ch.x_axis.delete = False
    ch.x_axis.majorTickMark = "none"
    ch.x_axis.txPr = _txt(900, False, "374151")
    ch.x_axis.spPr = GraphicalProperties(ln=LineProperties(solidFill="D1D5DB", w=9525))
    if horizontal:
        ch.x_axis.scaling.orientation = "maxMin"
        ch.plot_area.layout = Layout(manualLayout=ManualLayout(
            layoutTarget="inner", xMode="edge", yMode="edge", x=0.42, y=0.15, w=0.52, h=0.80))
    return ch


def _grafico_rosca(ws, titulo, col_cat, col_val, lin_ini, lin_fim, largura, altura):
    ch = DoughnutChart(holeSize=58)
    _moldura(ch, titulo, largura, altura)
    ch.add_data(Reference(ws, min_col=col_val, min_row=lin_ini, max_row=lin_fim), titles_from_data=False)
    ch.set_categories(Reference(ws, min_col=col_cat, min_row=lin_ini, max_row=lin_fim))
    s = ch.series[0]
    s.tx = SeriesLabel(v="Assessoramentos")
    for i in range(lin_fim - lin_ini + 1):
        pt = DataPoint(idx=i)
        pt.graphicalProperties = GraphicalProperties(solidFill=PALETA_ROSCA[i % len(PALETA_ROSCA)])
        pt.graphicalProperties.line.solidFill = "FFFFFF"
        s.dPt.append(pt)
    d = DataLabelList()
    d.showPercent = True
    d.showVal = False
    d.showCatName = False
    d.showSerName = False
    d.showLegendKey = False
    d.showLeaderLines = False
    d.numFmt = "0%"
    d.txPr = _txt(1000, True, "FFFFFF")
    s.dLbls = d
    ch.legend.position = "r"
    ch.legend.txPr = _txt(900, False, "374151")
    return ch


def _altura_ranking(n_barras):
    return min(14.0, max(7.0, 3.0 + 1.05 * n_barras))


# ---------------------------------------------------------------------------
# Listagem (usada na aba "Listagem Anual" e nas abas mensais)
# ---------------------------------------------------------------------------
def _escrever_listagem(ws, lin_cab, respostas):
    for col, nome in enumerate(CABECALHO, start=1):
        c = ws.cell(row=lin_cab, column=col, value=nome)
        c.font = _f(10, True, "FFFFFF")
        c.fill = _fundo(COR_CABECALHO)
        c.alignment = Alignment(horizontal="center" if col in (1, 3) else "left", vertical="center",
                                wrap_text=True, indent=1 if col not in (1, 3) else 0)
    ws.row_dimensions[lin_cab].height = 30

    linha = lin_cab
    for i, r in enumerate(respostas, start=1):
        linha += 1
        valores = [
            _carimbo(r),
            _rotulo(r.unidade, ROTULO_SEM_UNIDADE),
            r.data,
            _rotulo(r.origem, ROTULO_SEM_ORIGEM),
            _descricao_formatada(r),
        ]
        zebra = _fundo(COR_ZEBRA) if i % 2 == 0 else None
        for col, valor in enumerate(valores, start=1):
            c = ws.cell(row=linha, column=col, value=valor)
            c.font = _f(10)
            c.border = BORDA_LINHA
            if zebra:
                c.fill = zebra
            c.alignment = Alignment(
                horizontal="center" if col in (1, 3) else "left",
                vertical="top" if col in (2, 4, 5) else "center",
                wrap_text=(col in (2, 4, 5)),
                indent=1 if col not in (1, 3) else 0,
            )
        ws.cell(row=linha, column=1).number_format = "dd/mm/yyyy hh:mm:ss"
        ws.cell(row=linha, column=3).number_format = "dd/mm/yyyy"
        ws.row_dimensions[linha].height = max(
            _altura_texto(valores[1], LARGURAS_LISTA[1]),
            _altura_texto(valores[3], LARGURAS_LISTA[3]),
            _altura_texto(valores[4], LARGURAS_LISTA[4]),
        )
    return lin_cab + 1, linha


# ---------------------------------------------------------------------------
# Abas
# ---------------------------------------------------------------------------
def _montar_aba_mes(ws, nome_mes, ano, resps, agora):
    ws.sheet_view.showGridLines = False
    ws.sheet_properties.tabColor = COR_DESTAQUE if resps else "D1D5DB"
    for col, larg in enumerate(LARGURAS_LISTA, start=1):
        ws.column_dimensions[get_column_letter(col)].width = larg

    _banner(ws, f"Assessoramentos · {nome_mes} de {ano}", f"Indicadores e registros do mês  ·  gerado em {agora}", 10)
    _link_painel(ws, "E2")
    ws.row_dimensions[4].height = 22
    ws.row_dimensions[5].height = 44
    ws.row_dimensions[6].height = 14
    _configurar_impressao(ws, f"Assessoramentos · {nome_mes}/{ano}")

    if not resps:
        _cartao(ws, 4, 5, 5, 1, 1, "Total no mês", 0, separador=True)
        _cartao(ws, 4, 5, 5, 2, 2, "Unidades atendidas", 0, separador=True)
        _cartao(ws, 4, 5, 5, 3, 4, "Origem mais frequente", "—", tam=13, separador=True)
        _cartao(ws, 4, 5, 5, 5, 5, "Demanda mais frequente", "—", tam=13, separador=True)
        c = ws.cell(row=8, column=1, value="Nenhum assessoramento registrado neste mês.")
        c.font = _f(12, False, COR_MUTED, italico=True)
        c.fill = _fundo(COR_ZEBRA)
        c.alignment = Alignment(horizontal="center", vertical="center")
        ws.merge_cells("A8:E8")
        ws.row_dimensions[8].height = 48
        return

    total = len(resps)
    origem_itens = _contar(_rotulo(r.origem, ROTULO_SEM_ORIGEM) for r in resps)
    demanda_itens = _contar(d for r in resps for d in _demandas_da_resposta(r))
    unidades = {_rotulo(r.unidade, ROTULO_SEM_UNIDADE).casefold() for r in resps}

    _cartao(ws, 4, 5, 5, 1, 1, "Total no mês", total, separador=True)
    _cartao(ws, 4, 5, 5, 2, 2, "Unidades atendidas", len(unidades), separador=True)
    _cartao(ws, 4, 5, 5, 3, 4, "Origem mais frequente", origem_itens[0][0], tam=13, separador=True, quebra=True)
    _cartao(ws, 4, 5, 5, 5, 5, "Demanda mais frequente",
            demanda_itens[0][0] if demanda_itens else "—", tam=12, separador=True, quebra=True)

    plano_or = _tabela(ws, 8, "Resumo por tipo / origem", ("Tipo / Origem", "Quantidade", "% do mês"),
                       origem_itens, LARGURAS_LISTA[1], total, rotulo_total="Total", pct_total=True)
    ws.row_dimensions[plano_or["ultima"] + 1].height = 14
    plano_dem = _tabela(
        ws, plano_or["ultima"] + 2, "Resumo por demanda / atividade",
        ("Demanda / Atividade", "Quantidade", "% dos atend."),
        demanda_itens or [("Nenhuma demanda marcada", 0)], LARGURAS_LISTA[1], total,
        rotulo_total="Total de demandas registradas")

    fim_graficos = plano_dem["ultima"]
    if demanda_itens:
        n = min(TOP_GRAFICO, len(demanda_itens))
        alt = _altura_ranking(n)
        titulo = f"Demandas atendidas — {nome_mes}" if len(demanda_itens) <= TOP_GRAFICO \
            else f"Top {TOP_GRAFICO} demandas — {nome_mes}"
        ch = _grafico_barras(ws, titulo, 2, 3, plano_dem["ini"], plano_dem["ini"] + n - 1,
                             20, alt, horizontal=True)
        ws.add_chart(ch, "E8")
        fim_graficos = max(fim_graficos, _linha_fim_grafico(ws, 8, alt))

    lin_lista = fim_graficos + 2
    _secao(ws, lin_lista, 1, 5, "Registros do mês")
    ini, fim = _escrever_listagem(ws, lin_lista + 1, resps)
    ws.auto_filter.ref = f"A{lin_lista + 1}:E{fim}"


def _montar_aba_listagem(ws, ano, respostas, agora):
    ws.sheet_view.showGridLines = False
    ws.sheet_properties.tabColor = COR_MUTED
    for col, larg in enumerate(LARGURAS_LISTA, start=1):
        ws.column_dimensions[get_column_letter(col)].width = larg
    _banner(ws, f"Listagem de Assessoramentos · {ano}",
            f"{len(respostas)} registro(s)  ·  gerado em {agora}", 5)
    ws.row_dimensions[3].height = 10
    ini, fim = _escrever_listagem(ws, 4, respostas)
    if not respostas:
        c = ws.cell(row=5, column=1, value="Nenhum assessoramento registrado neste ano.")
        c.font = _f(11, False, COR_MUTED, italico=True)
        ws.merge_cells("A5:E5")
        c.alignment = Alignment(horizontal="center", vertical="center")
        ws.row_dimensions[5].height = 40
        fim = 5
    ws.freeze_panes = "A5"
    ws.auto_filter.ref = f"A4:E{max(fim, 5)}"
    ws.print_title_rows = "4:4"
    _configurar_impressao(ws, f"Listagem de Assessoramentos · {ano}")


def _montar_painel(ws, ano, todas, por_mes, agora):
    ws.sheet_view.showGridLines = False
    ws.sheet_properties.tabColor = COR_CABECALHO

    larguras = {"A": 5, "B": 48, "C": 15, "D": 13, "E": 3}
    for letra, larg in larguras.items():
        ws.column_dimensions[letra].width = larg
    for letra in "FGHJKLNOPRST":
        ws.column_dimensions[letra].width = 8.7
    for letra in "IMQ":
        ws.column_dimensions[letra].width = 1.5

    total_ano = len(todas)
    _banner(ws, f"Informações e consolidado de assessoramentos · {ano}",
            f"Painel anual  ·  gerado em {agora}", 20)
    _configurar_impressao(ws, f"Assessoramentos · {ano}")

    contagem_mes = [len(por_mes[m]) for m in range(1, 13)]
    meses_com_registro = sum(1 for q in contagem_mes if q)
    media = total_ano / meses_com_registro if meses_com_registro else 0
    mes_pico = MESES_NOMES[contagem_mes.index(max(contagem_mes))] if total_ano else "—"
    unidades = {_rotulo(r.unidade, ROTULO_SEM_UNIDADE).casefold() for r in todas}

    # ---- Faixa 1: indicadores + assessoramentos por mês -------------------------------
    _secao(ws, 4, 6, 20, "Indicadores do ano")
    plano_m = _tabela(
        ws, 4, "Assessoramentos por mês", ("Mês", "Assessoramentos", "% do ano"),
        list(zip(MESES_NOMES, contagem_mes)), larguras["B"], total_ano,
        rotulo_total="Total no ano", pct_total=True, links={n: n for n in MESES_NOMES})
    cartoes = [
        (6, "Total no ano", total_ano, None),
        (10, "Média mensal", round(media, 1), "0.0"),
        (14, "Mês de maior movimento", mes_pico, None),
        (18, "Unidades atendidas", len(unidades), None),
    ]
    for col, rotulo, valor, formato in cartoes:
        _cartao(ws, 5, 6, 7, col, col + 2, rotulo, valor, tam=22 if rotulo != "Mês de maior movimento" else 16,
                formato=formato)

    if total_ano:
        alt = _soma_alturas(ws, 9, plano_m["ultima"]) / PT_POR_CM - 0.1
        ch = _grafico_barras(ws, f"Assessoramentos por mês ({ano})", 2, 3, plano_m["ini"], plano_m["fim"],
                             20, alt, horizontal=False)
        ws.add_chart(ch, "F9")
    else:
        c = ws.cell(row=9, column=6, value=f"Nenhum assessoramento registrado em {ano}.")
        c.font = _f(12, False, COR_MUTED, italico=True)

    # ---- Faixa 2: demandas -------------------------------------------------------------
    demandas = _contar(d for r in todas for d in _demandas_da_resposta(r))
    lin = plano_m["ultima"] + 2
    plano_d = _tabela(
        ws, lin, "Demandas e atividades realizadas", ("Demanda / Atividade", "Quantidade", "% dos atend."),
        demandas or [("Nenhuma demanda registrada", 0)], larguras["B"], total_ano,
        rotulo_total="Total de demandas registradas")
    fim_faixa = plano_d["ultima"]
    if demandas:
        n = min(TOP_GRAFICO, len(demandas))
        alt = _altura_ranking(n)
        titulo = "Demandas atendidas" if len(demandas) <= TOP_GRAFICO else f"Top {TOP_GRAFICO} demandas do ano"
        ws.add_chart(_grafico_barras(ws, titulo, 2, 3, plano_d["ini"], plano_d["ini"] + n - 1, 20, alt,
                                     horizontal=True), f"F{lin}")
        fim_faixa = max(fim_faixa, _linha_fim_grafico(ws, lin, alt))

    # ---- Faixa 3: tipo / origem --------------------------------------------------------
    origens = _contar(_rotulo(r.origem, ROTULO_SEM_ORIGEM) for r in todas)
    lin = fim_faixa + 2
    plano_o = _tabela(
        ws, lin, "Assessoramentos por tipo / origem", ("Tipo / Origem", "Quantidade", "% do ano"),
        origens or [("Sem registros", 0)], larguras["B"], total_ano, rotulo_total="Total", pct_total=True)
    fim_faixa = plano_o["ultima"]
    if origens:
        alt = 7.5
        ws.add_chart(_grafico_rosca(ws, "Distribuição por tipo / origem", 2, 3,
                                    plano_o["ini"], plano_o["fim"], 15, alt), f"F{lin}")
        fim_faixa = max(fim_faixa, _linha_fim_grafico(ws, lin, alt))

    # ---- Faixa 4: unidades mais atendidas ----------------------------------------------
    unidades_cont = _contar(_rotulo(r.unidade, ROTULO_SEM_UNIDADE) for r in todas)
    top_unid = unidades_cont[:TOP_GRAFICO]
    itens_unid = list(top_unid)
    restantes = len(unidades_cont) - len(top_unid)
    if restantes > 0:
        itens_unid.append((f"Demais unidades ({restantes})", sum(q for _, q in unidades_cont[TOP_GRAFICO:])))
    lin = fim_faixa + 2
    plano_u = _tabela(
        ws, lin, f"Unidades mais atendidas (top {TOP_GRAFICO})", ("Unidade de ensino / setor", "Atendimentos", "% do ano"),
        itens_unid or [("Sem registros", 0)], larguras["B"], total_ano)
    fim_faixa = plano_u["ultima"]
    if top_unid:
        alt = _altura_ranking(len(top_unid))
        ws.add_chart(_grafico_barras(ws, "Unidades mais atendidas", 2, 3, plano_u["ini"],
                                     plano_u["ini"] + len(top_unid) - 1, 20, alt, horizontal=True,
                                     cor="7C3AED", nome_serie="Atendimentos"), f"F{lin}")
        fim_faixa = max(fim_faixa, _linha_fim_grafico(ws, lin, alt))

    # ---- Nota de rodapé ----------------------------------------------------------------
    lin = fim_faixa + 2
    notas = [
        "Notas: cada atendimento pode ter várias demandas, por isso o total de demandas pode superar o total de "
        "atendimentos e os percentuais de demanda não somam 100%.",
        "Origem e unidade em branco aparecem como \"Outros / Não informado\" e \"Não informada\". "
        "Clique em um mês da tabela para abrir a aba correspondente.",
    ]
    for i, nota in enumerate(notas):
        c = ws.cell(row=lin + i, column=1, value=nota)
        c.font = _f(9, False, COR_MUTED, italico=True)


# ---------------------------------------------------------------------------
# Função principal
# ---------------------------------------------------------------------------
def gerar_xlsx_assessoramento(respostas, ano=None):
    if ano is None:
        ano = timezone.localdate().year

    todas = [r for r in respostas if r.data and r.data.year == ano]
    por_mes = {m: [] for m in range(1, 13)}
    for r in todas:
        por_mes[r.data.month].append(r)

    agora = timezone.localtime().strftime("%d/%m/%Y às %H:%M")

    wb = Workbook()
    wb.remove(wb.active)
    wb.properties.title = f"Assessoramentos {ano}"

    ws_painel = wb.create_sheet(NOME_PAINEL)
    ws_lista = wb.create_sheet(NOME_LISTAGEM)
    abas_meses = [wb.create_sheet(nome) for nome in MESES_NOMES]

    for mes_num, ws in enumerate(abas_meses, start=1):
        _montar_aba_mes(ws, MESES_NOMES[mes_num - 1], ano, por_mes[mes_num], agora)
    _montar_aba_listagem(ws_lista, ano, todas, agora)
    _montar_painel(ws_painel, ano, todas, por_mes, agora)

    wb.active = 0
    buffer = BytesIO()
    wb.save(buffer)
    return buffer.getvalue()