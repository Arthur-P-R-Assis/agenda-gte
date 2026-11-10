"""Planilha Excel das respostas de Assessoramento com abas mensais, gráficos de demandas e consolidado anual."""
from io import BytesIO
from django.utils import timezone
from openpyxl import Workbook
from openpyxl.chart import BarChart, Reference
from openpyxl.chart.label import DataLabelList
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

# Largura ajustada da Coluna A (42) para acomodar "Total de Assessoramentos no Ano:" sem cortes
LARGURAS = [42, 45, 14, 32, 75]

COR_CABECALHO = "4C1D95"   # Roxo escuro institucional
COR_SUB_CAB = "5B21B6"     # Roxo médio
COR_ZEBRA = "F9FAFB"       # Cinza claro para linhas alternadas
COR_TOTAL = "FEF3C7"       # Amarelo claro para destaque do total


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
    wb.remove(wb.active)  # Remove a aba inicial padrão

    fonte = Font(name="Calibri", size=11, color="000000")
    fonte_bold = Font(name="Calibri", size=11, bold=True, color="000000")
    fonte_cab = Font(name="Calibri", size=11, bold=True, color="FFFFFF")
    fonte_titulo = Font(name="Calibri", size=12, bold=True, color="1E1B4B")

    fundo_cab = PatternFill("solid", fgColor=COR_CABECALHO)
    fundo_sub = PatternFill("solid", fgColor=COR_SUB_CAB)
    fundo_zebra = PatternFill("solid", fgColor=COR_ZEBRA)
    fundo_total = PatternFill("solid", fgColor=COR_TOTAL)

    borda_fina = Border(
        left=Side(style="thin", color="E5E7EB"),
        right=Side(style="thin", color="E5E7EB"),
        top=Side(style="thin", color="E5E7EB"),
        bottom=Side(style="thin", color="E5E7EB")
    )
    borda_total = Border(
        top=Side(style="thin", color="D97706"),
        bottom=Side(style="double", color="D97706"),
        left=Side(style="thin", color="FCD34D"),
        right=Side(style="thin", color="FCD34D")
    )

    # -------------------------------------------------------------
    # 1. ABAS MENSAIS (JANEIRO A DEZEMBRO)
    # -------------------------------------------------------------
    for mes_num in range(1, 13):
        nome_mes = MESES_NOMES[mes_num - 1]
        ws = wb.create_sheet(title=nome_mes)
        ws.sheet_view.showGridLines = True

        # Cabeçalho da tabela principal
        ws.append(CABECALHO)
        for col in range(1, len(CABECALHO) + 1):
            c = ws.cell(row=1, column=col)
            c.font = fonte_cab
            c.fill = fundo_cab
            c.alignment = Alignment(horizontal="center" if col in (1, 3) else "left", vertical="center", wrap_text=True)
            ws.column_dimensions[get_column_letter(col)].width = LARGURAS[col - 1]
        ws.row_dimensions[1].height = 28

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
                    wrap_text=(col in (2, 5))
                )
            ws.cell(row=linha_atual, column=1).number_format = "dd/mm/yyyy hh:mm:ss"
            ws.cell(row=linha_atual, column=3).number_format = "dd/mm/yyyy"

        last_data_row = linha_atual
        ws.freeze_panes = "A2"
        ws.auto_filter.ref = f"A1:E{max(last_data_row, 2)}"

        # --- Célula de Total de Assessoramentos (Ajustada sem cortes) ---
        total_row = last_data_row + 2
        c_lbl = ws.cell(row=total_row, column=1, value="Total de Assessoramentos:")
        c_lbl.font = fonte_bold
        c_lbl.alignment = Alignment(horizontal="left", vertical="center")

        c_tot = ws.cell(row=total_row, column=2)
        c_tot.value = len(resps_mes)
        c_tot.font = Font(name="Calibri", size=12, bold=True, color="92400E")
        c_tot.fill = fundo_total
        c_tot.border = borda_total
        c_tot.alignment = Alignment(horizontal="center", vertical="center")

        # Contagem por Origem e por Demanda
        origem_counts = {}
        demandas_counts = {}

        for r in resps_mes:
            orig = r.origem or "Outros / Não informado"
            origem_counts[orig] = origem_counts.get(orig, 0) + 1

            d_list = list(r.demandas or [])
            if r.outro:
                d_list.append(r.outro)
            for d in d_list:
                d_clean = d.strip()
                if d_clean:
                    demandas_counts[d_clean] = demandas_counts.get(d_clean, 0) + 1

        # --- Tabela 1: Resumo por Tipo / Origem ---
        row_orig = total_row + 2
        ws.cell(row=row_orig, column=1, value="Resumo por Tipo / Origem").font = fonte_titulo

        row_orig_head = row_orig + 1
        ws.cell(row=row_orig_head, column=1, value="Tipo / Origem").font = fonte_cab
        ws.cell(row=row_orig_head, column=1).fill = fundo_sub
        ws.cell(row=row_orig_head, column=2, value="Quantidade").font = fonte_cab
        ws.cell(row=row_orig_head, column=2).fill = fundo_sub

        curr_r = row_orig_head
        if origem_counts:
            for orig, qtd in sorted(origem_counts.items(), key=lambda x: x[1], reverse=True):
                curr_r += 1
                c_a = ws.cell(row=curr_r, column=1, value=orig)
                c_b = ws.cell(row=curr_r, column=2, value=qtd)
                c_a.font = fonte
                c_b.font = fonte
                c_a.border = borda_fina
                c_b.border = borda_fina
                c_b.alignment = Alignment(horizontal="center")
        else:
            curr_r += 1
            c_a = ws.cell(row=curr_r, column=1, value="Sem registros")
            c_b = ws.cell(row=curr_r, column=2, value=0)
            c_a.font = fonte
            c_b.font = fonte
            c_a.border = borda_fina
            c_b.border = borda_fina
            c_b.alignment = Alignment(horizontal="center")

        # --- Tabela 2: Resumo por Demanda / Atividade ---
        row_dem = curr_r + 2
        ws.cell(row=row_dem, column=1, value="Resumo por Demanda / Atividade").font = fonte_titulo

        row_dem_head = row_dem + 1
        ws.cell(row=row_dem_head, column=1, value="Demanda / Atividade").font = fonte_cab
        ws.cell(row=row_dem_head, column=1).fill = fundo_sub
        ws.cell(row=row_dem_head, column=2, value="Quantidade").font = fonte_cab
        ws.cell(row=row_dem_head, column=2).fill = fundo_sub

        dem_start_row = row_dem_head
        curr_dem_r = row_dem_head
        if demandas_counts:
            for dem, qtd in sorted(demandas_counts.items(), key=lambda x: x[1], reverse=True):
                curr_dem_r += 1
                c_a = ws.cell(row=curr_dem_r, column=1, value=dem)
                c_b = ws.cell(row=curr_dem_r, column=2, value=qtd)
                c_a.font = fonte
                c_b.font = fonte
                c_a.border = borda_fina
                c_b.border = borda_fina
                c_a.alignment = Alignment(horizontal="left", wrap_text=True)
                c_b.alignment = Alignment(horizontal="center")
        else:
            curr_dem_r += 1
            c_a = ws.cell(row=curr_dem_r, column=1, value="Sem demandas")
            c_b = ws.cell(row=curr_dem_r, column=2, value=0)
            c_a.font = fonte
            c_b.font = fonte
            c_a.border = borda_fina
            c_b.border = borda_fina
            c_b.alignment = Alignment(horizontal="center")

        dem_end_row = curr_dem_r

        # --- Gráfico de Torres baseado nas DEMANDAS ---
        chart = BarChart()
        chart.type = "col"
        chart.style = 10
        chart.title = f"Demandas Atendidas - {nome_mes}"
        chart.width = 18
        chart.height = 11

        # Exibe os números exatos sobre cada barra
        chart.dataLabels = DataLabelList()
        chart.dataLabels.showVal = True

        # Remove rótulos genéricos dos eixos
        chart.x_axis.title = None
        chart.y_axis.title = None

        data_ref = Reference(ws, min_col=2, min_row=dem_start_row, max_row=dem_end_row)
        cats_ref = Reference(ws, min_col=1, min_row=dem_start_row + 1, max_row=dem_end_row)
        chart.add_data(data_ref, titles_from_data=True)
        chart.set_categories(cats_ref)
        chart.legend = None

        ws.add_chart(chart, f"D{row_orig}")

    # -------------------------------------------------------------
    # 2. ABA "ANO TODO" (CONSOLIDADO ANUAL)
    # -------------------------------------------------------------
    ws_ano = wb.create_sheet(title="Ano Todo")
    ws_ano.sheet_view.showGridLines = True

    ws_ano.cell(row=1, column=1, value=f"INFORMAÇÕES E CONSOLIDADO DE ASSESSORAMENTOS - ANO {ano}").font = Font(name="Calibri", size=14, bold=True, color="1E1B4B")
    ws_ano.row_dimensions[1].height = 30

    # Resumo Mensal
    ws_ano.cell(row=3, column=1, value="Assessoramentos por Mês").font = fonte_titulo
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
    ws_ano.cell(row=total_ano_row, column=1, value="Total de Assessoramentos no Ano:").font = fonte_bold
    ws_ano.cell(row=total_ano_row, column=1).alignment = Alignment(horizontal="left", vertical="center")
    c_tot_ano = ws_ano.cell(row=total_ano_row, column=2, value=len(respostas_lista))
    c_tot_ano.font = Font(name="Calibri", size=12, bold=True, color="92400E")
    c_tot_ano.fill = fundo_total
    c_tot_ano.border = borda_total
    c_tot_ano.alignment = Alignment(horizontal="center")

    # Gráfico por Mês
    chart_ano_mes = BarChart()
    chart_ano_mes.type = "col"
    chart_ano_mes.style = 11
    chart_ano_mes.title = f"Total de Assessoramentos por Mês ({ano})"
    chart_ano_mes.width = 18
    chart_ano_mes.height = 10

    chart_ano_mes.dataLabels = DataLabelList()
    chart_ano_mes.dataLabels.showVal = True
    chart_ano_mes.x_axis.title = None
    chart_ano_mes.y_axis.title = None

    data_ref_ano = Reference(ws_ano, min_col=2, min_row=4, max_row=16)
    cats_ref_ano = Reference(ws_ano, min_col=1, min_row=5, max_row=16)
    chart_ano_mes.add_data(data_ref_ano, titles_from_data=True)
    chart_ano_mes.set_categories(cats_ref_ano)
    chart_ano_mes.legend = None

    ws_ano.add_chart(chart_ano_mes, "D3")

    # Resumo Anual de Demandas
    demandas_ano_counts = {}
    for r in respostas_lista:
        d_list = list(r.demandas or [])
        if r.outro:
            d_list.append(r.outro)
        for d in d_list:
            d_clean = d.strip()
            if d_clean:
                demandas_ano_counts[d_clean] = demandas_ano_counts.get(d_clean, 0) + 1

    start_dem_ano = 19
    ws_ano.cell(row=start_dem_ano, column=1, value="Resumo Anual por Demanda / Atividade").font = fonte_titulo
    ws_ano.cell(row=start_dem_ano + 1, column=1, value="Demanda / Atividade").font = fonte_cab
    ws_ano.cell(row=start_dem_ano + 1, column=1).fill = fundo_sub
    ws_ano.cell(row=start_dem_ano + 1, column=2, value="Quantidade").font = fonte_cab
    ws_ano.cell(row=start_dem_ano + 1, column=2).fill = fundo_sub

    curr_dem_ano = start_dem_ano + 1
    if demandas_ano_counts:
        for dem, qtd in sorted(demandas_ano_counts.items(), key=lambda x: x[1], reverse=True):
            curr_dem_ano += 1
            c_a = ws_ano.cell(row=curr_dem_ano, column=1, value=dem)
            c_b = ws_ano.cell(row=curr_dem_ano, column=2, value=qtd)
            c_a.font = fonte
            c_b.font = fonte
            c_a.border = borda_fina
            c_b.border = borda_fina
            c_a.alignment = Alignment(horizontal="left", wrap_text=True)
            c_b.alignment = Alignment(horizontal="center")
    else:
        curr_dem_ano += 1
        c_a = ws_ano.cell(row=curr_dem_ano, column=1, value="Sem registros no ano")
        c_b = ws_ano.cell(row=curr_dem_ano, column=2, value=0)
        c_a.font = fonte
        c_b.font = fonte
        c_a.border = borda_fina
        c_b.border = borda_fina

    end_dem_ano = curr_dem_ano

    # Gráfico de Demandas do Ano
    chart_dem_ano = BarChart()
    chart_dem_ano.type = "col"
    chart_dem_ano.style = 10
    chart_dem_ano.title = f"Demandas Atendidas no Ano ({ano})"
    chart_dem_ano.width = 18
    chart_dem_ano.height = 11

    chart_dem_ano.dataLabels = DataLabelList()
    chart_dem_ano.dataLabels.showVal = True
    chart_dem_ano.x_axis.title = None
    chart_dem_ano.y_axis.title = None

    data_ref_dem_ano = Reference(ws_ano, min_col=2, min_row=start_dem_ano + 1, max_row=end_dem_ano)
    cats_ref_dem_ano = Reference(ws_ano, min_col=1, min_row=start_dem_ano + 2, max_row=end_dem_ano)
    chart_dem_ano.add_data(data_ref_dem_ano, titles_from_data=True)
    chart_dem_ano.set_categories(cats_ref_dem_ano)
    chart_dem_ano.legend = None

    ws_ano.add_chart(chart_dem_ano, "D19")

    # Listagem Completa do Ano
    inicio_tabela_ano = max(end_dem_ano + 3, 38)
    ws_ano.cell(row=inicio_tabela_ano, column=1, value="Listagem Completa de Assessoramentos do Ano").font = fonte_titulo

    header_row_ano = inicio_tabela_ano + 1
    for col_idx, col_nome in enumerate(CABECALHO, start=1):
        c = ws_ano.cell(row=header_row_ano, column=col_idx, value=col_nome)
        c.font = fonte_cab
        c.fill = fundo_cab
        c.alignment = Alignment(horizontal="center" if col_idx in (1, 3) else "left", vertical="center", wrap_text=True)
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
                wrap_text=(col in (2, 5))
            )
        ws_ano.cell(row=curr_row, column=1).number_format = "dd/mm/yyyy hh:mm:ss"
        ws_ano.cell(row=curr_row, column=3).number_format = "dd/mm/yyyy"

    buffer = BytesIO()
    wb.save(buffer)
    return buffer.getvalue()