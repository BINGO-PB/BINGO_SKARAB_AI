# BINGO SKARAB AI - Produção

## ✅ Status

- **Gunicorn**: Configurado com 4 workers
- **Nginx**: Integrado ao proxy reverso existente via JupyterHub
- **Rede**: Conectado à `jupyterhub-net` interna
- **HTTPS**: Suportado via certificado do proxy
- **Rota**: `/api/bingo-ai/` 

## 📍 Acesso

### Local (Host)
```bash
# HTTP via Docker port mapping (8600:5000)
http://localhost:8600
curl http://localhost:8600/

# HTTPS via proxy nginx (requer acesso externo)
https://150.165.37.54:8443/api/bingo-ai/
```

### Dentro Docker Network (jupyterhub-net)
```bash
# Via hostname (interno)
curl http://skarab-bingo-ai:5000/

# Via proxy nginx (interno)
curl https://150.165.37.54/api/bingo-ai/
```

### Status da Integração
- ✅ **localhost:8600** - Funcional (acesso local direto)
- ✅ **Proxy interno** - Container acessível via jupyterhub-net
- ✅ **Nginx routing** - Rota `/api/bingo-ai/` configurada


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

# Acesso
# http://localhost:8600
```

## 🔗 Endpoints

| Endpoint | Acesso | Status |
|----------|--------|--------|
| `http://localhost:8600` | Host local | ✅ Funcional |
| `http://localhost:8600/api/stats` | Métricas | ✅ Funcional |
| `http://localhost:8600/warning` | Warning modal | ✅ Funcional |
| Via proxy Nginx | Rede interna | ✅ Configurado |

## ⚠️ TODO

- [ ] Modal de warning.md na inicialização
- [ ] Métrica de tokens/acessos no topo
- [ ] Reorganizar em pasta `docker/`
- [ ] License file (BINGO Collaboration + autores)
- [ ] Textos públicos em inglês
- [ ] Generate strong SECRET_KEY para produção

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

