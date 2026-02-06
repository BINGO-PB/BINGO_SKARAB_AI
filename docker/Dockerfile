# =========================================================================
# ARQUIVO: /home/lbarosi/code/BINGO_SKARAB_AI/docker/Dockerfile
# DESCRIÇÃO: Dockerfile para build da aplicação Python Flask SKARAB BINGO AI
# ÚLTIMA MODIFICAÇÃO: 5 de fevereiro de 2026
# =========================================================================

FROM python:3.12-slim

WORKDIR /app

# Install system dependencies
RUN apt-get update && apt-get install -y \
    curl \
    git \
    build-essential \
    && rm -rf /var/lib/apt/lists/*

# Copy requirements and install Python dependencies
COPY AI_agent/requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# Copy application files
COPY AI_agent/ /app/AI_agent/
COPY bitstream/ /app/bitstream/
COPY src/ /app/src/
COPY Nota_tecnica_SKARAB/ /app/Nota_tecnica_SKARAB/

# Create logs directory
RUN mkdir -p /app/logs

# Change to AI_agent directory
WORKDIR /app/AI_agent

# Expose port
EXPOSE 5000

# Run the application with gunicorn
CMD ["gunicorn", "--workers=4", "--worker-class=sync", "--bind=0.0.0.0:5000", "--timeout=120", "--access-logfile=-", "--error-logfile=-", "server:app"]
