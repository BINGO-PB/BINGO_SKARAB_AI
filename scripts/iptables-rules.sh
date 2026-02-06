#!/bin/bash
# Script para configurar regras de firewall para BINGO SKARAB AI
# Porta 8600 deve estar acessível externamente

echo "Configurando regras de firewall para porta 8600..."

# Permite tráfego na porta 8600
sudo iptables -C INPUT -p tcp --dport 8600 -j ACCEPT 2>/dev/null || \
    sudo iptables -I INPUT -p tcp --dport 8600 -j ACCEPT

# Permite tráfego na chain DOCKER-USER
sudo iptables -C DOCKER-USER -p tcp --dport 8600 -j ACCEPT 2>/dev/null || \
    sudo iptables -I DOCKER-USER -p tcp --dport 8600 -j ACCEPT

sudo iptables -C DOCKER-USER -i enp5s0 -p tcp --dport 8600 -j ACCEPT 2>/dev/null || \
    sudo iptables -I DOCKER-USER -i enp5s0 -p tcp --dport 8600 -j ACCEPT

echo "Regras de firewall configuradas com sucesso!"
echo "Porta 8600 está acessível em 150.165.37.54:8600"
