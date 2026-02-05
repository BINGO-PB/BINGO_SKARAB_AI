# Guia de Configuração - SKARAB BINGO AI Assistant

## 1. Variáveis de Ambiente

As variáveis de ambiente são carregadas do arquivo `.env` na pasta `AI_agent/`.

### Configuração básica (.env)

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

## 2. Instalação com Docker (Recomendado)

```bash
# 1. Construir imagem
docker-compose build

# 2. Iniciar containers
docker-compose up -d

# 3. Ver logs
docker-compose logs -f skarab-ai
```

Acesse em: `http://localhost:8600`

### Para parar:
```bash
docker-compose down
```

## 3. Instalação como Serviço Systemd (Docker)

```bash
# 1. Copiar arquivo de serviço
sudo cp skarab-bingo-ai.service /etc/systemd/system/

# 2. Recarregar daemon
sudo systemctl daemon-reload

# 3. Iniciar serviço
sudo systemctl start skarab-bingo-ai

# 4. Ativar auto-start
sudo systemctl enable skarab-bingo-ai

# 5. Verificar status
sudo systemctl status skarab-bingo-ai

# 6. Ver logs
sudo journalctl -u skarab-bingo-ai -f
```

## 4. Configuração de Autenticação GitHub

### Para habilitar OAuth com GitHub:

1. Acesse https://github.com/settings/developers

2. Clique em "OAuth Apps" → "New OAuth App"

3. Preencha:
   - **Application name**: SKARAB BINGO AI
   - **Homepage URL**: http://localhost:5000
   - **Authorization callback URL**: http://localhost:5000/callback

4. Copie o `Client ID` e `Client Secret`

5. Adicione ao arquivo `.env`:
```
GITHUB_CLIENT_ID=seu_client_id
GITHUB_CLIENT_SECRET=seu_client_secret
GITHUB_TEAM=bingo-pb
```

## 5. Estrutura de Diretórios

```
SKARAB_BINGO/
├── AI_agent/
│   ├── templates/
│   │   ├── index.html      # Interface web
│   │   └── assets/
│   │       └── logo.svg    # Logo
│   ├── ai_backend.py       # Backend de IA
│   ├── server.py           # Servidor Flask
│   ├── .env                # Variáveis de ambiente (não commitar)
│   ├── .env.example        # Exemplo de .env
│   └── requirements.txt    # Dependências Python
├── bitstream/              # Firmware FPGA
├── src/                    # Scripts de controle
├── Dockerfile              # Para Docker
├── docker-compose.yml      # Orquestração Docker
├── deploy.sh               # Script de deploy
└── skarab-bingo-ai.service # Serviço systemd
```

## 6. Troubleshooting

### Erro: "ModuleNotFoundError: No module named 'flask'"
```bash
# Reinstalar dependências
pip install --upgrade pip
pip install -r requirements.txt
```

### Erro: "Port 5000 already in use"
```bash
# Encontrar processo usando porta
lsof -i :5000

# Matar processo (Linux)
kill -9 <PID>

# Ou use outra porta no .env
PORT=5001
```

### Erro: "Connection refused" ao conectar em Docker
```bash
# Esperar container iniciar completamente
docker-compose logs skarab-ai

# Reconstruir imagem
docker-compose build --no-cache
```

### Logs não aparecem
```bash
# Verificar arquivo de log
cat AI_agent/logs/app.log

# Ou ativar debug
FLASK_ENV=development FLASK_DEBUG=True python server.py
```

## 7. Performance e Segurança

### Para produção:

1. **Usar servidor WSGI** (não Flask dev server):
```bash
pip install gunicorn
gunicorn -w 4 -b 0.0.0.0:5000 server:app
```

2. **HTTPS com Nginx**:
```bash
# Criar certificado auto-assinado
openssl req -x509 -newkey rsa:4096 -nodes -out cert.pem -keyout key.pem -days 365

# Configurar Nginx como reverse proxy com SSL
```

3. **Proteção contra ataques**:
   - Manter `FLASK_DEBUG=False` em produção
   - Usar tokens/keys fortes
   - Validar todas as entradas do usuário
   - Usar rate limiting

## 8. Recursos Adicionais

- [Documentação Flask](https://flask.palletsprojects.com/)
- [Documentação Docker](https://docs.docker.com/)
- [CASPER Toolflow](https://casper.berkeley.edu/)
- [Documentação SKARAB](https://github.com/casper-astro/skarab_bof)

## 9. Suporte e Contribuições

Para reportar problemas ou contribuir:
- Abra uma issue no GitHub
- Siga o padrão de commits do projeto
- Teste antes de fazer PR
