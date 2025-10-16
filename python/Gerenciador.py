import discord
from discord.ext import commands, tasks
from discord import app_commands
from datetime import datetime, timedelta
import re
import asyncio
import sys
import os

# Adiciona o diretório raiz ao path para importar o módulo utils
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from python.utils.role_utils import check_member_roles

# --- IDs --- #
STAFF_LOG_CHANNEL_ID = 1403385177165795428
WELCOME_CHANNEL_ID = 1403366832877863012
ALERTS_CHANNEL_ID = 1403367412522291311
LINKS_CHANNEL_ID = 1403374978497515663

AUTO_ROLE_IDS = [1403410210189738115, 1403410511097237559]

class Gerenciador(commands.Cog):
    def __init__(self, bot: commands.Bot):
        self.bot = bot
        self.role_check_interval = 3600  # 1 hora em segundos
        self.last_role_check = {}
        self.role_check_task = None

    @commands.Cog.listener()
    async def on_ready(self):
        log_channel = self.bot.get_channel(STAFF_LOG_CHANNEL_ID)
        if log_channel:
            await log_channel.send(f"✅ Bot iniciado com sucesso às {datetime.now().strftime('%H:%M:%S')}.")
        
        # Inicia a tarefa periódica quando o bot estiver pronto
        if self.role_check_task is None or self.role_check_task.done():
            self.role_check_task = self.bot.loop.create_task(self.periodic_role_check())

    @commands.Cog.listener()
    async def on_member_join(self, member: discord.Member):
        # Enviar mensagem de boas-vindas
        welcome_channel = self.bot.get_channel(WELCOME_CHANNEL_ID)
        if welcome_channel:
            embed = discord.Embed(
                description=f"Bem-vindo(a) ao servidor, {member.mention}! ✨\n\n• Leia as regras em <#1403370247964069908>\n• Divirta-se!",
                color=discord.Color.green()
            )
            embed.set_thumbnail(url=member.display_avatar.url)
            await welcome_channel.send(embed=embed)

        # Adicionar cargos automáticos
        for role_id in AUTO_ROLE_IDS:
            role = member.guild.get_role(role_id)
            if role:
                try:
                    await member.add_roles(role, reason="Cargo automático de entrada.")
                except discord.HTTPException:
                    pass # Ignorar erros de permissão

    async def periodic_role_check(self):
        """
        Verifica periodicamente os cargos de todos os membros em todos os servidores.
        
        Esta tarefa é executada em segundo plano e verifica os cargos dos membros
        a cada hora para garantir a consistência dos cargos de rank e relacionamento.
        """
        import logging
        logger = logging.getLogger('bot.gerenciador')
        
        try:
            logger.info("Iniciando tarefa periódica de verificação de cargos...")
            await self.bot.wait_until_ready()
            
            # Pequena pausa para garantir que tudo esteja carregado
            await asyncio.sleep(10)
            
            while not self.bot.is_closed():
                logger.info(f"Iniciando ciclo de verificação de cargos em {len(self.bot.guilds)} servidores")
                
                for guild in self.bot.guilds:
                    try:
                        logger.info(f"Processando servidor: {guild.name} (ID: {guild.id})")
                        
                        # Verifica permissões do bot
                        if not guild.me.guild_permissions.manage_roles:
                            logger.error(f"Sem permissão para gerenciar cargos em {guild.name}")
                            continue
                        
                        # Verifica se já verificou este servidor recentemente
                        now = datetime.utcnow()
                        last_check = self.last_role_check.get(guild.id, datetime.min)
                        time_since_last_check = (now - last_check).total_seconds()
                        
                        if time_since_last_check < self.role_check_interval:
                            next_check = self.role_check_interval - time_since_last_check
                            logger.info(f"Servidor {guild.name} verificado recentemente. Próxima verificação em {next_check/60:.1f} minutos")
                            continue
                        
                        logger.info(f"Iniciando verificação de cargos para o servidor: {guild.name}")
                        self.last_role_check[guild.id] = now
                        
                        # Contadores para relatório
                        total_members = len(guild.members)
                        processed_members = 0
                        online_members = sum(1 for m in guild.members if m.status != discord.Status.offline)
                        
                        logger.info(f"Verificando {online_members} membros online de um total de {total_members}")
                        
                        # Verifica membros online primeiro
                        for i, member in enumerate(guild.members, 1):
                            if member.status != discord.Status.offline:
                                try:
                                    await check_member_roles(member)
                                    processed_members += 1
                                    
                                    # Log a cada 10 membros processados
                                    if processed_members % 10 == 0:
                                        logger.info(f"Verificados {processed_members}/{online_members} membros online")
                                    
                                    # Pequena pausa para evitar rate limits
                                    await asyncio.sleep(1)
                                    
                                except Exception as e:
                                    logger.error(f"Erro ao verificar cargos de {member} (ID: {member.id}): {e}", exc_info=True)
                                    continue
                        
                        logger.info(f"Verificação de cargos concluída para {guild.name}. {processed_members} membros verificados.")
                        
                        # Pequena pausa entre servidores
                        await asyncio.sleep(10)
                        
                    except Exception as e:
                        logger.error(f"Erro ao processar servidor {guild.name} (ID: {guild.id}): {e}", exc_info=True)
                        continue
                
                # Espera antes da próxima verificação (5 minutos)
                logger.info("Ciclo de verificação concluído. Aguardando 5 minutos para o próximo ciclo...")
                await asyncio.sleep(300)
                
        except asyncio.CancelledError:
            logger.info("Tarefa de verificação de cargos cancelada")
            raise
            
        except Exception as e:
            logger.critical(f"ERRO CRÍTICO na verificação periódica de cargos: {e}", exc_info=True)
            
            # Tenta reiniciar a tarefa após 5 minutos em caso de erro crítico
            if not self.bot.is_closed():
                logger.info("Reiniciando tarefa de verificação em 5 minutos...")
                await asyncio.sleep(300)
                self.role_check_task = self.bot.loop.create_task(self.periodic_role_check())
        
        finally:
            logger.info("Tarefa de verificação de cargos finalizada")

    @commands.Cog.listener()
    async def on_member_update(self, before: discord.Member, after: discord.Member):
        """Verifica os cargos quando um membro é atualizado."""
        if before.roles != after.roles:
            await check_member_roles(after)

    @app_commands.command(name="verificarcargos", description="Verifica e corrige os cargos de um membro")
    @app_commands.describe(membro="Membro para verificar (deixe em branco para verificar você mesmo)")
    @app_commands.checks.has_permissions(manage_roles=True)
    async def verify_roles(self, interaction: discord.Interaction, membro: discord.Member = None):
        """Verifica e corrige os cargos de um membro (ou do autor se nenhum for mencionado)."""
        await interaction.response.defer(ephemeral=True)
        target = membro or interaction.user
        
        try:
            await check_member_roles(target)
            await interaction.followup.send(f"✅ Cargos de {target.mention} verificados com sucesso!", ephemeral=True)
        except Exception as e:
            await interaction.followup.send(f"❌ Erro ao verificar cargos: {e}", ephemeral=True)

    @app_commands.command(name="verificartodos", description="Verifica e corrige os cargos de todos os membros (apenas administradores)")
    @app_commands.checks.has_permissions(administrator=True)
    async def verify_all_roles(self, interaction: discord.Interaction):
        """Verifica e corrige os cargos de todos os membros do servidor (apenas administradores)."""
        await interaction.response.defer(ephemeral=True)
        
        if not interaction.guild:
            return await interaction.followup.send("❌ Este comando só pode ser usado em um servidor.", ephemeral=True)
        
        msg = await interaction.followup.send("🔍 Iniciando verificação de cargos para todos os membros...", wait=True)
        
        try:
            total_members = len(interaction.guild.members)
            processed = 0
            errors = 0
            
            for member in interaction.guild.members:
                try:
                    await check_member_roles(member)
                    processed += 1
                    
                    # Atualiza a mensagem a cada 10 membros processados
                    if processed % 10 == 0:
                        await msg.edit(content=f"🔍 Verificando cargos... {processed}/{total_members} membros processados. Erros: {errors}")
                    
                    # Pequena pausa para evitar rate limits
                    await asyncio.sleep(0.5)
                    
                except Exception as e:
                    errors += 1
                    print(f"Erro ao verificar {member}: {e}")
            
            await msg.edit(content=f"✅ Verificação concluída!\n📊 {processed}/{total_members} membros processados\n❌ {errors} erros encontrados")
            
        except Exception as e:
            await msg.edit(content=f"❌ Ocorreu um erro: {e}")
            
    @app_commands.command(name="statusverificacao", description="Mostra o status atual da verificação de cargos")
    @app_commands.checks.has_permissions(manage_roles=True)
    async def verification_status(self, interaction: discord.Interaction):
        """Mostra o status da verificação de cargos."""
        await interaction.response.defer(ephemeral=True)
        
        if not interaction.guild:
            return await interaction.followup.send("❌ Este comando só pode ser usado em um servidor.", ephemeral=True)
            
        embed = discord.Embed(
            title="🔍 Status da Verificação de Cargos",
            color=discord.Color.blue()
        )
        
        # Última verificação
        last_check = self.last_role_check.get(interaction.guild.id)
        last_check_str = f"<t:{int(last_check.timestamp())}:R>" if last_check else "Nunca"
        
        # Próxima verificação
        next_check = last_check + timedelta(seconds=self.role_check_interval) if last_check else None
        next_check_str = f"<t:{int(next_check.timestamp())}:R>" if next_check else "Em breve"
        
        # Contagem de membros
        total_members = len(interaction.guild.members)
        
        embed.add_field(name="📅 Última Verificação", value=last_check_str, inline=True)
        embed.add_field(name="⏳ Próxima Verificação", value=next_check_str, inline=True)
        embed.add_field(name="👥 Total de Membros", value=str(total_members), inline=True)
        
        embed.set_footer(text=f"Use /verificarcargos para verificar um membro específico")
        
        await interaction.followup.send(embed=embed, ephemeral=True)

    @commands.Cog.listener()
    async def on_message(self, message: discord.Message):
        # Ignorar mensagens do próprio bot e em DMs
        if message.author == self.bot.user or not message.guild:
            return

        # Sistema Anti-Link
        # Regex para detectar URLs
        url_regex = r"(https?://[\S]+)"
        if re.search(url_regex, message.content) and message.channel.id != LINKS_CHANNEL_ID:
            # Não apagar links de admins/mods (adicione os IDs dos cargos aqui)
            # Exemplo: if any(role.id in [ADMIN_ROLE_ID, MOD_ROLE_ID] for role in message.author.roles):
            #    return
            
            try:
                await message.delete()
                
                # Enviar aviso para o usuário
                await message.author.send(f"Olá! Sua mensagem em `#{message.channel.name}` foi removida porque continha um link. Por favor, use o canal <#{LINKS_CHANNEL_ID}> para compartilhar links.")

                # Enviar log para a staff
                log_channel = self.bot.get_channel(STAFF_LOG_CHANNEL_ID)
                if log_channel:
                    embed = discord.Embed(
                        title="🔗 Link Removido",
                        color=discord.Color.orange(),
                        timestamp=datetime.now()
                    )
                    embed.add_field(name="Usuário", value=f"{message.author.mention} (`{message.author.id}`)", inline=False)
                    embed.add_field(name="Canal", value=message.channel.mention, inline=False)
                    embed.add_field(name="Conteúdo da Mensagem", value=f"```\n{message.content}```", inline=False)
                    embed.set_footer(text="Ação executada pelo sistema Anti-Link")
                    await log_channel.send(embed=embed)

            except discord.HTTPException as e:
                print(f"Erro ao processar anti-link: {e}")

    @commands.Cog.listener()
    async def on_member_remove(self, member: discord.Member):
        # Enviar alerta de saída
        alerts_channel = self.bot.get_channel(ALERTS_CHANNEL_ID)
        if alerts_channel:
            await alerts_channel.send(f" sad... {member.display_name} (`{member.id}`) saiu do servidor.")

        # Lógica de Viúvo - será chamada aqui
        relacionamento_cog = self.bot.get_cog('Relacionamento')
        if relacionamento_cog:
            await relacionamento_cog.handle_member_leave(member)

    @commands.Cog.listener()
    async def on_raw_reaction_add(self, payload: discord.RawReactionActionEvent):
        # Ignorar reações do bot
        if payload.user_id == self.bot.user.id:
            return

        # Verificar se a reação é no canal de regras
        if payload.channel_id == 1403370247964069908 and str(payload.emoji) == "✅":
            guild = self.bot.get_guild(payload.guild_id)
            if not guild:
                return
            
            role = guild.get_role(1403411176305463326)
            if not role:
                return

            member = guild.get_member(payload.user_id)
            if not member:
                return

            # Adicionar o cargo se o membro ainda não o tiver
            if role not in member.roles:
                try:
                    await member.add_roles(role, reason="Aceitou as regras.")
                except discord.HTTPException:
                    pass # Ignorar erros de permissão

async def setup(bot: commands.Bot):
    await bot.add_cog(Gerenciador(bot))
