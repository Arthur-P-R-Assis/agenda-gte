# 📅 Agenda GTE — Sistema de Gestão, Monitoramento e Capacitação

Sistema web desenvolvido para a **Gerência de Tecnologia Educacional (GTE / SEDU — Prefeitura da Serra)** para organização de agendas técnicas, registro de assessoramentos nas unidades escolares, emissão de relatórios gerenciais, monitoramento de rede em tempo real e capacitação interativa da equipe.

https://agenda-gte-1.onrender.com/login/

---

## 🚀 Principais Funcionalidades

* **Agenda e Atribuições:** Controle de visitas técnicas, demandas internas e escalas da equipe.
* **Relatórios Gerenciais (`.xlsx`):** Exportação automatizada com gráficos e filtros para acompanhamento de atendimentos e assessoramentos.
* **Mapa de Rede (Integração Zabbix):** Visualização de topologia das escolas, status de conectividade e disparo de testes de ping em tempo real.
* **Tutoriais e Simulador Interativo:** Módulos práticos de treinamento técnico com acompanhamento de progresso e pontuação por técnico.
* **Autenticação Integrada:** Suporte a login local e integração via **LDAP / Active Directory (`SERRA.LOCAL`)**.

---

## 🛠️ Stack Tecnológica

* **Backend:** Python 3, Django `>= 5.2`, Django REST Framework, Gunicorn, WhiteNoise
* **Frontend:** HTML5, Tailwind CSS `v4`, Bootstrap 5, Bootstrap Icons, HTMX
* **Banco de Dados:** PostgreSQL (Local / Neon Serverless) e SQL Server (Prefeitura)
* **Integrações:** API JSON-RPC do Zabbix, Protocolo LDAP (Active Directory) e `openpyxl`

---

## 💻 Como Rodar o Projeto Localmente

### 1. Clonar o repositório e ativar o ambiente virtual

Na pasta raiz do projeto, execute no terminal (PowerShell):

```powershell
python -m venv venv
.\venv\Scripts\Activate.ps1
pip install -r requirements.txt
```

### 2. Criar o Banco de Dados Local (PostgreSQL)

Abra o terminal do PostgreSQL (`psql`) ou a ferramenta de Query do **pgAdmin** logado como administrador (`postgres`) e execute:

```sql
-- 1. Cria o usuário local
CREATE USER agenda_gte_user WITH PASSWORD 'sua_senha_local';

-- 2. Cria o banco de dados definindo o usuário como dono
CREATE DATABASE agenda_gte OWNER agenda_gte_user;

-- 3. Concede todas as permissões no banco
GRANT ALL PRIVILEGES ON DATABASE agenda_gte TO agenda_gte_user;

-- 4. Torna o usuário superusuário local (evita erros de permissão de schema)
ALTER USER agenda_gte_user WITH SUPERUSER;
```

### 3. Configurar Variáveis de Ambiente (`.env`)

Crie um arquivo `.env` na raiz do projeto (nunca envie este arquivo para o Git) baseado no modelo abaixo:

```env
SECRET_KEY=gere-uma-chave-secreta-aleatoria-aqui
DEBUG=True

# Escolha do banco: 'postgres' (via DATABASE_URL) ou 'mssql' (SQL Server)
DB_ENGINE=postgres
DATABASE_URL=postgresql://agenda_gte_user:sua_senha_local@localhost:5432/agenda_gte

# Configurações alternativas para o SQL Server da Prefeitura
DB_NAME=agenda_gte
DB_USER=seu_usuario_sql
DB_PASSWORD=sua_senha_sql
DB_HOST=172.21.X.X
DB_PORT=1433
DB_DRIVER=ODBC Driver 17 for SQL Server

# Integração Zabbix & LDAP (Opcional em desenvolvimento)
ZABBIX_URL=[https://noc.serra.es.gov.br/api_jsonrpc.php](https://noc.serra.es.gov.br/api_jsonrpc.php)
ZABBIX_API_TOKEN=seu_token_zabbix
ENABLE_LDAP=False
```

### 4. Aplicar Migrações, Compilar CSS e Iniciar

```powershell
# Cria as tabelas no banco de dados
python manage.py migrate

# (Opcional) Carrega dados iniciais de backup/fixture
python manage.py loaddata nome_arquivo.json

# Compila o Tailwind CSS (necessário se alterar estilos em src/tw.css)
npm install
npm run build:css

# Inicia o servidor de desenvolvimento
python manage.py runserver
```

Acesse no navegador: `http://127.0.0.1:8000`

---

## Como atualizar os tutoriais iniciais

