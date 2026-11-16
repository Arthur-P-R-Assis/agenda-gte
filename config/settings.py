"""
Django settings for config project.

Versão otimizada para produção (Render + Neon).
Principais mudanças em relação à versão anterior:
  - Conexão com o banco: conn_health_checks, connect_timeout e suporte ao pooler do Neon
  - Sessões sem ida ao banco (signed_cookies) ou cached_db quando houver Redis
  - Cache configurável (Redis opcional, LocMem como fallback)
  - ENABLE_LDAP agora é False por padrão (evita timeout no Render)
  - Timeouts de LDAP e logging menos verboso
  - GZip, cabeçalhos de proxy HTTPS e CSRF_TRUSTED_ORIGINS para o Render
"""

from pathlib import Path
import os
import warnings

import dj_database_url
from dotenv import load_dotenv

# Build paths inside the project like this: BASE_DIR / 'subdir'.
BASE_DIR = Path(__file__).resolve().parent.parent

load_dotenv(BASE_DIR / '.env')


def _env_bool(nome, padrao=False):
    valor = os.getenv(nome)
    if valor is None:
        return padrao
    return valor.strip().lower() in ('true', '1', 't', 'yes', 'y', 'on')


# SECURITY WARNING: don't run with debug turned on in production!
DEBUG = _env_bool('DEBUG', False)

# SECURITY WARNING: keep the secret key used in production secret!
SECRET_KEY = os.getenv('SECRET_KEY')
if not SECRET_KEY:
    SECRET_KEY = 'django-insecure-chave-temporaria-local'
    if not DEBUG:
        warnings.warn(
            "SECRET_KEY não definida: usando chave insegura. "
            "Defina a variável de ambiente SECRET_KEY no Render.",
            RuntimeWarning,
        )

# Hosts autorizados (incluindo Render)
allowed_hosts_env = os.getenv('ALLOWED_HOSTS', '')
ALLOWED_HOSTS = [host.strip() for host in allowed_hosts_env.split(',') if host.strip()]
if not ALLOWED_HOSTS:
    ALLOWED_HOSTS = ['.onrender.com', 'localhost', '127.0.0.1']

# O Render injeta RENDER_EXTERNAL_HOSTNAME automaticamente
RENDER_EXTERNAL_HOSTNAME = os.getenv('RENDER_EXTERNAL_HOSTNAME')
if RENDER_EXTERNAL_HOSTNAME and RENDER_EXTERNAL_HOSTNAME not in ALLOWED_HOSTS:
    ALLOWED_HOSTS.append(RENDER_EXTERNAL_HOSTNAME)

csrf_env = os.getenv('CSRF_TRUSTED_ORIGINS', '')
CSRF_TRUSTED_ORIGINS = [o.strip() for o in csrf_env.split(',') if o.strip()]
if RENDER_EXTERNAL_HOSTNAME:
    CSRF_TRUSTED_ORIGINS.append(f'https://{RENDER_EXTERNAL_HOSTNAME}')


# Application definition

INSTALLED_APPS = [
    # Django
    'django.contrib.admin',
    'django.contrib.auth',
    'django.contrib.contenttypes',
    'django.contrib.sessions',
    'django.contrib.messages',
    'django.contrib.staticfiles',

    # Terceiros
    'rest_framework',  # remova se não for usado (e tire do requirements.txt)
    'django_htmx',
    'django_python3_ldap',  # Autenticação Active Directory

    # Aplicações do projeto
    'funcionarios',
    'agenda',
]

ZABBIX_URL = os.getenv("ZABBIX_URL", "https://noc.serra.es.gov.br/api_jsonrpc.php")
ZABBIX_API_TOKEN = os.getenv(
    "ZABBIX_API_TOKEN",
    "e4dd7e15e44f7f23a9c04bb6f5aff4e040433f6b685520e9eee707e60fb1d587",
)
ZABBIX_MAP_ID = os.getenv("ZABBIX_MAP_ID", "7")

