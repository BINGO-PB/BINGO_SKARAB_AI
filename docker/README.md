# Docker Configuration

Arquivos de containerização e orquestração para BINGO SKARAB AI.

## Estrutura

```
docker/
├── Dockerfile          # Build image Python + Gunicorn
├── docker-compose.yml  # Orquestração com volumes e networks
├── nginx-central/      # Configuração Nginx reverso proxy (fora do repo)
│   └── jupyterhub.conf # Rota /app/skarab-ai/
└── README.md           # Este arquivo
```

## Uso

### Build
```bash
cd docker
docker compose build
```

### Run (development)
```bash
cd docker
docker compose up -d
docker compose logs -f skarab-ai
```

### Stop
```bash
cd docker
docker compose down
```

### Rebuild & restart (production)
```bash
cd docker
docker compose down && docker compose up -d --build
```

## Endpoints

- **Interno**: `http://skarab-bingo-ai:5000/`
- **Via proxy**: `https://150.165.37.54:8443/app/skarab-ai/`

## Logs

```bash
cd docker
docker compose logs -f skarab-ai
docker compose exec skarab-ai tail -f logs/app.log
```

## Networks

- `skarab-network`: Rede interna (container + volumes)
- `jupyterhub-net`: Rede externa (integração com proxy Nginx)

## Volumes

- `bitstream:/app/bitstream:ro` - Firmwares (read-only)
- `src:/app/src:ro` - Código (read-only)
- `Nota_tecnica_SKARAB:/app/Nota_tecnica_SKARAB:ro` - Documentação (read-only)
- `AI_agent/logs:/app/logs` - Logs (read-write)

## Healthcheck

O container testa a saúde com:
```bash
curl -f http://localhost:5000/
```

Intervalo: 30s | Timeout: 10s | Retries: 3

## Segurança

- ✅ Volumes de código em read-only
- ✅ Production mode (FLASK_DEBUG=False)
- ✅ Gunicorn com 4 workers
- ✅ HTTPS via proxy Nginx
- ✅ GitHub OAuth obrigatório