```powershell
python -c "import os, json; os.makedirs('agenda/fixtures', exist_ok=True); dados = json.load(open('backup_completo_gte_2026_11_24_1406.json', encoding='utf-8')); filtrados = [d for d in dados if d['model'] in ('agenda.categoriatutorial', 'agenda.tutorialmodulo')]; json.dump(filtrados, open('agenda/fixtures/tutoriais_seed.json', 'w', encoding='utf-8'), ensure_ascii=False, indent=2); print('Registros salvos:', len(filtrados))"

## ⚙️ Configuração de Banco Híbrido (`config/settings.py`)

Bloco utilizado para alternar entre o **SQL Server** da Prefeitura e o **PostgreSQL** (Local ou Neon) via variável de ambiente:

```python
DB_ENGINE_ENV = os.getenv('DB_ENGINE', 'mssql')
DATABASE_URL_ENV = os.getenv('DATABASE_URL', '')

if DB_ENGINE_ENV == 'mssql':
    DATABASES = {
        'default': {
            'ENGINE': 'mssql',
            'NAME': os.getenv('DB_NAME', 'agenda_gte'),
            'USER': os.getenv('DB_USER', ''),
            'PASSWORD': os.getenv('DB_PASSWORD', ''),
            'HOST': os.getenv('DB_HOST', 'localhost'),
            'PORT': os.getenv('DB_PORT', '1433'),
            'OPTIONS': {
                'driver': os.getenv('DB_DRIVER', 'ODBC Driver 17 for SQL Server'),
                'extra_params': {
                    'TrustServerCertificate': 'yes',
                }
            },
        }
    }
elif DATABASE_URL_ENV:
    DATABASES = {
        'default': dj_database_url.config(
            default=DATABASE_URL_ENV,
            conn_max_age=600,
            conn_health_checks=True,
            ssl_require=True,
        )
    }
```

---

## 📦 Fluxo de Atualização e Deploy (Git)

Sempre que alterar arquivos CSS (`src/tw.css`), lembre-se de recompilar antes de enviar para o repositório:

```bash
npm run build:css
git add .
git commit -m "Acertando zabbix"
git push
```

---

## 🏗️ Arquitetura: Frameworks, Bibliotecas e APIs

<details>
<summary><strong>Clique para expandir o mapeamento completo das tecnologias do projeto</strong></summary>

### Conceitos Base

| Conceito | Papel no Projeto | Controle de Execução |
| :--- | :--- | :--- |
| **Framework** | Estrutura central da aplicação (Django, Tailwind, Bootstrap). | **Inversão de Controle:** o framework chama o seu código nas rotas e eventos certos. |
| **Biblioteca** | Ferramentas pontuais (`openpyxl`, `requests`, `psycopg`). | **Seu código chama** a biblioteca quando precisa executar uma tarefa específica. |
| **API / Protocolo** | Interface de comunicação entre sistemas (Zabbix JSON-RPC, Endpoints internos, LDAP). | Contrato de troca de dados entre cliente e servidor. |

### Frameworks
* **Django (`>= 5.2`):** Roteamento (`urls.py`), ORM (`models.py`), formulários (`forms.py`), templates, painel `/admin/` e segurança CSRF/Sessões.
* **Django REST Framework (`>= 3.18.3`):** Registrado em `INSTALLED_APPS` para suporte a APIs RESTful.
* **Tailwind CSS (`v4.3.4`) & Bootstrap 5:** Estilização utilitária compilada (`src/tw.css` → `static/css/tailwind.css`) combinada com componentes interativos (modais, abas e ícones `bi-*`).

### Bibliotecas Principais
* **`openpyxl`:** Geração de planilhas Excel (`.xlsx`) com múltiplas abas, filtros e gráficos em `relatorios.py` e `relatorio_assessoramento.py`.
* **`requests`:** Comunicação HTTP com reaproveitamento de sessão (`requests.Session()`) em `zabbix_service.py`.
* **`psycopg[binary]` / `mssql-django` / `pyodbc`:** Drivers de conexão para PostgreSQL e SQL Server.
* **`dj-database-url` & `python-dotenv`:** Leitura de variáveis de ambiente do `.env` e parse automático de strings de conexão.
* **`django-python3-ldap`:** Autenticação de usuários via protocolo LDAP no Active Directory (`SERRA.LOCAL`).
* **`django-htmx`:** Atualizações parciais de interface sem recarregamento completo da página.
* **`whitenoise` & `gunicorn`:** Servidor WSGI e entrega otimizada de arquivos estáticos em produção.

### APIs e Serviços Integrados
* **API JSON-RPC do Zabbix:** Consumida em `agenda/services/zabbix_service.py` (`map.get`, `host.get`, `trigger.get`, `image.get`, `item.get`, `script.execute`) com autenticação `Bearer`.
* **Serviço LDAP / Active Directory (`172.21.0.12:389`):** Consulta na base `OU=GTE,OU=SEDU,OU=PMS,DC=SERRA,DC=LOCAL` quando `ENABLE_LDAP=True`.
* **Endpoints Internos (`/api/mapa-rede/` e `/api/mapa-rede/ping/`):** Camada intermediária em `zabbix_views.py` que protege o `ZABBIX_API_TOKEN` no backend e entrega JSON ao frontend.
* **Endpoint de Tutoriais (`/tutoriais/<slug>/salvar-progresso/`):** Recebe `POST` em JSON do simulador e salva o progresso do técnico no banco.

</details>

---

## 🤖 Prompt para Gerar Novos Módulos de Treinamento (IA)

<details>
<summary><strong>Clique para expandir e copiar o prompt padrão de criação de módulos JSON</strong></summary>

```text
Crie o conteúdo completo de um módulo de treinamento técnico para a equipe de TI da educação (GTE - Gerência de Tecnologia Educacional) seguindo ESTRITAMENTE o formato JSON abaixo.

