# Skarab development for BINGO

## ✅ Concluído

1. ✅ Simplificar template para estilo moderno e elegante
   - Novo design com layout de duas colunas
   - Sidebar com navegador de arquivos
   - Chat limpo e intuitivo
   - Responsivo para mobile
   
2. ✅ Incluir logotipo em assets/
   - Logo SVG criado: satellite icon estilizado
   - Integrado no header
   
3. ✅ Usar carregamento de .env para API
   - Arquivo .env criado
   - Server.py atualizado para carregar variáveis
   - Suporte para API_KEY, PROJECT_ROOT, FLASK_ENV, etc
   
4. ✅ Renomear arquivos com (1) no final do nome
   - decimation8_1k (1).py → decimation8_1k.py
   - pulsar_23mhz_baseband_debug (1).slx → pulsar_23mhz_baseband_debug.slx
   - decimation8_1k (1).slx → decimation8_1k.slx

5. ✅ Docker compose para subir este serviço na porta 8600
   - docker-compose.yml criado
   - Dockerfile criado
   - Health checks inclusos
   - Volumes mapeados corretamente
   
6. ✅ Systemd service
   - skarab-bingo-ai.service criado
   - Integrado com conda environment
   - Auto-restart configurado

## 🔄 Em Progresso

7. 🔄 Web app melhorado
   - [x] Caixa de diálogo para digitação livre do prompt
   - [x] Caixa de seleção com listagem de pastas e arquivos
   - [ ] Encaminhar pergunta à API com arquivos selecionados
   - [ ] Autenticação via GitHub para usuarios do time bingo-pb
   - [ ] Log e estatísticas de tokens utilizados (5 últimos usuários + acumulado)

## 📋 Tarefas Futuras

- Implementar persistência de chat/history
- Dashboard de estatísticas de uso
- Suporte a upload de novos arquivos
- Integração com repositório GitHub

## 🚀 Como Executar

### Com Conda
```bash
cd AI_agent
pip install -r requirements.txt
python server.py
```

### Com Docker
```bash
docker-compose up -d
# Acessa em http://localhost:8600
```

### Com Systemd
```bash
sudo systemctl start skarab-bingo-ai
```
