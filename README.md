# 🤖 Bot Hermes - Discord Bot Multifuncional

## 📖 Descrição

O **Bot Hermes** é um bot avançado para Discord desenvolvido em Python, utilizando a biblioteca `discord.py`. Ele oferece uma variedade de funcionalidades para gerenciar servidores, incluindo sistemas de economia, relacionamentos, moderação, perfis de usuário, eventos e muito mais. O bot é projetado para ser altamente personalizável e requer configuração local devido aos IDs específicos de cargos e canais do seu servidor.

**⚠️ Importante:** Este bot é **local** e depende de IDs exclusivos do seu servidor Discord. Você precisará baixar o código, editar os arquivos de configuração e ajustar os IDs antes de executá-lo. Não é possível usar diretamente em servidores diferentes sem essas modificações.

## 🚀 Funcionalidades Principais

### 💰 Sistema de Economia
- **Mineração:** Ganhe moedas minerando com cooldown de 1 hora.
- **Transferências:** Envie moedas para outros usuários.
- **Jogos de Azar:**
  - **Tigrinho:** Slot machine com diferentes multiplicadores.
  - **Cartas:** Jogo de cartas simples (maior carta ganha).
- **Banco:** Sistema exclusivo para membros com cargo "Banco" (ganhos automáticos).

### ❤️ Sistema de Relacionamentos
- **Interações Sociais:** Abraços, beijos, beijos de língua e "oba-oba" (com modos pedir/forçar).
- **Relacionamentos Oficiais:**
  - Namorar, noivar e casar com outros usuários.
  - Sistema de término de relacionamentos.
  - Cargos automáticos de relacionamento (Solteiro, Namorando, Noivo, Casado, Viúvo, Divorciado).
- **Eventos Especiais:** Anúncios automáticos no canal configurado.

### 👤 Perfis de Usuário
- **Criação e Edição:** Defina apelido e descrição personalizada.
- **Visualização:** Veja seu perfil ou o de outros usuários com saldo, status e rank.

### 🎉 Eventos e Votações
- **Criar Eventos:** Agende eventos com data/hora e canal de anúncio.
- **Sistema de Participação:** Botões interativos para confirmar presença.
- **Votações:** Crie enquetes com até 5 opções e reações.

### 🛠️ Moderação e Gerenciamento
- **Anti-Link:** Remove mensagens com links fora do canal designado.
- **Limpeza de Chat:** Apague mensagens em lote.
- **Regras:** Envie mensagem de regras com reação obrigatória.
- **Verificação de Cargos:** Sistema automático para corrigir e gerenciar cargos de rank e relacionamento.

### 🏆 Sistema de Ranks
- **Hierarquia Personalizável:** Ranks de E a S com cargos automáticos.
- **Solicitações:** Sistema de aprovação para mudança de ranks (requer moderadores).

## 📋 Requisitos

- **Python:** Versão 3.8 ou superior.
- **Bibliotecas Necessárias:**
  - `discord.py` (para integração com Discord)
  - `python-dotenv` (para variáveis de ambiente)
  - `PyNaCl` (opcional, para suporte a voz - pode gerar aviso se ausente)

Instale as dependências com:
```bash
pip install discord.py python-dotenv
```

## 🛠️ Instalação e Configuração

### 1. **Baixe o Código**
- Clone ou baixe o repositório para sua máquina local.
- Certifique-se de que a estrutura de pastas seja mantida (ex: `SuperBot/` com `python/` dentro).

### 2. **Configure o Arquivo `.env`**
- Crie um arquivo `.env` na raiz do projeto (`SuperBot/.env`).
- Adicione sua chave de API do Discord:
  ```
  DISCORD_BOT_TOKEN=seu_token_aqui
  ```
