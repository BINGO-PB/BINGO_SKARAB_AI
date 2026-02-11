<!--
FILE: DEPLOYMENT.md
DESCRIPTION: Instruções de deploy e operação em produção do SKARAB BINGO AI.
LAST MODIFIED: 2026-02-11
-->
# BINGO SKARAB AI - Produção

## ✅ Status

- **Gunicorn**: Configurado com 4 workers
- **Nginx**: Integrado ao proxy reverso existente via JupyterHub
- **Rede**: Conectado à `jupyterhub-net` interna
- **HTTPS**: Suportado via certificado do proxy
- **Rota**: `/app/skarab-ai/` 

## 📍 Acesso

### ✅ Acesso Local (Recomendado - FUNCIONAL)
```bash
# HTTP via Docker port mapping (8600:5000)
http://localhost:8600
curl http://localhost:8600/

# HTTPS via Nginx (porta 8443)
https://localhost:8443/app/skarab-ai/
curl -k https://localhost:8443/app/skarab-ai/
```

### 📊 Portas Mapeadas
- **8600** → Flask (8600:5000) - ✅ Funcional
- **8443** → Nginx Central + JupyterHub (porta 8443) - ✅ Funcional

### Acesso Interno (Docker Network)
```bash
# Via container name (jupyterhub-net)
curl http://skarab-bingo-ai:5000/

# Via Nginx interno
curl https://150.165.37.54:8443/app/skarab-ai/
```


## 🔧 Configurações

### Gunicorn (server.py)
```bash
gunicorn \
  --workers=4 \
  --worker-class=sync \
  --bind=0.0.0.0:5000 \
  --timeout=120 \
  --access-logfile=- \
  --error-logfile=- \
  server:app
```

### Nginx (jupyterhub.conf)
```nginx
location /app/skarab-ai/ {
    proxy_pass http://skarab-bingo-ai:5000/;
    # WebSocket support + buffering off para streaming
}
```

### Nginx (skarab-ai.conf)
```nginx
location = /app/skarab-ai { return 301 /app/skarab-ai/; }
location /app/skarab-ai/ {
    proxy_set_header X-Script-Name /app/skarab-ai;
    proxy_set_header X-Forwarded-Prefix /app/skarab-ai;
    proxy_set_header X-Forwarded-Host $http_host;  # inclui :8443
    proxy_set_header X-Forwarded-Port 8443;
}
```

### Environment (.env)
```env
FLASK_ENV=production
FLASK_DEBUG=False
HOST=150.165.37.54
PORT=5000
GITHUB_TEAM=          # Vazio = sem restrição de grupo
REQUIRE_LOGIN=true
SECRET_KEY=change-me-in-production-with-strong-random-key
LOG_LEVEL=WARNING
```

## 📊 Monitoramento

### Logs
```bash
docker compose logs -f skarab-ai
docker exec proxy tail -f /var/log/nginx/access.log
```

### Status
```bash
docker compose ps
docker compose exec skarab-ai curl http://localhost:5000/
```

### Estatísticas
```bash
# Local
curl http://localhost:8600/stats

# Dentro da rede Docker
docker exec proxy curl http://skarab-bingo-ai:5000/stats
```

## 🚀 Deploy

```bash
cd docker
docker compose up -d --build
docker compose logs -f

# Acesso Local
http://localhost:8600
```

## ✨ Verificação Rápida

```bash
# Testar se está rodando
curl http://localhost:8600/

# Ver estatísticas
curl http://localhost:8600/stats

# Ver logs em tempo real
cd docker && docker compose logs -f skarab-ai
```

## 🔗 Endpoints

| Endpoint | Protocolo | Status |
|----------|-----------|--------|
| `http://localhost:8600` | HTTP | ✅ Funcional |
| `https://localhost:8443/app/skarab-ai/` | HTTPS | ✅ Configurado |
| `http://localhost:8600/stats` | HTTP | ✅ Funcional |
| `http://localhost:8600/warning` | HTTP | ✅ Funcional |
| `http://localhost:8600/ask` | HTTP | ✅ Funcional |
| JupyterHub | HTTPS 8443 | ✅ Funcional |

## ⚠️ Notas Importantes

1. **localhost:8600** - Acesso HTTP local direto (recomendado para desenvolvimento)
2. **localhost:8443/app/skarab-ai/** - Acesso HTTPS via Nginx (para testes)
3. Porta **8443** → Nginx Central + JupyterHub
4. Container está pronto para produção
5. Use `docker compose logs` para troubleshooting

## 📝 Arquivos

- [docker-compose.yml](../docker-compose.yml) - Orquestração
- [Dockerfile](../Dockerfile) - Build com gunicorn
- [AI_agent/.env](../AI_agent/.env) - Configurações
- [AI_agent/requirements.txt](../AI_agent/requirements.txt) - Dependências
- [nginx/bingo-ai.conf](nginx/bingo-ai.conf) - Referência de rota (integrada em jupyterhub.conf)

## 🔐 Segurança

1. ✅ `SECRET_KEY` em produção (trocar valor)
2. ✅ `FLASK_DEBUG=False`
3. ✅ `REQUIRE_LOGIN=true`
4. ✅ HTTPS obrigatório
5. ✅ GitHub OAuth integrado
6. ⏳ Rate limiting (TODO)
7. ⏳ CORS refinar (TODO)
