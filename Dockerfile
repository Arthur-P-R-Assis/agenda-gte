# Imagem oficial Python enxuta
FROM python:3.12-slim

# Evita a criação de ficheiros .pyc e garante saída de logs sem buffer
ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1

# Diretório de trabalho no contentor
WORKDIR /app

# Instalação de dependências essenciais do sistema
RUN apt-get update && apt-get install -y --no-install-recommends \
    libpq-dev \
    gcc \
    && rm -rf /var/lib/apt/lists/*

# Instalação das dependências do Python
COPY requirements.txt /app/
RUN pip install --upgrade pip && \
    pip install --no-cache-dir -r requirements.txt

# Cópia do código da aplicação
COPY . /app/

# Exposição da porta padrão
EXPOSE 8000

# Arranque da aplicação com o Gunicorn
CMD ["gunicorn", "config.wsgi:application", "--bind", "0.0.0.0:8000", "--workers", "3"]