- **Obtenha o Token:** Vá para o [Portal de Desenvolvedores do Discord](https://discord.com/developers/applications), crie uma aplicação, adicione um bot e copie o token.

### 3. **Edite os IDs de Cargos e Canais**
O bot usa IDs específicos do seu servidor. Você **deve** editar os seguintes arquivos e substituir os valores pelos IDs reais do seu servidor:

#### Arquivos a Editar:
- **`python/ComandosComplexos.py`:**
  - `MESTRE_ROLE_ID` - ID do cargo de mestre/administrador.
  - `RANK_A_ROLE_ID` - ID do cargo Rank A.
  - `RANK_S_ROLE_ID` - ID do cargo Rank S.
  - `MODERADOR_ROLE_ID` - ID do cargo de moderador.

- **`python/Relacionamento.py`:**
  - `ANNOUNCEMENTS_CHANNEL_ID` - ID do canal para anúncios de relacionamentos.
  - `RELATIONSHIP_ROLES` - Confirme os IDs dos cargos de relacionamento (Solteiro, Namorando, etc.).

- **`python/Gerenciador.py`:**
  - `STAFF_LOG_CHANNEL_ID` - ID do canal de logs da staff.
  - `WELCOME_CHANNEL_ID` - ID do canal de boas-vindas.
  - `ALERTS_CHANNEL_ID` - ID do canal de alertas.
  - `LINKS_CHANNEL_ID` - ID do canal para links.

- **`python/Moderacao.py`:**
  - `RULES_CHANNEL_ID` - ID do canal de regras (para reação obrigatória).

- **`python/utils/role_utils.py`:**
  - `RANK_HIERARCHY` - Lista de IDs de cargos de rank em ordem crescente (menor para maior).

- **`python/Perfil.py`:**
  - `RANK_ROLES` - Dicionário com nomes e IDs dos ranks.

#### Como Obter IDs:
- **Cargos:** Ative o modo desenvolvedor no Discord (Configurações > Avançado > Modo Desenvolvedor), clique com botão direito no cargo > "Copiar ID".
- **Canais:** Clique com botão direito no canal > "Copiar ID".

### 4. **Configure Arquivos de Dados**
- **`user_data.json`:** Armazena perfis, saldos e relacionamentos. Pode começar vazio ou com dados de exemplo.
- **`eventos.json`:** Armazena eventos criados. Pode começar vazio.
- Esses arquivos são criados automaticamente na primeira execução.

### 5. **Permissões do Bot**
No seu servidor Discord, certifique-se de que o bot tenha as seguintes permissões:
- Gerenciar Cargos
- Enviar Mensagens
- Gerenciar Mensagens
- Usar Comandos de Aplicação (para slash commands)
- Ler Mensagens/Histórico de Mensagens (para funcionalidades como anti-link)

## 🚀 Como Executar

1. **Navegue para a Pasta:**
   ```bash
   cd SuperBot
   ```

2. **Execute o Bot:**
   ```bash
   python Bot.py
   ```
   - O bot iniciará, carregará as extensões e se conectará ao Discord.
   - Se houver erros, verifique os logs no console e ajuste os IDs.

3. **Uso Básico:**
   - Use comandos slash (/) no Discord para interagir (ex: `/criar-perfil`).
   - O bot responderá com embeds e botões interativos.

## 📁 Estrutura do Projeto

```
SuperBot/
├── Bot.py                          # Arquivo principal do bot
├── .env                           # Variáveis de ambiente (crie este arquivo)
├── .gitignore                     # Arquivos ignorados no Git
├── bot.log                        # Logs de execução (gerado automaticamente)
├── eventos.json                   # Dados de eventos (JSON)
├── user_data.json                 # Dados de usuários (JSON)
└── python/                        # Módulos do bot
    ├── __init__.py               # Pacote Python
    ├── ComandosComplexos.py      # Eventos, votações, solicitações de cargo
    ├── Economia.py               # Sistema de economia e jogos
    ├── Gerenciador.py            # Gerenciamento de cargos e eventos automáticos
    ├── Moderacao.py              # Ferramentas de moderação
    ├── Perfil.py                 # Perfis de usuário e ranks
    ├── Relacionamento.py         # Sistema de relacionamentos e interações
    └── utils/
        └── role_utils.py         # Utilitários para gerenciamento de cargos
```

## ⚠️ Avisos Importantes

- **Local Apenas:** Este bot é projetado para um servidor específico devido aos IDs hardcoded. Não funcionará em outros servidores sem edição.
- **Backup de Dados:** Os arquivos `user_data.json` e `eventos.json` contêm dados importantes. Faça backup regularmente.
- **Rate Limits:** Algumas funcionalidades (como verificação de cargos) incluem pausas para evitar limites da API do Discord.
- **Testes:** Teste em um servidor de desenvolvimento antes de usar em produção.
- **Suporte:** Se encontrar bugs, revise os logs e ajuste os IDs. Não há suporte oficial para ambientes não configurados.

## 🤝 Contribuição

Sinta-se à vontade para modificar e melhorar o código. Principais áreas para expansão:
- Adicionar novos jogos ou comandos.
- Melhorar o sistema de ranks ou relacionamentos.
- Otimizar o gerenciamento de dados.

## 📄 Licença

Este projeto é de uso livre para fins pessoais e educacionais. Modifique conforme necessário para seu servidor.

---

**Dicas Finais:**
- Sempre edite os IDs **antes** de executar.
- Monitore os logs para erros.
- Divirta-se configurando e usando o Bot Hermes! 🎉

Criado com 💚 por Leonardo
