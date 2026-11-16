import os

# Pastas que serão ignoradas na varredura
PASTAS_IGNORADAS = {
    '.git', '.venv', 'venv', 'env', '__pycache__', '.idea', '.vscode',
    'node_modules', 'build', 'dist', 'media', 'staticfiles'
}

# Extensões de arquivos binários ou grandes que não devem entrar no arquivo de texto
EXTENSOES_IGNORADAS = {
    '.pyc', '.pyo', '.db', '.sqlite3', '.png', '.jpg', '.jpeg', '.gif',
    '.ico', '.pdf', '.zip', '.tar', '.gz', '.xlsx', '.docx', '.exe'
}

NOME_ARQUIVO_SAIDA = "contexto_projeto.txt"

# Arquivos específicos que serão ignorados
ARQUIVOS_IGNORADOS = {
    NOME_ARQUIVO_SAIDA,
    "gerar_contexto.py",
    "tutoriais_data.py",
    "tutorial_data.py",
    "tutoriais.html",
    "tutorial_detalhe.html",
}


def gerar_contexto(diretorio_raiz='.'):
    total_arquivos = 0

    with open(NOME_ARQUIVO_SAIDA, 'w', encoding='utf-8') as arquivo_saida:
        arquivo_saida.write("# CONTEXTO COMPLETO DO PROJETO\n\n")

        for root, dirs, files in os.walk(diretorio_raiz):
            # Filtra pastas ignoradas para não entrar em ambientes virtuais/git
            dirs[:] = [d for d in dirs if d not in PASTAS_IGNORADAS]

            for file in sorted(files):
                if file in ARQUIVOS_IGNORADOS:
                    continue

                extensao = os.path.splitext(file)[1].lower()
                if extensao in EXTENSOES_IGNORADAS:
                    continue

                caminho_completo = os.path.join(root, file)
                caminho_relativo = os.path.relpath(caminho_completo, diretorio_raiz)

                arquivo_saida.write("=" * 40 + "\n")
                arquivo_saida.write(f"ARQUIVO: {caminho_relativo}\n")
                arquivo_saida.write("=" * 40 + "\n")

                try:
                    with open(caminho_completo, 'r', encoding='utf-8', errors='ignore') as f:
                        conteudo = f.read()
                        arquivo_saida.write(conteudo)
                        arquivo_saida.write("\n\n")
                        total_arquivos += 1
                except Exception as e:
                    arquivo_saida.write(f"[Erro ao ler o arquivo: {e}]\n\n")

    print(f"Sucesso! {total_arquivos} arquivos consolidados em '{NOME_ARQUIVO_SAIDA}'.")


if __name__ == "__main__":
    gerar_contexto()