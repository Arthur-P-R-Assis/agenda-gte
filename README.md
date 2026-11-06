cd "D:\programação\Calendário GTE"
.\venv\Scripts\Activate.ps1
python manage.py runserver
http://127.0.0.1:8000

#### Atualizar o github ####
git add .
git commit -m "Atualização visual dashboard"
git push

npm run build:css

#### Exportar BD ####
python manage.py dumpdata --exclude contenttypes --exclude auth.Permission -o dados.json  

python manage.py makemigrations; python manage.py migrate

postgresql://neondb_owner:npg_AFdV1OtSM2zp@ep-mute-firefly-b64443u0-pooler.c-2.sa-east-1.aws.neon.tech/neondb?sslmode=require&channel_binding=require

postgresql://neondb_owner:npg_xS1lrU0wDcfK@ep-divine-lake-bfcxrdvl-pooler.c-5.us-west-2.aws.neon.tech/neondb?sslmode=require&channel_binding=require


python manage.py migrate

python manage.py loaddata dados_migracao.json

> *"Este arquivo contém a estrutura inteira e o código do meu projeto Django (Calendário GTE). Analise o contexto para entender a relação entre os models, views, urls e templates. Em seguida, me confirme se entendeu a estrutura."*

📅 Agenda GTE

Sistema web desenvolvido sob medida em Django para o gerenciamento integrado de agendas, cronogramas de equipe, atribuições de funcionários, aniversários e auditoria de atividades para o ambiente educacional.

🚀 Principais Funcionalidades

Calendário Mensal Interativo: Visualização completa do mês com marcação colorida de atividades, identificação do dia atual e destaque automático para aniversariantes da equipe.

Agenda Diária: Acompanhamento detalhado das ocorrências e compromissos do dia, incluindo turnos, observações gerais do dia e gestão rápida de atividades.

Gestão de Funcionários: Cadastro completo de colaboradores com controle de cargos, turnos (integral/parcial), tags de atribuições customizáveis e permissões administrativas integradas.

Painel Administrativo (Painel Admin): Central de controle exclusiva para administradores com listagem de funcionários, criação de tipos de atividades personalizados e logs de auditoria do sistema.

Logs do Sistema: Rastreabilidade completa de todas as ações de criação, edição e exclusão realizadas pelos usuários no sistema.

Interface Moderna e Fluida: Desenvolvido com Bootstrap 5, componentes responsivos, ícones do Bootstrap Icons e seletores avançados via Tom Select.

🛠️ Tecnologias Utilizadas

Este projeto foi construído utilizando um ecossistema moderno e robusto:

Backend: Python 3.12 / Django 6.1

Frontend: HTML5, CSS3, Bootstrap 5

Interatividade: HTMX (para carregamento dinâmico sem recarregar a página) e Tom Select (para selects inteligentes)

Banco de Dados: SQLite (padrão de desenvolvimento)

⚙️ Como Executar o Projeto Localmente

Siga os passos abaixo para configurar e rodar o projeto na sua máquina:

1. Clonar o repositório ou abrir a pasta

Certifique-se de estar na pasta raiz do projeto clonado/criado.

2. Criar e ativar o Ambiente Virtual

No terminal (dentro da pasta do projeto), execute:

python -m venv venv


No Windows:

venv\Scripts\activate


No Linux / macOS:

source venv/bin/activate


3. Instalar as dependências

(Caso possua um arquivo requirements.txt, execute a instalação abaixo; caso contrário, certifique-se de que o Django e bibliotecas necessárias estejam instalados):

pip install -r requirements.txt


4. Executar as Migrações do Banco de Dados

Prepare o banco de dados local executando as migrações:

python manage.py makemigrations
python manage.py migrate


5. Criar um Superusuário (Administrador)

Para acessar o painel administrativo e gerenciar a equipe, crie uma conta de superusuário:

python manage.py createsuperuser


(Preencha o nome de usuário, e-mail e senha solicitados).

6. Iniciar o Servidor de Desenvolvimento

python manage.py runserver


Agora, abra o seu navegador e acesse: http://127.0.0.1:8000/

📂 Estrutura do Projeto

Calendário GTE/
│
├── agenda/              # App principal de rotas, views, modelos de atividades e logs
│   ├── migrations/      # Migrações do banco de dados
│   ├── views/           # Views divididas em módulos (atividades, admin, etc.)
│   ├── models.py        # Modelos de Atividade, TipoAtividade, LogSistema, ObservacaoGeral
│   ├── forms.py         # Formulários do sistema
│   └── utils.py         # Funções utilitárias (logs, verificação de admin)
│
├── funcionarios/        # App de gerenciamento de colaboradores e equipes
│   └── models.py        # Modelo Funcionario (cargos, turnos, aniversários)
│
├── config/              # Configurações globais do projeto Django (settings, urls, wsgi)
│
├── static/              # Arquivos estáticos (imagens, logotipos, CSS customizado)
│
├── templates/           # Templates HTML organizados por layout (agenda, painel, auth)
│
├── manage.py            # Utilitário de linha de comando do Django
└── README.md            # Documentação do Projeto


🔒 Permissões e Segurança

O sistema utiliza decoradores de autenticação (@login_required) e restrições por perfil (@user_passes_test baseado na função e_administrador).

Apenas usuários administradores têm permissão para gerenciar funcionários, alterar cargos, cadastrar novos tipos de atividades e visualizar o painel de auditoria de logs.

Desenvolvido para otimizar a rotina e o planejamento estratégico da equipe educacional.

Passo 1: Gerar o arquivo de BackupNo painel do administrador do seu sistema, clique no botão Backup JSON. Isso fará o download do arquivo backup_completo_gte_AAAA_MM_DD.json formatado e em UTF-8.   Passo 2: Preparar a nova base de dadosCom o arquivo .env apontando para o banco de dados novo (usando a conexão direta, sem o -pooler no host), execute no terminal:   Bash# 1. Cria a estrutura de tabelas
python manage.py migrate

# 2. Garante que o banco está limpo, sem usuários/dados de teste criados previamente
python manage.py flush --no-input
Passo 3: Importar o arquivo de BackupCom a base de dados limpa, importe o arquivo gerado:   Bashpython manage.py loaddata backup_completo_gte_AAAA_MM_DD.json
Passo 4: Ajustar os contadores de ID no PostgreSQL (Obrigatório)Após o loaddata concluir, acesse o SQL Editor no painel do Neon Console (ou da sua hospedagem PostgreSQL) e execute o script abaixo para sincronizar todas as sequences:   SQLDO $$
DECLARE
    r RECORD;
BEGIN
    FOR r IN (
        SELECT table_name, column_name, sequence_name
        FROM (
            SELECT 
                table_name, 
                column_name, 
                pg_get_serial_sequence(quote_ident(table_name), column_name) as sequence_name
            FROM information_schema.columns 
            WHERE table_schema = 'public'
        ) s
        WHERE sequence_name IS NOT NULL
    ) LOOP
        EXECUTE format('SELECT setval(%L, COALESCE((SELECT MAX(%I) FROM %I), 1))', r.sequence_name, r.column_name, r.table_name);
    END LOOP;
END $$;

Feito isso, a base de dados estará completamente restaurada, sincronizada e operacional para cadastros e acessos sem sobressaltos.