MIDDLEWARE = [
    'django.middleware.security.SecurityMiddleware',
    'whitenoise.middleware.WhiteNoiseMiddleware',  # Serve arquivos estáticos em produção
    'django.contrib.sessions.middleware.SessionMiddleware',
    'django_htmx.middleware.HtmxMiddleware',
    'django.middleware.common.CommonMiddleware',
    'django.middleware.csrf.CsrfViewMiddleware',
    'django.contrib.auth.middleware.AuthenticationMiddleware',
    'django.contrib.messages.middleware.MessageMiddleware',
    'django.middleware.clickjacking.XFrameOptionsMiddleware',
]

# Compressão das respostas dinâmicas (HTML). Desligue com ENABLE_GZIP=False
# se a sua camada de proxy/CDN já comprime.
if _env_bool('ENABLE_GZIP', True):
    MIDDLEWARE.insert(0, 'django.middleware.gzip.GZipMiddleware')

ROOT_URLCONF = 'config.urls'

TEMPLATES = [
    {
        'BACKEND': 'django.template.backends.django.DjangoTemplates',
        'DIRS': [BASE_DIR / 'templates'],
        'APP_DIRS': True,
        'OPTIONS': {
            'context_processors': [
                'django.template.context_processors.request',
                'django.contrib.auth.context_processors.auth',
                'django.contrib.messages.context_processors.messages',
            ],
        },
    },
]

WSGI_APPLICATION = 'config.wsgi.application'


# ==============================================================================
# Banco de dados (Render/Neon via DATABASE_URL; fallback local via .env)
# ==============================================================================

DATABASE_URL_ENV = os.getenv('DATABASE_URL')

if DATABASE_URL_ENV:
    DATABASES = {
        'default': dj_database_url.config(
            default=DATABASE_URL_ENV,
            conn_max_age=600,       # reaproveita conexões (evita novo handshake TLS a cada request)
            conn_health_checks=True,# descarta conexão morta (Neon suspende o compute por inatividade)
            ssl_require=True,
        )
    }
    
    # Opções de conexão e Keep Alive para manter a ligação ao Neon estável
    options = DATABASES['default'].setdefault('OPTIONS', {})
    options['connect_timeout'] = 10
    options['keepalives'] = 1
    options['keepalives_idle'] = 30
    options['keepalives_interval'] = 10
    options['keepalives_count'] = 5

    # Com a string "pooled" do Neon (host com "-pooler", PgBouncer em modo transaction),
    # cursores server-side não funcionam (usados por dumpdata/iterator()).
    if '-pooler' in DATABASE_URL_ENV:
        DATABASES['default']['DISABLE_SERVER_SIDE_CURSORS'] = True
else:
    DATABASES = {
        'default': {
            'ENGINE': 'django.db.backends.postgresql',
            'NAME': os.getenv('DB_NAME', 'agenda_gte'),
            'USER': os.getenv('DB_USER', 'agenda_gte_user'),
            'PASSWORD': os.getenv('DB_PASSWORD', 'gte@123456'),
            'HOST': os.getenv('DB_HOST', 'localhost'),
            'PORT': os.getenv('DB_PORT', '5432'),
        }
    }


# ==============================================================================
# Cache e sessões
# ==============================================================================
# Sem REDIS_URL: cache em memória (por processo) e sessões em cookie assinado
# (zero consultas ao banco por requisição; o usuário ainda é buscado 1x).
# Com REDIS_URL (ex.: Key Value do Render; requer o pacote `redis`):
# cache compartilhado entre workers e sessões "cached_db".
# Para forçar outro motor: defina SESSION_ENGINE no ambiente.

REDIS_URL = os.getenv('REDIS_URL')

if REDIS_URL:
    CACHES = {
        'default': {
            'BACKEND': 'django.core.cache.backends.redis.RedisCache',
            'LOCATION': REDIS_URL,
        }
    }
    _SESSION_PADRAO = 'django.contrib.sessions.backends.cached_db'
else:
    CACHES = {
        'default': {
            'BACKEND': 'django.core.cache.backends.locmem.LocMemCache',
            'LOCATION': 'agenda-gte',
        }
    }
    _SESSION_PADRAO = 'django.contrib.sessions.backends.signed_cookies'

SESSION_ENGINE = os.getenv('SESSION_ENGINE', _SESSION_PADRAO)


# Password validation

