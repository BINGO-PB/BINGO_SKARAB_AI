<!--
FILE: README.md
DESCRIPTION: Visão geral do projeto, configuração rápida e referências.
LAST MODIFIED: 2026-02-11
-->
# SKARAB BINGO AI Assistant

[![CI](https://github.com/BINGO-PB/BINGO_SKARAB_AI/actions/workflows/ci.yml/badge.svg)](https://github.com/BINGO-PB/BINGO_SKARAB_AI/actions/workflows/ci.yml)
[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](LICENSE)
[![Python 3.11+](https://img.shields.io/badge/python-3.11+-blue.svg)](https://www.python.org/)

An intelligent assistant for analyzing and understanding the BINGO radio telescope's digital backend (SKARAB) architecture, firmware, and Python modules.

## Features

- 🤖 **AI-Powered Analysis** - Powered by DeepSeek API for code understanding
- 🔐 **GitHub OAuth** - Secure authentication via BINGO-PB team
- 📊 **Real-time Metrics** - Monitor API usage, token consumption, and access patterns
- 🚀 **Production Ready** - Gunicorn + Nginx + Docker containerization
- 📝 **Interactive Chat** - Ask questions about project files and receive detailed explanations
- ⚠️ **Usage Warnings** - Built-in alerts about API costs and privacy

## Quick Start

### Requirements
- Docker & Docker Compose
- GitHub account (BINGO-PB team member)
- DeepSeek API key

## Environment (.env)

As variáveis são carregadas de `AI_agent/.env`.

```bash
# API Configuration
API_KEY=sua_chave_de_api_aqui
API_BASE_URL=https://api.deepseek.com/v1

# Server Configuration
FLASK_ENV=production          # development ou production
FLASK_DEBUG=False            # True apenas em desenvolvimento
HOST=0.0.0.0                 # Interface de escuta
PORT=5000                    # Porta local

# Project Configuration
PROJECT_ROOT=../             # Raiz do projeto
BITSTREAM_PATH=../bitstream  # Pasta com firmware
SRC_PATH=../src              # Pasta com scripts Python

# GitHub OAuth
GITHUB_CLIENT_ID=seu_client_id
GITHUB_CLIENT_SECRET=seu_client_secret
GITHUB_TEAM=bingo-pb         # Team para autenticação

# Logging
LOG_LEVEL=INFO               # DEBUG, INFO, WARNING, ERROR
LOG_FILE=logs/app.log        # Arquivo de log
```

### Deploy

```bash
cd docker
docker compose up -d --build
# Access at http://localhost:8600
```

See [docker/README.md](./docker/README.md) for detailed deployment instructions.

## Documentation

- [Setup Guide](./SETUP_GUIDE.md) - Initial configuration
- [Docker Configuration](./docker/README.md) - Container setup and management
- [Deployment Info](./DEPLOYMENT.md) - Production configuration
- [SKARAB Info](./README_SKARAB.md) - Hardware and firmware details
- [LICENSE](./LICENSE) - MIT License + Author Attribution

## Project Structure

```
BINGO_SKARAB_AI/
├── docker/              # Docker configuration (Dockerfile, docker-compose.yml, nginx)
├── AI_agent/            # Flask backend + web interface
├── bitstream/           # FPGA firmware (.fpg files, Simulink projects)
├── src/                 # Python analysis and utility scripts
├── Nota_tecnica_SKARAB/ # Technical documentation (LaTeX)
└── README.md            # This file
```

## Authentication

Access requires:
1. GitHub account member of `BINGO-PB` organization
2. Membership in `bingo-pb` team
3. OAuth approval for read:org scope

## Authors

- Rafael Batista
- Jiajun Zhang
- Luciano Barosi

**BINGO Collaboration** - All rights reserved to hardware designs and firmware.

## License

MIT License - See [LICENSE](./LICENSE) for details

### Citation

If you use this software in research:

```bibtex
@software{skarab_bingo_ai,
  author = {Batista, Rafael and Zhang, Jiajun and Barosi, Luciano},
  title = {BINGO SKARAB AI Assistant},
  year = {2026},
  organization = {BINGO Collaboration}
}
```

## Support

For issues or questions:
1. Check [SETUP_GUIDE.md](./SETUP_GUIDE.md)
2. Review [DEPLOYMENT.md](./DEPLOYMENT.md)
3. Check container logs: `cd docker && docker compose logs -f skarab-ai`
