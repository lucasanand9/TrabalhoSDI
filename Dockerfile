# Usa uma versão oficial e leve do Python
FROM python:3.12-slim

# Define a pasta de trabalho lá dentro
WORKDIR /app

# Copia os requisitos e instala as bibliotecas
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# Copia o seu script para dentro do container
COPY script.py .

# O comando que o Docker vai rodar quando ligar
CMD ["python", "-u", "script.py"]