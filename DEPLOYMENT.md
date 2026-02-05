# BINGO SKARAB AI - Produção

## ✅ Status

- **Gunicorn**: Configurado com 4 workers
- **Nginx**: Integrado ao proxy reverso existente via JupyterHub
- **Rede**: Conectado à `jupyterhub-net` interna
- **HTTPS**: Suportado via certificado do proxy
- **Rota**: `/api/bingo-ai/` 

## 📍 Acesso

### ✅ Acesso Local (Recomendado)
```bash
# HTTP via Docker port mapping (8600:5000) - FUNCIONAL
http://localhost:8600
curl http://localhost:8600/
```

### Acesso Externo (Opcional - Requer Nginx)
```bash
# Via Nginx proxy (requer configuração e nginx container rodando)
# Atualmente não funciona - use localhost:8600 como alternativa
curl http://skarab-bingo-ai:5000/ # (interno, rede Docker)
```

### Status
- ✅ **localhost:8600** - Funcional (acesso local direto)
- ⚠️ **IP externo** - Requer configuração adicional do nginx
- ✅ **Container interno** - Acessível via jupyterhub-net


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
location /api/bingo-ai/ {
    proxy_pass http://skarab-bingo-ai:5000/;
    # WebSocket support + buffering off para streaming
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

| Endpoint | Status |
|----------|--------|
| `http://localhost:8600` | ✅ Funcional |
| `http://localhost:8600/` | ✅ Web UI |
| `http://localhost:8600/stats` | ✅ Métricas |
| `http://localhost:8600/warning` | ✅ Warning modal |
| `http://localhost:8600/ask` | ✅ API questions |

## ⚠️ Notas Importantes

1. **localhost:8600** é o acesso **local recomendado** e funcional
2. Acesso via IP externo requer configuração adicional do nginx/proxy
3. O container está pronto para produção e funcional
4. Use `docker compose logs` para troubleshooting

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

