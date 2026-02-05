#!/bin/bash

# Script de configuração do ambiente SKARAB BINGO com Conda

set -e

echo "========================================"
echo "SKARAB BINGO - Setup do Ambiente"
echo "========================================"

# Verificar se conda está disponível
if ! command -v conda &> /dev/null; then
    echo "❌ Conda não foi encontrado. Por favor, instale conda primeiro."
    exit 1
fi

echo "✓ Conda encontrado"

# Criar/ativar ambiente conda
ENV_NAME="SKARAB_AI"
echo ""
echo "Criando/atualizando ambiente conda: $ENV_NAME"

# Verificar se o ambiente já existe
if conda env list | grep -q "^$ENV_NAME "; then
    echo "✓ Ambiente $ENV_NAME já existe. Atualizando..."
    conda activate $ENV_NAME
else
    echo "Criando novo ambiente $ENV_NAME com Python 3.9..."
    conda create -n $ENV_NAME python=3.9 -y
    conda activate $ENV_NAME
fi

echo "✓ Ambiente ativo: $ENV_NAME"

# Instalar dependências
echo ""
echo "Instalando dependências Python..."
cd AI_agent
pip install --upgrade pip setuptools wheel
pip install -r requirements.txt

echo "✓ Dependências instaladas com sucesso"

# Criar diretório de logs
echo ""
echo "Criando diretórios necessários..."
mkdir -p logs
mkdir -p templates/assets

echo "✓ Diretórios criados"

# Mensagem final
echo ""
echo "========================================"
echo "✅ Setup concluído com sucesso!"
echo "========================================"
echo ""
echo "Para executar o servidor:"
echo "  1. conda activate $ENV_NAME"
echo "  2. cd AI_agent"
echo "  3. python server.py"
echo ""
echo "Depois acesse: http://localhost:5000"
echo ""
echo "Para usar Docker:"
echo "  docker-compose up -d"
echo "  Acesse: http://localhost:8600"
echo ""
