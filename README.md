#### Criando BD local ####
Abra o terminal do PostgreSQL (psql) ou a ferramenta de Query do pgAdmin logado com o usuário administrador (postgres) e execute os comandos abaixo para bater exatamente com o seu arquivo

-- 1. Cria o usuário com a senha do seu .env
CREATE USER agenda_gte_user WITH PASSWORD 'gte@123456';

-- 2. Cria o banco de dados definindo o seu usuário como dono
CREATE DATABASE agenda_gte OWNER agenda_gte_user;

-- 3. Concede todas as permissões no banco ao usuário
GRANT ALL PRIVILEGES ON DATABASE agenda_gte TO agenda_gte_user;

-- 4. Torna o usuário superusuário local (opcional, evita erros de permissão de schema)
ALTER USER agenda_gte_user WITH SUPERUSER;

#### Criar ambiente virtual ####
python -m venv venv
.\venv\Scripts\Activate.ps1
pip install -r requirements.txt

#### Carregar BD ####

python manage.py migrate

python manage.py loaddata nome_arquivo.json

#### Testar localmente ####
cd "D:\programação\Calendário GTE - Colocar na Rede"
.\venv\Scripts\Activate.ps1
python manage.py runserver

Acesse http://127.0.0.1:8000

#### BD NEON ####
DATABASE_URL=postgresql://neondb_owner:npg_xS1lrU0wDcfK@ep-divine-lake-bfcxrdvl-pooler.c-5.us-west-2.aws.neon.tech/neondb?sslmode=require&channel_binding=require

#### Comprimir css ####
npm run build:css


### Enviar Github ### 

git add .
git commit -m "Exclusao/ediçao de atribuiçoes"
git push

SECRET_KEY=l%=ml$zkeeo$ppj!*4el0ks@q2ev@y^7q9d#n=5q8(^-8+0w+g
DEBUG=True

# Configurações do SQL Server da Prefeitura
DB_ENGINE=mssql
DB_NAME=agenda_gte
DB_USER=seu_usuario_sql
DB_PASSWORD=sua_senha_sql
DB_HOST=172.21.X.X  # IP do servidor SQL Server da Serra ou localhost
DB_PORT=1433
DB_DRIVER=ODBC Driver 17 for SQL Server


# ==============================================================================
# Banco de dados (SQL Server / PostgreSQL Fallback)
# ==============================================================================

Substitua o bloco de configuração do banco de dados no seu config/settings.py para suportar tanto o SQL Server quanto conexões por DATABASE_URL:

DB_ENGINE_ENV = os.getenv('DB_ENGINE', 'mssql')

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

# ==============================================================================
# Prompt pronto para pedir à IA gerar o módulo
# ==============================================================================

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