AUTH_PASSWORD_VALIDATORS = [
    {
        'NAME': 'django.contrib.auth.password_validation.MinimumLengthValidator',
    },
]


# Internationalization

LANGUAGE_CODE = 'pt-br'

TIME_ZONE = 'America/Sao_Paulo'

USE_I18N = True

USE_TZ = True


# Static files (CSS, JavaScript, Images)

STATIC_URL = 'static/'
STATICFILES_DIRS = [BASE_DIR / "static"]
STATIC_ROOT = BASE_DIR / 'staticfiles'

STORAGES = {
    "default": {
        "BACKEND": "django.core.files.storage.FileSystemStorage",
    },
    "staticfiles": {
        "BACKEND": "whitenoise.storage.CompressedManifestStaticFilesStorage",
    },
}

MEDIA_URL = 'media/'
MEDIA_ROOT = BASE_DIR / 'media'


# ==============================================================================
# Segurança / proxy (Render termina o HTTPS e repassa ao Django via HTTP)
# ==============================================================================

if not DEBUG:
    SECURE_PROXY_SSL_HEADER = ('HTTP_X_FORWARDED_PROTO', 'https')
    SESSION_COOKIE_SECURE = True
    CSRF_COOKIE_SECURE = True


# Email

EMAIL_BACKEND = 'django.core.mail.backends.console.EmailBackend'


# ==============================================================================
# CONFIGURAÇÕES DO ACTIVE DIRECTORY (django-python3-ldap)
# ==============================================================================
# IMPORTANTE: agora o padrão é False. O servidor LDAP (172.21.0.12) é um IP
# privado, inacessível a partir do Render: com LDAP ligado, cada login ficaria
# esperando o timeout de rede. Na rede interna / máquina local, defina
# ENABLE_LDAP=True no .env.

ENABLE_LDAP = _env_bool('ENABLE_LDAP', False)

if ENABLE_LDAP:
    LDAP_AUTH_URL = os.getenv("LDAP_AUTH_URL", "ldap://172.21.0.12:389")
    LDAP_AUTH_ACTIVE_DIRECTORY_DOMAIN = "SERRA.LOCAL"
    LDAP_AUTH_FORMAT_USERNAME = "django_python3_ldap.utils.format_username_active_directory_principal"

    LDAP_AUTH_CONNECTION_USERNAME = os.getenv("LDAP_BIND_USER", "sandro.angeli")
    LDAP_AUTH_CONNECTION_PASSWORD = os.getenv("LDAP_BIND_PASSWORD")

    # Timeouts curtos: se o AD estiver inalcançável, falha rápido e cai no ModelBackend
    LDAP_AUTH_CONNECT_TIMEOUT = 5
    LDAP_AUTH_RECEIVE_TIMEOUT = 10

    LDAP_AUTH_SEARCH_BASE = "OU=GTE,OU=SEDU,OU=PMS,DC=SERRA,DC=LOCAL"
    LDAP_AUTH_OBJECT_CLASS = "user"

    LDAP_AUTH_USER_FIELDS = {
        "username": "sAMAccountName",
        "first_name": "givenName",
        "last_name": "sn",
        "email": "mail",
    }

    LDAP_AUTH_USER_LOOKUP_FIELDS = ("username",)

    # Os backends "ComFuncionario" carregam o usuário já com o Funcionario
    # (select_related), economizando uma consulta por requisição (sidebar).
    AUTHENTICATION_BACKENDS = (
        'agenda.backends.LDAPBackendComFuncionario',
        'agenda.backends.BackendComFuncionario',
    )
else:
    # Fora da rede / No Render: usa apenas a autenticação nativa do banco de dados do Django
    AUTHENTICATION_BACKENDS = (
        'agenda.backends.BackendComFuncionario',
    )

LOGGING = {
    "version": 1,
    "disable_existing_loggers": False,
    "handlers": {
        "console": {
            "level": "DEBUG",
            "class": "logging.StreamHandler",
        },
    },
    "loggers": {
        "django_python3_ldap": {
            "handlers": ["console"],
            # Use LDAP_LOG_LEVEL=DEBUG apenas quando precisar depurar o login via AD
            "level": os.getenv("LDAP_LOG_LEVEL", "WARNING"),
        },
    },
}
