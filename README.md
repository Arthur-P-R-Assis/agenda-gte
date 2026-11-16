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
git commit -m "Nova versao de atribuiçoes"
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