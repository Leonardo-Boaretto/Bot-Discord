import os
import sys
import asyncio
import signal
import logging
import discord
import traceback
from discord.ext import commands
from dotenv import load_dotenv

# Configuração de logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    handlers=[
        logging.StreamHandler(sys.stdout),
        logging.FileHandler('bot.log', encoding='utf-8')
    ]
)
logger = logging.getLogger('bot')

# Configuração do bot
intents = discord.Intents.default()
intents.messages = True
intents.guilds = True
intents.members = True
intents.reactions = True
intents.message_content = True

bot = commands.Bot(command_prefix='!', intents=intents)

async def load_extensions() -> bool:
    """Carrega todas as extensões do bot.
    
    Returns:
        bool: True se todas as extensões foram carregadas com sucesso, False caso contrário.
    """
    EXTENSIONS = [
        'python.Perfil',
        'python.Relacionamento',
        'python.Economia',
        'python.Moderacao',
        'python.Gerenciador',
        'python.ComandosComplexos'
    ]
    
    success = True
    for extension in EXTENSIONS:
        try:
            await bot.load_extension(extension)
            logger.info(f"Extensão carregada com sucesso: {extension}")
        except commands.ExtensionError as e:
            logger.error(f"Falha ao carregar extensão {extension}: {e}")
            success = False
        except Exception as e:
            logger.error(f"Erro inesperado ao carregar extensão {extension}: {e}", exc_info=True)
            success = False
    
    return success

async def send_to_log_channel(message: str = "", embed: discord.Embed = None):
    """Envia uma mensagem para o canal de log especificado.
    
    Args:
        message: Texto da mensagem (opcional)
        embed: Objeto Embed (opcional)
    """
    LOG_CHANNEL_ID = 1403385177165795428  # ID do canal de log
    if not message and not embed:
        logger.warning('Nenhuma mensagem ou embed fornecido para envio')
        return False
        
    try:
        # Tenta encontrar o canal em todas as guildas
        channel = None
        for guild in bot.guilds:
            channel = guild.get_channel(LOG_CHANNEL_ID)
            if channel:
                break
                
        if not channel:
            logger.warning(f'Canal de log {LOG_CHANNEL_ID} não encontrado em nenhuma guilda')
            return False
            
        if not channel.permissions_for(channel.guild.me).send_messages:
            logger.warning(f'Sem permissão para enviar mensagens no canal {channel.name}')
            return False
            
        if embed:
            await channel.send(embed=embed)
        else:
            await channel.send(message)
            
        logger.info(f'Mensagem enviada para o canal de log: {channel.name}')
        return True
        
    except Exception as e:
        logger.error(f'Erro ao enviar mensagem para o canal de log: {e}', exc_info=True)
        return False

@bot.event
async def on_ready():
    """Evento disparado quando o bot está pronto."""
    try:
        logger.info(f'Bot conectado como {bot.user.name} (ID: {bot.user.id})')
        logger.info(f'Conectado a {len(bot.guilds)} servidor(es)')
        
        # Aguarda um pouco para garantir que tudo esteja carregado
        await asyncio.sleep(2)
        
        # Verifica se o bot está em alguma guilda
        if not bot.guilds:
            logger.warning('Bot não está em nenhum servidor')
            return
            
        # Envia mensagem de login
        login_embed = discord.Embed(
            title="✅ Bot Online",
            description=f"Bot conectado como {bot.user.mention}",
            color=discord.Color.green()
        )
        login_embed.add_field(name="Status", value=f"Online em {len(bot.guilds)} servidor(es)")
        login_embed.set_footer(text=f"Iniciado em {discord.utils.utcnow().strftime('%d/%m/%Y %H:%M:%S')}")
        
        await send_to_log_channel(embed=login_embed)
        
        # Sincroniza os comandos com o servidor
        try:
            synced = await bot.tree.sync()
            logger.info(f'Sincronizados {len(synced)} comandos')
        except Exception as e:
            logger.error(f'Erro ao sincronizar comandos: {e}', exc_info=True)
            error_embed = discord.Embed(
                title="⚠️ Erro ao Sincronizar Comandos",
                description=f"```{str(e)[:1000]}...```",
                color=discord.Color.red()
            )
            await send_to_log_channel(embed=error_embed)
        
        # Define o status do bot
        await bot.change_presence(
            activity=discord.Activity(
                type=discord.ActivityType.watching,
                name=f"aos membros do servidor"
            )
        )
        
        logger.info('Bot completamente inicializado e pronto para uso')
        
    except Exception as e:
        logger.error(f'Erro no evento on_ready: {e}', exc_info=True)
        raise

async def on_shutdown():
    """Função chamada quando o bot está sendo desligado."""
    logger.info('Preparando para desligar o bot...')
    
    try:
        # Envia mensagem de desligamento para o canal de log
        shutdown_embed = discord.Embed(
            title="🔌 Bot sendo desligado",
            description="O bot está sendo desligado. Voltarei em breve!",
            color=discord.Color.orange()
        )
        shutdown_embed.set_footer(text=f"Desligado em {discord.utils.utcnow().strftime('%d/%m/%Y %H:%M:%S')}")
        
        # Envia a mensagem de desligamento
        await send_to_log_channel(embed=shutdown_embed)
        logger.info('Solicitado envio de mensagem de desligamento')
        
        # Pequeno delay para dar tempo da mensagem ser enviada
        await asyncio.sleep(1)
        
    except Exception as e:
        logger.error(f'Erro durante o desligamento: {e}')
    finally:
        # Força o fechamento da conexão
        if not bot.is_closed():
            await bot.close()

async def main():
    """Função principal para iniciar o bot."""
    # Carrega as variáveis de ambiente
    load_dotenv()
    TOKEN = os.getenv('DISCORD_BOT_TOKEN')
    
    # Verifica se o token está configurado
    if not TOKEN:
        logger.critical('Nenhum DISCORD_BOT_TOKEN encontrado no arquivo .env')
        print('Erro: Nenhum DISCORD_BOT_TOKEN encontrado')
        print('Crie um arquivo .env com DISCORD_BOT_TOKEN=seu_token')
        return
    
    logger.info('Iniciando o bot...')
    
    try:
        # Carrega as extensões
        if not await load_extensions():
            logger.warning('Algumas extensões não foram carregadas corretamente')
        
        # Inicia o bot
        await bot.start(TOKEN)
        
    except discord.LoginFailure:
        logger.critical('Falha ao fazer login. Verifique se o token está correto.')
    except KeyboardInterrupt:
        logger.info('Bot interrompido pelo usuário')
        await on_shutdown()
    except Exception as e:
        logger.critical(f'Erro inesperado: {e}', exc_info=True)
        await on_shutdown()
    finally:
        if not bot.is_closed():
            await on_shutdown()

if __name__ == "__main__":
    try:
        asyncio.run(main())
    except KeyboardInterrupt:
        logger.info('Bot encerrado pelo usuário')
    except Exception as e:
        logger.critical(f'Erro fatal: {e}', exc_info=True)
        sys.exit(1)
