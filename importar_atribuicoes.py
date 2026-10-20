import pandas as pd
from funcionarios.models import Funcionario, Atribuicao

def executar_importacao():
    caminho_planilha = "Atribuições de cada Servidor GTE.xlsx"

    try:
        df_raw = pd.read_excel(caminho_planilha, sheet_name="Relação de Servidores", header=5)
    except Exception as e:
        print(f"❌ Erro ao ler a planilha: {e}")
        return

    servidores_data = []
    servidor_atual = None

    for idx, row in df_raw.iterrows():
        nome = row.get("Nome")
        atribuicao = row.get("Atribuições")

        if pd.notna(nome):
            servidor_atual = {
                "nome": str(nome).strip(),
                "atribuicoes": []
            }
            if pd.notna(atribuicao):
                servidor_atual["atribuicoes"].append(str(atribuicao).strip())
            servidores_data.append(servidor_atual)
        else:
            if servidor_atual is not None and pd.notna(atribuicao):
                servidor_atual["atribuicoes"].append(str(atribuicao).strip())

    sucessos = 0

    print("\n" + "="*50)
    print(" REIMPORTANDO E SINCRO NIZANDO MODELO ATRIBUICAO")
    print("="*50 + "\n")

    for dados in servidores_data:
        nome_servidor = dados["nome"]
        funcionario = Funcionario.objects.filter(nome__icontains=nome_servidor).first()

        if funcionario:
            objs_atribuicoes = []
            for item in dados["atribuicoes"]:
                nome_tag = item.strip(" *-\t\n\r").replace(",", " -")
                if nome_tag:
                    atrib_obj, _ = Atribuicao.objects.get_or_create(nome=nome_tag)
                    if atrib_obj not in objs_atribuicoes:
                        objs_atribuicoes.append(atrib_obj)

            funcionario.atribuicoes.set(objs_atribuicoes)
            funcionario.save()
            sucessos += 1
            print(f"✅ [OK] {funcionario.nome}: {len(objs_atribuicoes)} atribuições vinculadas.")

    print(f"\nConcluído! {sucessos} servidores atualizados.\n")

executar_importacao()