#!/bin/bash
# =========================================================================
# ARQUIVO: /home/lbarosi/code/BINGO_SKARAB_AI/scripts/deploy.sh
# DESCRIÇÃO: Script de deploy da aplicação SKARAB BINGO via systemd
# ÚLTIMA MODIFICAÇÃO: 5 de fevereiro de 2026
# =========================================================================

set -e

ROOT_DIR="/home/lbaros/BAROSI/PYTHONIA/BINGO-PB/SKARAB_BINGO"
SERVICE_FILE="${ROOT_DIR}/skarab-bingo-ai.service"
SYSTEMD_TARGET="/etc/systemd/system/skarab-bingo-ai.service"

if [[ $EUID -ne 0 ]]; then
  echo "Este script precisa de sudo. Execute: sudo ./deploy.sh"
  exit 1
fi

echo "========================================"
echo "SKARAB BINGO - Deploy"
echo "========================================"

echo "- Copiando serviço systemd"
cp "${SERVICE_FILE}" "${SYSTEMD_TARGET}"

echo "- Recarregando systemd"
systemctl daemon-reload

echo "- Habilitando serviço"
systemctl enable skarab-bingo-ai

echo "- Iniciando serviço"
systemctl start skarab-bingo-ai

echo "- Status do serviço"
systemctl status skarab-bingo-ai --no-pager

echo "========================================"
echo "✅ Deploy concluído. Serviço rodando via Docker Compose"
echo "========================================"
