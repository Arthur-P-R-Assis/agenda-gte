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

#### Comprimir css ####
npm run build:css


### Enviar Github ### 

git add .
git commit -m "Resolvendo bug do modal de visita tecnica assessorada"
git push