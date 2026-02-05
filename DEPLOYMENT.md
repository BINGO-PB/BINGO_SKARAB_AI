# BINGO SKARAB AI - Produção

## ✅ Status

- **Gunicorn**: Configurado com 4 workers
- **Nginx**: Integrado ao proxy reverso existente via JupyterHub
- **Rede**: Conectado à `jupyterhub-net` interna
- **HTTPS**: Suportado via certificado do proxy
- **Rota**: `/api/bingo-ai/` 

## 📍 Acesso

### Interno (Docker)
```bash
# Via rede jupyterhub-net
curl http://skarab-bingo-ai:5000/

# Através do proxy
curl https://150.165.37.54/api/bingo-ai/
```

### Externo
```bash
# Via HTTPS (porta mapeada 8443 → 443 do proxy)
curl -k https://150.165.37.54:8443/api/bingo-ai/

# Ou no navegador
https://150.165.37.54:8443/api/bingo-ai/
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
curl https://150.165.37.54:8443/api/bingo-ai/stats
```

## 🚀 Deploy

```bash
cd /home/lbarosi/code/BINGO_SKARAB_AI
docker compose down && docker compose up -d --build
docker compose logs -f
```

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

