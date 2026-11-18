# Agenda GTE

Django web app. GTE / SEDU — Prefeitura da Serra. Team agenda, assessoramento log, xlsx reports, Zabbix network map, training tutorials + simulator.

## Stack
- Backend: Python 3, Django `>=5.2`, DRF `>=3.18.3`, Gunicorn, WhiteNoise
- Frontend: Tailwind `v4.3.4` (`src/tw.css` → `static/css/tailwind.css`), Bootstrap 5, Bootstrap Icons (`bi-*`), HTMX (`django-htmx`)
- DB: PostgreSQL (local/Neon) or SQL Server (Prefeitura), switch by `DB_ENGINE`
- Libs: `openpyxl`, `requests`, `psycopg[binary]`, `mssql-django`, `pyodbc`, `dj-database-url`, `python-dotenv`, `django-python3-ldap`
- Integrations: Zabbix JSON-RPC, LDAP/AD `SERRA.LOCAL`

## Commands
```powershell
python -m venv venv
.\venv\Scripts\Activate.ps1
pip install -r requirements.txt
python manage.py migrate
python manage.py loaddata nome_arquivo.json
npm install
npm run build:css
python manage.py runserver
```
- Dev URL: `http://127.0.0.1:8000`
- Windows/PowerShell dev env
- Edit `src/tw.css` → run `npm run build:css` BEFORE commit
- Deploy: `npm run build:css`, `git add .`, `git commit -m "msg"`, `git push`

## Env (`.env`, never commit)
- `SECRET_KEY`, `DEBUG`
- `DB_ENGINE`: `postgres` (use `DATABASE_URL`) or `mssql` (default in settings)
- mssql: `DB_NAME`, `DB_USER`, `DB_PASSWORD`, `DB_HOST`, `DB_PORT` (1433), `DB_DRIVER` (`ODBC Driver 17 for SQL Server`)
- `ZABBIX_URL`, `ZABBIX_API_TOKEN`
- `ENABLE_LDAP` (False in dev)
- `config/settings.py`: `DB_ENGINE=mssql` → mssql, `TrustServerCertificate=yes`. Else `DATABASE_URL` → `dj_database_url.config(conn_max_age=600, conn_health_checks=True, ssl_require=True)`

## Layout
- Apps: `agenda` (core), `funcionarios`
- `agenda/services/zabbix_service.py`: Zabbix client, `requests.Session()`, `Bearer` auth. Methods: `map.get`, `host.get`, `trigger.get`, `image.get`, `item.get`, `script.execute`
- `zabbix_views.py`: proxy endpoints `/api/mapa-rede/`, `/api/mapa-rede/ping/`. Keep `ZABBIX_API_TOKEN` backend-only
- `relatorios.py`, `relatorio_assessoramento.py`: `openpyxl` xlsx (multi-sheet, filters, charts)
- `agenda/tutoriais_data.py`: seed `CATEGORIAS_TUTORIAIS`, `TUTORIAIS`
- `/tutoriais/<slug>/salvar-progresso/`: POST JSON from simulator → save `ProgressoTutorial`
- `calendario_mes.html`, `admin_views.py`: month calendar + holidays (school calendar EMEF/EMEFTI 2026 Serra)
- LDAP: `172.21.0.12:389`, base `OU=GTE,OU=SEDU,OU=PMS,DC=SERRA,DC=LOCAL`, only if `ENABLE_LDAP=True`

## Models: `funcionarios.models`
- `Atribuicao`: `nome` unique
- `Funcionario`:
  - `user` OneToOne(`AUTH_USER_MODEL`, SET_NULL, related `funcionario`)
  - `nome`, `cargo`, `turno` (`matutino`/`vespertino`/`integral`, default `integral`)
  - `atribuicoes` M2M(`Atribuicao`)
  - `dia_aniversario` (1–31), `mes_aniversario` (1–12): both set or both empty. `clean()` validates day vs month (leap-year ref 2024)
  - `ativo`
  - props: `primeiro_nome`, `primeiro_segundo_nome`, `iniciais` (fallback `GT`), `aniversario_formatado` (`DD/MM` or `—`), `lista_atribuicoes`
  - `lista_atribuicoes` uses `.all()` → respects `prefetch_related("atribuicoes")`. Use in list views, avoid N+1

