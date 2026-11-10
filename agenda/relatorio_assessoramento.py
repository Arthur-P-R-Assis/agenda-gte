"""Planilha Excel das respostas de Assessoramento com abas mensais, gráficos de torres e consolidado anual."""
from io import BytesIO
from django.utils import timezone
from openpyxl import Workbook
from openpyxl.chart import BarChart, Reference
from openpyxl.styles import Alignment, Border, Font, PatternFill, Side
from openpyxl.utils import get_column_letter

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
LARGURAS = [22, 42, 14, 32, 65]

COR_CABECALHO = "5B3A8E"   # Roxo institucional
COR_ZEBRA = "F8F9FA"       # Linhas alternadas em cinza suave
COR_TOTAL = "FEF3C7"       # Amarelo claro para total


def gerar_xlsx_assessoramento(respostas, ano=None):
    if ano is None:
        ano = timezone.localdate().year

    respostas_lista = list(respostas)

    # Organiza respostas por mês (1..12)
    respostas_por_mes = {m: [] for m in range(1, 13)}
    for r in respostas_lista:
        if r.data.year == ano:
            respostas_por_mes[r.data.month].append(r)

    wb = Workbook()
    wb.remove(wb.active)  # Remove a aba padrão inicial

    fonte = Font(name="Calibri", size=11, color="000000")
    fonte_bold = Font(name="Calibri", size=11, bold=True, color="000000")
    fonte_cab = Font(name="Calibri", size=11, bold=True, color="FFFFFF")
    fonte_titulo = Font(name="Calibri", size=14, bold=True, color="1E3A8A")

    fundo_cab = PatternFill("solid", fgColor=COR_CABECALHO)
    fundo_zebra = PatternFill("solid", fgColor=COR_ZEBRA)
    fundo_total = PatternFill("solid", fgColor=COR_TOTAL)

    borda_fina = Border(
        left=Side(style="thin", color="D1D5DB"),
        right=Side(style="thin", color="D1D5DB"),
        top=Side(style="thin", color="D1D5DB"),
        bottom=Side(style="thin", color="D1D5DB"),
    )
    borda_total = Border(
        top=Side(style="thin", color="000000"),
        bottom=Side(style="double", color="000000"),
        left=Side(style="thin", color="D1D5DB"),
        right=Side(style="thin", color="D1D5DB"),
    )

    # -------------------------------------------------------------
    # 1. CRIAR AS 12 ABAS MENSAIS
    # -------------------------------------------------------------
    for mes_num in range(1, 13):
        nome_mes = MESES_NOMES[mes_num - 1]
        ws = wb.create_sheet(title=nome_mes)
        ws.sheet_view.showGridLines = True

        # Cabeçalho da tabela
        ws.append(CABECALHO)
        for col in range(1, len(CABECALHO) + 1):
            c = ws.cell(row=1, column=col)
            c.font = fonte_cab
            c.fill = fundo_cab
            c.alignment = Alignment(horizontal="center" if col in (1, 3) else "left", vertical="center")
            ws.column_dimensions[get_column_letter(col)].width = LARGURAS[col - 1]
        ws.row_dimensions[1].height = 26

        resps_mes = respostas_por_mes[mes_num]
        linha_atual = 1

        for r in resps_mes:
            linha_atual += 1
            carimbo = timezone.localtime(r.criado_em).replace(tzinfo=None, microsecond=0) if r.criado_em else r.data
            ws.append([carimbo, r.unidade, r.data, r.origem, r.descricao_texto])

            for col in range(1, 6):
                c = ws.cell(row=linha_atual, column=col)
                c.font = fonte
                c.border = borda_fina
                if linha_atual % 2 == 1:
                    c.fill = fundo_zebra
                c.alignment = Alignment(
                    horizontal="center" if col in (1, 3) else "left",
                    vertical="center",
                    wrap_text=(col in (2, 5)),
                )
            ws.cell(row=linha_atual, column=1).number_format = "dd/mm/yyyy hh:mm:ss"
            ws.cell(row=linha_atual, column=3).number_format = "dd/mm/yyyy"

        last_data_row = linha_atual
        ws.freeze_panes = "A2"
        ws.auto_filter.ref = f"A1:E{max(last_data_row, 2)}"

        # --- Célula com Total de Assessoramentos do Mês ---
        total_row = last_data_row + 2
        ws.cell(row=total_row, column=1, value="Total de Assessoramentos:").font = fonte_bold
        ws.cell(row=total_row, column=1).alignment = Alignment(horizontal="right", vertical="center")

        c_tot = ws.cell(row=total_row, column=2)
        c_tot.value = len(resps_mes)
        c_tot.font = Font(name="Calibri", size=12, bold=True, color="1E3A8A")
        c_tot.fill = fundo_total
        c_tot.border = borda_total
        c_tot.alignment = Alignment(horizontal="center", vertical="center")

        # --- Tabela de Resumo para o Gráfico (por Origem do Chamado/Tipo) ---
        origem_counts = {}
        for r in resps_mes:
            orig = r.origem or "Outros / Não informado"
            origem_counts[orig] = origem_counts.get(orig, 0) + 1

        sum_start_row = total_row + 3
        ws.cell(row=sum_start_row - 1, column=1, value="Resumo por Tipo / Origem").font = fonte_bold

        ws.cell(row=sum_start_row, column=1, value="Tipo / Origem").font = fonte_cab
        ws.cell(row=sum_start_row, column=1).fill = fundo_cab
        ws.cell(row=sum_start_row, column=2, value="Quantidade").font = fonte_cab
        ws.cell(row=sum_start_row, column=2).fill = fundo_cab

        r_idx = sum_start_row
        if origem_counts:
            for orig, qtd in sorted(origem_counts.items(), key=lambda x: x[1], reverse=True):
                r_idx += 1
                c_a = ws.cell(row=r_idx, column=1, value=orig)
                c_b = ws.cell(row=r_idx, column=2, value=qtd)
                c_a.font = fonte
                c_b.font = fonte
                c_a.border = borda_fina
                c_b.border = borda_fina
                c_b.alignment = Alignment(horizontal="center")
        else:
            r_idx += 1
            c_a = ws.cell(row=r_idx, column=1, value="Sem registros")
            c_b = ws.cell(row=r_idx, column=2, value=0)
            c_a.font = fonte
            c_b.font = fonte
            c_a.border = borda_fina
            c_b.border = borda_fina
            c_b.alignment = Alignment(horizontal="center")

        sum_end_row = r_idx

        # --- Gráfico de Torres (Colunas Verticais) ---
        chart = BarChart()
        chart.type = "col"
        chart.style = 10
        chart.title = f"Quantidade por Tipo/Origem - {nome_mes}"
        chart.y_axis.title = "Quantidade"
        chart.x_axis.title = "Tipo / Origem"
        chart.width = 16
        chart.height = 10

        data_ref = Reference(ws, min_col=2, min_row=sum_start_row, max_row=sum_end_row)
        cats_ref = Reference(ws, min_col=1, min_row=sum_start_row + 1, max_row=sum_end_row)
        chart.add_data(data_ref, titles_from_data=True)
        chart.set_categories(cats_ref)
        chart.legend = None

        ws.add_chart(chart, f"D{sum_start_row - 1}")

    # -------------------------------------------------------------
    # 2. CRIAR ABA "ANO TODO" (CONSOLIDADO ANUAL)
    # -------------------------------------------------------------
    ws_ano = wb.create_sheet(title="Ano Todo")
    ws_ano.sheet_view.showGridLines = True

    # Título Principal
    ws_ano.cell(row=1, column=1, value=f"INFORMAÇÕES E CONSOLIDADO DE ASSESSORAMENTOS - ANO {ano}").font = fonte_titulo
    ws_ano.row_dimensions[1].height = 30

    # Resumo Mensal
    ws_ano.cell(row=3, column=1, value="Assessoramentos por Mês").font = fonte_bold
    ws_ano.cell(row=4, column=1, value="Mês").font = fonte_cab
    ws_ano.cell(row=4, column=1).fill = fundo_cab
    ws_ano.cell(row=4, column=2, value="Total Assessoramentos").font = fonte_cab
    ws_ano.cell(row=4, column=2).fill = fundo_cab

    for m_idx, m_nome in enumerate(MESES_NOMES, start=1):
        r_row = 4 + m_idx
        c_m = ws_ano.cell(row=r_row, column=1, value=m_nome)
        c_v = ws_ano.cell(row=r_row, column=2, value=len(respostas_por_mes[m_idx]))
        c_m.font = fonte
        c_v.font = fonte
        c_m.border = borda_fina
        c_v.border = borda_fina
        c_v.alignment = Alignment(horizontal="center")

    total_ano_row = 17
    ws_ano.cell(row=total_ano_row, column=1, value="TOTAL DE ASSESSORAMENTOS NO ANO:").font = fonte_bold
    c_tot_ano = ws_ano.cell(row=total_ano_row, column=2, value=len(respostas_lista))
    c_tot_ano.font = Font(name="Calibri", size=12, bold=True, color="1E3A8A")
    c_tot_ano.fill = fundo_total
    c_tot_ano.border = borda_total
    c_tot_ano.alignment = Alignment(horizontal="center")

    # Gráfico Anual de Torres por Mês
    chart_ano = BarChart()
    chart_ano.type = "col"
    chart_ano.style = 11
    chart_ano.title = f"Total de Assessoramentos por Mês ({ano})"
    chart_ano.y_axis.title = "Quantidade"
    chart_ano.x_axis.title = "Mês"
    chart_ano.width = 18
    chart_ano.height = 10

    data_ref_ano = Reference(ws_ano, min_col=2, min_row=4, max_row=16)
    cats_ref_ano = Reference(ws_ano, min_col=1, min_row=5, max_row=16)
    chart_ano.add_data(data_ref_ano, titles_from_data=True)
    chart_ano.set_categories(cats_ref_ano)
    chart_ano.legend = None

    ws_ano.add_chart(chart_ano, "D3")

    # Resumo Anual por Origem / Tipo
    origem_ano_counts = {}
    for r in respostas_lista:
        orig = r.origem or "Outros / Não informado"
        origem_ano_counts[orig] = origem_ano_counts.get(orig, 0) + 1

    start_orig_row = 19
    ws_ano.cell(row=start_orig_row, column=1, value="Resumo do Ano por Tipo / Origem").font = fonte_bold
    ws_ano.cell(row=start_orig_row + 1, column=1, value="Tipo / Origem").font = fonte_cab
    ws_ano.cell(row=start_orig_row + 1, column=1).fill = fundo_cab
    ws_ano.cell(row=start_orig_row + 1, column=2, value="Quantidade").font = fonte_cab
    ws_ano.cell(row=start_orig_row + 1, column=2).fill = fundo_cab

    curr_orig_row = start_orig_row + 1
    if origem_ano_counts:
        for orig, qtd in sorted(origem_ano_counts.items(), key=lambda x: x[1], reverse=True):
            curr_orig_row += 1
            c_a = ws_ano.cell(row=curr_orig_row, column=1, value=orig)
            c_b = ws_ano.cell(row=curr_orig_row, column=2, value=qtd)
            c_a.font = fonte
            c_b.font = fonte
            c_a.border = borda_fina
            c_b.border = borda_fina
            c_b.alignment = Alignment(horizontal="center")
    else:
        curr_orig_row += 1
        c_a = ws_ano.cell(row=curr_orig_row, column=1, value="Sem registros no ano")
        c_b = ws_ano.cell(row=curr_orig_row, column=2, value=0)
        c_a.font = fonte
        c_b.font = fonte
        c_a.border = borda_fina
        c_b.border = borda_fina

    end_orig_row = curr_orig_row

    # Gráfico Anual por Origem
    chart_orig_ano = BarChart()
    chart_orig_ano.type = "col"
    chart_orig_ano.style = 10
    chart_orig_ano.title = f"Total por Tipo/Origem no Ano ({ano})"
    chart_orig_ano.y_axis.title = "Quantidade"
    chart_orig_ano.x_axis.title = "Tipo / Origem"
    chart_orig_ano.width = 18
    chart_orig_ano.height = 10

    data_ref_orig = Reference(ws_ano, min_col=2, min_row=start_orig_row + 1, max_row=end_orig_row)
    cats_ref_orig = Reference(ws_ano, min_col=1, min_row=start_orig_row + 2, max_row=end_orig_row)
    chart_orig_ano.add_data(data_ref_orig, titles_from_data=True)
    chart_orig_ano.set_categories(cats_ref_orig)
    chart_orig_ano.legend = None

    ws_ano.add_chart(chart_orig_ano, "D19")

    # Listagem Completa das Respostas do Ano
    inicio_tabela_ano = max(end_orig_row + 3, 38)
    ws_ano.cell(row=inicio_tabela_ano, column=1, value="Listagem Completa de Assessoramentos do Ano").font = fonte_bold

    header_row_ano = inicio_tabela_ano + 1
    for col_idx, col_nome in enumerate(CABECALHO, start=1):
        c = ws_ano.cell(row=header_row_ano, column=col_idx, value=col_nome)
        c.font = fonte_cab
        c.fill = fundo_cab
        c.alignment = Alignment(horizontal="center" if col_idx in (1, 3) else "left", vertical="center")
        ws_ano.column_dimensions[get_column_letter(col_idx)].width = LARGURAS[col_idx - 1]

    curr_row = header_row_ano
    for r in respostas_lista:
        curr_row += 1
        carimbo = timezone.localtime(r.criado_em).replace(tzinfo=None, microsecond=0) if r.criado_em else r.data
        ws_ano.append([carimbo, r.unidade, r.data, r.origem, r.descricao_texto])

        for col in range(1, 6):
            c = ws_ano.cell(row=curr_row, column=col)
            c.font = fonte
            c.border = borda_fina
            if curr_row % 2 == 1:
                c.fill = fundo_zebra
            c.alignment = Alignment(
                horizontal="center" if col in (1, 3) else "left",
                vertical="center",
                wrap_text=(col in (2, 5)),
            )
        ws_ano.cell(row=curr_row, column=1).number_format = "dd/mm/yyyy hh:mm:ss"
        ws_ano.cell(row=curr_row, column=3).number_format = "dd/mm/yyyy"

    buffer = BytesIO()
    wb.save(buffer)
    return buffer.getvalue()