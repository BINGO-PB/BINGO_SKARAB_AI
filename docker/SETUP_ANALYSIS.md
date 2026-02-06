# 🔍 Análise - NGINX + SKARAB AI

## ⚠️ Problemas Identificados

### 1. **docker-compose SKARAB - Porta 443 em Conflito**
- **Arquivo**: [docker/docker-compose.yml](../docker/docker-compose.yml)
- **Problema**: 
  ```yaml
  ports:
    - "8600:5000"
    - "443:443"  # ❌ Conflita com nginx-proxy na porta 443!
  ```
- **Explicação**: A app Flask não precisa expor 443 (não tem SSL). Nginx faz todo proxy SSL.
- **Solução**: Remover `- "443:443"`, manter apenas `8600:5000`

### 2. **docker-compose SKARAB - Healthcheck com HTTPS**
- **Arquivo**: [docker/docker-compose.yml](../docker/docker-compose.yml)
- **Problema**: 
  ```yaml
  healthcheck:
    test: ["CMD", "curl", "-f", "https://localhost/"]  # ❌ HTTP não HTTPS!
  ```
- **Explicação**: App roda em HTTP (5000), nginx converte para HTTPS
- **Solução**: Trocar para `http://localhost:5000/`

### 3. **APP Flask - Recebe requisições sem contexto de HTTPS**
- **Arquivo**: [AI_agent/server.py](../AI_agent/server.py)
- **Problema**: Quando nginx proxy reverso converte HTTPS → HTTP interno, a app não sabe que é HTTPS
- **Solução**: Adicionar headers `X-Forwarded-Proto` no nginx (✅ já está) e configurar Flask para confiar

### 4. **APP Flask - Route "/" retorna HTML**
- **Esperado**: `/` retorna HTML (ok para browser)
- **Healthcheck nginx**: Tenta `GET /hub/` esperando status 200
- **Atual**: Nginx healthcheck tenta `GET /` → HTML (deveria ser 200, está ok)

---

## ✅ Configuração Esperada

### Externa (usuário)
```
https://150.165.37.54:443/api/bingo-skarab-ai/
                        └─→ NGINX (nginx-proxy)
                            └─→ HTTP rotas internas
```

### Interna (containers - rede bingo)
```
Rota: /api/bingo-skarab-ai/
└─→ NGINX upstream: http://skarab-bingo-ai:5000/
    └─→ Flask app rodando em 0.0.0.0:5000
        ├─ GET /                  → HTML (index)
        ├─ POST /ask              → JSON
        ├─ GET /logs              → JSON
        ├─ GET /file_tree         → JSON
        └─ GET /stats             → JSON
```

---

## 🔧 Correções Necessárias

1. ✅ Remover porta 443 do SKARAB docker-compose
2. ✅ Corrigir healthcheck para HTTP
3. ✅ Validar nginx config está Ok
4. ✅ Testar conectividade entre nginx e app

---

## 📋 Checklist de Validação

- [ ] Criar rede bingo
- [ ] Gerar certificados SSL
- [ ] Iniciar nginx-central com sucesso
- [ ] Iniciar BINGO_SKARAB_AI com sucesso
- [ ] Testar conectividade interna: `docker compose exec nginx curl http://skarab-bingo-ai:5000/`
- [ ] Testar rota externa: `curl https://150.165.37.54/api/bingo-skarab-ai/`
- [ ] Verificar headers X-Forwarded-*

