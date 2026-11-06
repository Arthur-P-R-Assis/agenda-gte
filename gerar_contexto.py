import os
from pathlib import Path

OUTPUT_FILE = "contexto_claude_leve.txt"

# Pastas ignoradas (adicionado templates e migrations)
EXCLUDE_DIRS = {
    'venv', '.venv', 'env', 'node_modules', '__pycache__', 
    '.git', 'staticfiles', 'media', '.idea', '.vscode',
    'migrations', 'templates', 'static'
}

# Arquivos ignorados
EXCLUDE_FILES = {
    'package-lock.json', 'package.json', 'db.sqlite3', '.env', 
    'OUTPUT_FILE', 'gerar_contexto.py', 'gerar_contexto_leve.py',
    'escolas.txt', 'manage.py', 'README.md', 'requirements.txt',
    'wsgi.py', 'asgi.py', 'apps.py', 'tests.py', 'relatorios.py',
    'admin.py', '__init__.py', 'Procfile'
}

EXCLUDE_EXTENSIONS = {
    '.png', '.jpg', '.jpeg', '.gif', '.ico', '.svg', '.webp',
    '.pdf', '.zip', '.tar', '.gz', '.pyc', '.pyo', '.exe', '.dll', '.so',
    '.html', '.css', '.js'
}

INCLUDE_EXTENSIONS = {'.py'}

def is_ignored(path: Path) -> bool:
    for part in path.parts:
        if part in EXCLUDE_DIRS:
            return True
    if path.name in EXCLUDE_FILES or path.suffix.lower() in EXCLUDE_EXTENSIONS:
        return True
    return False

def generate_tree(dir_path: Path, prefix: str = "") -> str:
    tree_str = ""
    entries = sorted(
        [e for e in dir_path.iterdir() if not is_ignored(e)],
        key=lambda x: (not x.is_dir(), x.name.lower())
    )
    entries_count = len(entries)
    for i, entry in enumerate(entries):
        is_last = (i == entries_count - 1)
        connector = "└── " if is_last else "├── "
        tree_str += f"{prefix}{connector}{entry.name}\n"
        if entry.is_dir():
            extension = "    " if is_last else "│   "
            tree_str += generate_tree(entry, prefix + extension)
    return tree_str

def main():
    root_dir = Path.cwd()
    output_path = root_dir / OUTPUT_FILE
    
    with open(output_path, "w", encoding="utf-8") as out:
        out.write("=== ESTRUTURA RESUMIDA DO PROJETO ===\n\n")
        out.write(f"{root_dir.name}/\n")
        out.write(generate_tree(root_dir))
        out.write("\n" + "=" * 50 + "\n\n")
        
        out.write("=== CÓDIGO FONTE (MODELS, VIEWS, URLS, FORMS) ===\n\n")
        for file_path in root_dir.rglob("*"):
            if file_path.is_file() and not is_ignored(file_path):
                if file_path.suffix.lower() in INCLUDE_EXTENSIONS:
                    relative_path = file_path.relative_to(root_dir)
                    out.write(f"--- INÍCIO: {relative_path} ---\n")
                    try:
                        content = file_path.read_text(encoding="utf-8", errors="ignore")
                        out.write(content)
                    except Exception as e:
                        out.write(f"[Erro ao ler: {e}]\n")
                    out.write(f"\n--- FIM: {relative_path} ---\n\n")
                    
    print(f"Sucesso! Arquivo leve '{OUTPUT_FILE}' gerado.")

if __name__ == "__main__":
    main()