## Models: `agenda.models`
- `TipoAtividade`: `nome` unique, `categoria` (`atividade`/`afastamento`), `cor`, `cor_texto` (hex). `e_afastamento` prop. Afastamento (abono, férias, TRE, atestado) NOT counted as task, shown in team status by type name
- `Atividade`:
  - `funcionario` FK CASCADE, nullable. Null = global holiday/event
  - `tipo` FK PROTECT
  - `data_inicio` (indexed), `data_fim` (nullable = one day; `clean()` rejects fim < inicio)
  - `local`, `descricao`, `concluida` (visit/assessoramento done), `criado_em`
  - Index `atividade_periodo_idx` (`data_inicio`, `data_fim`)
- `ObservacaoGeral`: `data` unique, `texto`
- `LogSistema`: `usuario` FK SET_NULL, `acao` (`CRIACAO`/`EDICAO`/`EXCLUSAO`/`AUTH`), `modelo`, `descricao`, `data_hora` indexed
- `CalendarioEscolarUpload`: `ano` unique, `arquivo_pdf` → `calendarios/`
- `ReservaSala`: `solicitante`, `titulo`, `data`, `hora_inicio`, `hora_fim`, `observacao`
- `OpcaoAssessoramento`: `categoria` (`demanda`/`origem`), `nome`, `ordem`, `ativo`. Unique (`categoria`, `nome`). Inactive hidden from new forms, old answers kept
- `RespostaAssessoramento`: `usuario` FK SET_NULL, `unidade`, `data`, `origem`, `demandas` JSON list, `outro`. `descricao_texto` prop merges `demandas` + `outro`; drops items starting `outras demandas` (casefold) if `outro` filled
- `CategoriaTutorial`: `nome` unique, `slug` unique (auto `slugify(nome)` on save), `icone` (default `bi-folder`), `ordem`
- `TutorialModulo`: `numero`, `slug` unique, `titulo`, `subtitulo`, `resumo`, `categoria` FK PROTECT, `icone`, `nivel`, `tempo_estimado`, `tags` JSON, `guia` JSON, `simulador` JSON, `ativo`. `to_dict()` serializes for frontend
- `ProgressoTutorial`: `usuario` FK CASCADE, `tutorial_slug`, `concluido`, `melhor_percentual`, `ultimo_percentual`, `acertos` (1st try), `total_etapas`, `tentativas`. Unique (`usuario`, `tutorial_slug`)
- `garantir_tutoriais_iniciais()`: if `TutorialModulo` empty → import from `agenda/tutoriais_data.py` via `get_or_create`. Idempotent

## Tutorial JSON schema (`guia` / `simulador`)
- Module = JSON only, no extra text. Double quotes, lowercase `true`/`false`
- `guia`: `objetivo`, `passos[]` (4–6): `numero`, `titulo`, `descricao`, `itens[]`, optional `snippet` {`titulo`, `linguagem`, `codigo`}, optional `callout` {`tipo`: `dica`|`ouro`|`excecao`, `titulo`, `texto`}
- `simulador`: `cliente_nome`, `cliente_cargo`, `cliente_unidade`, `cliente_avatar_iniciais`, `canal`, `canal_icone` (`bi-*`), `tipo_interlocutor`, `momento`, `mensagem_inicial`, `mensagem_tipo`, `contexto_extra`, `etapas[]` (3–4)
- `etapas[]`: `id`, `titulo`, `situacao`, `opcoes[]` (3–4, exactly ONE `correta: true`)
- `opcoes[]`: `texto`, `correta`, `feedback`, `reacao_cliente` (correct only). Wrong feedback = explain error + right action
- Optional `artefato.tipo`: `chamado_glpi`|`terminal_cmd`|`sistema`|`documento`
- Scenario: realistic school/IT infra support

## Conventions
- UI + data language: pt-BR
- Template: Tailwind utility + Bootstrap modals/tabs/icons; HTMX for partial updates
- Never expose Zabbix token to frontend
- Never commit `.env`
- Prefetch M2M in list views