Regras obrigatórias:
1. Responda APENAS com o JSON válido (sem textos antes ou depois).
2. Use apenas aspas duplas (") e booleanos em minúsculo (true/false).
3. No "guia", crie de 4 a 6 passos práticos e diretos. Quando fizer sentido, inclua:
  - "snippet": {"titulo": "...", "linguagem": "Texto Padrão ou CMD", "codigo": "..."} para comandos ou mensagens prontas de atendimento.
  - "callout": {"tipo": "dica" | "ouro" | "excecao", "titulo": "...", "texto": "..."} para alertas ou regras importantes.
4. No "simulador", crie uma situação realista envolvendo atendimento a escolas ou infraestrutura de TI, com 3 a 4 etapas progressivas de decisão.
  - Cada etapa deve ter 3 ou 4 alternativas em "opcoes", sendo apenas UMA com "correta": true.
  - Nas opções incorretas, explique no "feedback" o erro técnico/procedimental e qual seria a conduta certa.
  - Na opção correta, preencha "reacao_cliente" com a resposta do solicitante ou do sistema dando continuidade à história.
  - Se uma etapa envolver analisar uma tela, você pode incluir "artefato" com "tipo": "chamado_glpi", "terminal_cmd", "sistema" ou "documento".

Estrutura JSON obrigatória:
{
  "guia": {
    "objetivo": "Resumo claro do objetivo do procedimento",
    "passos": [
      {
        "numero": 1,
        "titulo": "Título do passo",
        "descricao": "Explicação detalhada do que fazer",
        "itens": ["Subitem ou verificação 1", "Subitem 2"],
        "snippet": {
          "titulo": "Modelo de resposta ou comando",
          "linguagem": "Texto Padrão",
          "codigo": "Conteúdo copiável"
        },
        "callout": {
          "tipo": "ouro",
          "titulo": "Regra de Ouro",
          "texto": "Observação crítica"
        }
      }
    ]
  },
  "simulador": {
    "cliente_nome": "Nome fictício",
    "cliente_cargo": "Cargo (ex: Secretária Escolar, Diretor, Técnico)",
    "cliente_unidade": "Nome da escola ou setor",
    "cliente_avatar_iniciais": "AB",
    "canal": "WhatsApp GTE ou Chamado GLPI",
    "canal_icone": "bi-whatsapp",
    "tipo_interlocutor": "externo",
    "momento": "Dia da semana • Horário",
    "mensagem_inicial": "Fala inicial relatando o problema",
    "mensagem_tipo": "fala",
    "contexto_extra": "",
    "etapas": [
      {
        "id": 1,
        "titulo": "Título da etapa de decisão",
        "situacao": "Pergunta ou desafio para o técnico decidir",
        "opcoes": [
          {
            "texto": "Conduta correta",
            "correta": true,
            "feedback": "Por que esta decisão está correta",
            "reacao_cliente": "Resposta do solicitante após essa ação"
          },
          {
            "texto": "Conduta incorreta 1",
            "correta": false,
            "feedback": "Por que isso está errado e o que deveria ser feito"
          }
        ]
      }
    ]
  }
}

TEMA DO MÓDULO A SER CRIADO: [ESCREVA AQUI O ASSUNTO — Ex: Diagnóstico de escola sem internet e abertura de chamado com a operadora]
```

</details>
