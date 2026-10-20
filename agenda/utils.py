from .models import LogSistema

def registrar_log(usuario, acao, modelo, descricao):
    """Função utilitária para registrar ações no histórico de auditoria."""
    if usuario and usuario.is_authenticated:
        LogSistema.objects.create(
            usuario=usuario,
            acao=acao,
            modelo=modelo,
            descricao=descricao
        )

def e_administrador(user):
    return user.is_authenticated and (user.is_staff or user.is_superuser)

import re
from datetime import date
import pdfplumber
from agenda.models import Atividade, TipoAtividade
from funcionarios.models import Funcionario

def processar_calendario_pdf(file_path, ano_letivo):
    # Garante que os tipos de atividade essenciais existem
    tipo_feriado, _ = TipoAtividade.objects.get_or_create(nome='Feriado', defaults={'descricao': 'Feriado escolar/nacional'})
    tipo_recesso, _ = TipoAtividade.objects.get_or_create(nome='Férias/Recesso', defaults={'descricao': 'Período de férias ou recesso'})

    meses_map = {
        'janeiro': 1, 'fevereiro': 2, 'março': 3, 'marco': 3,
        'abril': 4, 'maio': 5, 'junho': 6, 'julho': 7,
        'agosto': 8, 'setembro': 9, 'outubro': 10, 'novembro': 11, 'dezembro': 12
    }

    contador_criados = 0

    with pdfplumber.open(file_path) as pdf:
        texto_total = ""
        for pagina in pdf.pages:
            texto_total += pagina.extract_text() + "\n"

    # Divide o texto por blocos de meses ou faz varredura por linhas
    linhas = texto_total.split('\n')
    mes_atual = None

    for linha in linhas:
        linha_lower = linha.lower().strip()
        
        # Identifica se a linha indica um mês
        for nome_mes, num_mes in meses_map.items():
            if nome_mes in linha_lower and len(linha_lower) < 15:
                mes_atual = num_mes
                break
        
        if not mes_atual:
            continue

        # Procura padrões de datas nas linhas do mês (ex: "01 - Confraternização Universal" ou "16 e 17 - Carnaval")[cite: 15]
        match = re.search(r'^(\d{1,2})(?:\s*(?:e|a|-)\s*(\d{1,2}))?\s*-\s*(.+)', linha.strip())
        if match:
            dia_inicio_str, dia_fim_str, descricao = match.groups()
            dia_inicio = int(dia_inicio_str)
            
            try:
                data_ini = date(ano_letivo, mes_atual, dia_inicio)
                data_fim = date(ano_letivo, mes_atual, int(dia_fim_str)) if dia_fim_str else None

                # Define o tipo com base na descrição ou palavra-chave
                tipo_escolhido = tipo_recesso if ('férias' in descricao.lower() or 'recesso' in descricao.lower()) else tipo_feriado

                # Como feriados e recessos afetam a escola toda, podemos associar a um registo global ou aplicar a todos os funcionários GTE
                # Se preferires registar como atividade geral ou sem funcionário específico (ou para a equipa toda):
                funcionarios = Funcionario.objects.filter(ativo=True)
                for func in funcionarios:
                    Atividade.objects.get_or_create(
                        funcionario=func,
                        data_inicio=data_ini,
                        defaults={
                            'data_fim': data_fim,
                            'tipo': tipo_escolhido,
                            'descricao': descricao.strip()
                        }
                    )
                    contador_criados += 1
            except ValueError:
                continue

    return contador_criados