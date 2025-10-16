import os
import json
import random
import asyncio
import logging
import discord
from datetime import datetime, timedelta
from discord.ext import commands
from discord import app_commands
from typing import Optional, Dict, List, Tuple, Literal

# Configuração de logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# --- CONFIGURAÇÃO --- #
ANNOUNCEMENTS_CHANNEL_ID = 1403367412522291311  # Corrigido com ID fornecido
import os
BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
USER_DATA_FILE = os.path.join(BASE_DIR, 'user_data.json')

# --- CONFIGURAÇÃO DE CARGOS (SUBSTITUA OS IDs) ---
# Certifique-se de que o bot tem permissão para gerenciar estes cargos
# e que eles estão abaixo do cargo do bot na hierarquia do servidor.
RELATIONSHIP_ROLES = {
    "SOLTEIRO": 1405712321325695097,    # ID do cargo @Solteiro
    "NAMORANDO": 1405711236946989087,   # ID do cargo @Namorando
    "NOIVO": 1405711471953838151,       # ID do cargo @Noivo
    "CASADO": 1405711870471569418,      # ID do cargo @Casado
    "VIUVO": 1405711967468916898,       # ID do cargo @Viuvo
    "DIVORCIADO": 1405712159199072347,  # ID do cargo @Divorciado
}

ACTION_COOLDOWNS = {
    "forcar_acao": 24 * 60 * 60,  # 24 horas
}

MESSAGE_VARIATIONS = {
    # Mensagens de abraço
    "abraco_request": [
        "💝 | {user1} *está de braços abertos para um abraço de {user2}!*",
        "💫 | {user1} *quer te dar um abraço bem apertado, {user2}!*"
    ],
    "abraco_accept": [
        "✨ | **{user1}** e **{user2}** se abraçaram carinhosamente! Que fofura! 💞",
        "💖 | **{user1}** deu um abraço bem apertado em **{user2}**! Tão fofos juntos! 🥰",
        "💕 | **{user1}** e **{user2}** compartilharam um abraço caloroso! Que lindo de ver! 💫"
    ],
    "abraco_reject": [
        "😢 | **{user2}** recusou o abraço de **{user1}**... Talvez na próxima vez?",
        "💔 | **{user1}** ficou com os braços abertos, mas **{user2}** não quis o abraço..."
    ],
    "abraco_force_success": [
        "🏃‍♂️💨 | **{user1}** correu e agarrou **{user2}** em um abraço surpresa! 🫂",
        "🐻 | **{user1}** deu um abraço de urso em **{user2}**! Não tinha como escapar!"
    ],
    "abraco_force_fail": [
        "🤸‍♀️ | **{user1}** tentou abraçar **{user2}**, mas ele(a) conseguiu escapar! Que ágil! 😆",
        "💨 | **{user2}** foi mais rápido(a) e desviou do abraço de **{user1}**!"
    ],
    
    # Mensagens de beijo
    "beijo_request": [
        "💋 | {user1} *está com os lábios prontos para um beijo de {user2}!*",
        "💏 | {user1} *se aproximou suavemente para um beijo, {user2}...*"
    ],
    "beijo_accept": [
        "😘 | **{user1}** e **{user2}** trocaram um beijo apaixonado! Que cena linda! 💕",
        "💋 | **{user1}** deu um beijo doce em **{user2}**! Tão fofos juntos! 💖",
        "💘 | **{user1}** e **{user2}** compartilharam um momento especial com um beijo! ✨"
    ],
    "beijo_reject": [
        "😔 | **{user2}** virou o rosto para o beijo de **{user1}**...",
        "💔 | **{user1}** tentou beijar **{user2}**, mas foi recusado(a)..."
    ],
    "beijo_force_success": [
        "😲 | **{user1}** roubou um beijo de **{user2}**! Que ousadia!",
        "💋 | **{user2}** foi pego(a) de surpresa por um beijo rápido e certeiro de **{user1}**!"
    ],
    "beijo_force_fail": [
        "😡 | **{user1}** tentou beijar **{user2}**, mas levou um tapa! 👋",
        "💢 | **{user2}** desviou e o beijo de **{user1}** acertou o ar. Whoosh!"
    ],
    
    # Mensagens de relacionamento
    "namorar_request": [
        "💝 | {user1} *está com o coração batendo forte por {user2}... Quer namorar comigo?*",
        "💘 | {user1} *não consegue mais esconder seus sentimentos por {user2}. Aceita namorar comigo?*"
    ],
    "noivar_request": [
        "💍 | {user1} *se ajoelha e abre uma caixinha para {user2}... Quer ser meu(s) noivo(a)?*",
        "💎 | {user1} *segura um anel brilhante e olha nos olhos de {user2}... Aceita ser meu(s) noivo(a)?*"
    ],
    "casar_request": [
        "👰‍♀️🤵‍♂️ | {user1} *está diante do altar, olhando nos olhos de {user2}... Aceita se casar comigo?*",
        "💒 | {user1} *segura as mãos de {user2}... Quer passar o resto da vida comigo?*"
    ],
    
    # Mensagens de término
    "terminar": [
        "💔 | **{user1}** e **{user2}** decidiram seguir caminhos separados...",
        "😢 | **{user1}** e **{user2}** terminaram seu relacionamento..."
    ],
    
    # Mensagens de viuvez
    "viuvez": [
        "🖤 | **{user1}** agora está de luto pela perda de **{user2}**...",
        "😭 | **{user1}** está de luto, pois **{user2}** partiu para outra dimensão..."
    ],
    
    # Mensagens de beijo de língua
    "beijo_de_lingua_request": [
        "👅💋 | {user1} *sussurra no ouvido de {user2}: 'Quer um beijo mais íntimo?'*",
        "🔥 | {user1} *olha profundamente nos olhos de {user2}... Quer um beijo de língua?*"
    ],
    "beijo_de_lingua_accept": [
        "😍 | **{user1}** e **{user2}** se entregaram a um beijo de língua apaixonado! 🔥",
        "💞 | **{user1}** e **{user2}** trocaram um beijo de língua intenso! Os anjos cantaram! 😇",
        "💋 | **{user1}** e **{user2}** se beijaram com muita paixão! Que cena quente! 🥵"
    ],
    "beijo_de_lingua_reject": [
        "😳 | **{user2}** recuou assustado(a) com o pedido de beijo de língua de **{user1}**...",
        "🙅‍♀️ | 'Não tão rápido!' **{user2}** recusou o beijo de língua de **{user1}**"
    ],
    "beijo_de_lingua_force_success": [
        "😲 | **{user1}** roubou um beijo de língua de **{user2}**! Que atrevido(a)!",
        "💥 | **{user1}** forçou um beijo de língua em **{user2}**, que ficou sem reação!"
    ],
    "beijo_de_lingua_force_fail": [
        "😡 | **{user1}** tentou forçar um beijo em **{user2}** e levou um tapa! 👋",
        "💢 | **{user2}** desviou e deu uma joelhada em **{user1}**! 'Respeite meu espaço!'"
    ],
    
    # Mensagens de oba-oba
    "oba_oba_request": [
        "😏 | {user1} *segura a mão de {user2} e sussurra: 'Vamos para um lugar mais reservado?'*",
        "🛏️ | {user1} *olha para {user2} com um sorriso malicioso... O que será que está pensando?*"
    ],
    "oba_oba_accept": [
        "🔞 | **{user1}** e **{user2}** foram para um lugar mais reservado... O que será que vão fazer? 😏",
        "💑 | **{user1}** pegou **{user2}** no colo e foi para o quarto! Ninguém viu mais eles naquela noite... 🌙"
    ],
    "oba_oba_reject": [
        "😤 | **{user2}** deu um tapa na cara de **{user1}**: 'Seu(a) sem-vergonha!'",
        "🚫 | 'Nem pensar!' **{user2}** recusou veementemente a proposta de **{user1}**"
    ]
}

# --- FUNÇÕES AUXILIARES --- #
def load_user_data():
    if os.path.exists(USER_DATA_FILE):
        try:
            with open(USER_DATA_FILE, 'r', encoding='utf-8') as f:
                return json.load(f)
        except (json.JSONDecodeError, FileNotFoundError):
            return {}
    return {}

def save_user_data(data):
    with open(USER_DATA_FILE, 'w', encoding='utf-8') as f:
        json.dump(data, f, ensure_ascii=False, indent=4)

def get_cooldown(user_data, user_id, action):
    user_id_str = str(user_id)
    cooldowns = user_data.get(user_id_str, {}).get('cooldowns', {})
    if action in cooldowns:
        end_time = datetime.fromisoformat(cooldowns[action])
        remaining = (end_time - datetime.utcnow()).total_seconds()
        return max(0, int(remaining))
    return 0

def set_cooldown(user_data, user_id, action, duration):
    user_id_str = str(user_id)
    if user_id_str not in user_data:
        user_data[user_id_str] = {}
    if 'cooldowns' not in user_data[user_id_str]:
        user_data[user_id_str]['cooldowns'] = {}
    end_time = datetime.utcnow() + timedelta(seconds=duration)
    user_data[user_id_str]['cooldowns'][action] = end_time.isoformat()
    save_user_data(user_data)

def get_relationship_status(user_data, user1_id, user2_id):
    user1_id_str = str(user1_id)
    user2_id_str = str(user2_id)

    user1_info = user_data.get(user1_id_str, {})
    user2_info = user_data.get(user2_id_str, {})

    partner1_id = user1_info.get('partner_id')
    partner2_id = user2_info.get('partner_id')

    # Verifica se são parceiros um do outro
    if partner1_id == user2_id and partner2_id == user1_id:
        # Retorna o status do primeiro usuário (deve ser o mesmo para ambos)
        return user1_info.get('status', 'SOLTEIRO')

    return 'SOLTEIRO'

def format_time(seconds):
    h, r = divmod(seconds, 3600)
    m, s = divmod(r, 60)
    return f"{h}h {m}m" if h > 0 else f"{m}m {s}s"

# --- LÓGICA DE RELACIONAMENTO ---

async def update_relationship_role(member: discord.Member, new_status: str) -> bool:
    """
    Atualiza os cargos de relacionamento de um membro.
    
    Esta função garante que apenas o cargo de relacionamento correspondente ao status atual
    esteja atribuído ao membro, removendo quaisquer outros cargos de relacionamento.
    
    Args:
        member: O membro do Discord cujos cargos serão atualizados
        new_status: O novo status de relacionamento (deve ser uma chave em RELATIONSHIP_ROLES)
        
    Returns:
        bool: True se a atualização foi bem-sucedida, False caso contrário
    """
    # Validação inicial dos parâmetros
    if not member or not member.guild or not member.guild.me:
        logger.error("Membro, servidor ou instância do bot inválidos")
        return False
        
    if not new_status or not isinstance(new_status, str):
        logger.error(f"Status de relacionamento inválido: {new_status}")
        return False
    
    # Normaliza o status para maiúsculas
    new_status = new_status.upper()
    
    # Verifica se o status é válido
    if new_status not in RELATIONSHIP_ROLES:
        logger.error(f"Status de relacionamento não reconhecido: {new_status}. Status válidos: {', '.join(RELATIONSHIP_ROLES.keys())}")
        return False
    
    logger.info(f"Iniciando atualização de cargo de relacionamento para {member} (ID: {member.id}). Novo status: {new_status}")
    
    try:
        # Verifica se o membro ainda está no servidor
        try:
            await member.guild.fetch_member(member.id)
        except discord.NotFound:
            logger.warning(f"Membro {member} não encontrado no servidor {member.guild.name}")
            return False
        except discord.HTTPException as e:
            logger.error(f"Erro ao buscar membro {member} no servidor: {e}")
            return False
        
        # 1. Remove todos os outros cargos de relacionamento
        removed_roles = 0
        roles_to_remove = []
        
        for status, role_id in RELATIONSHIP_ROLES.items():
            if status != new_status:  # Pula o novo cargo
                role = member.guild.get_role(role_id)
                if role and role in member.roles:
                    roles_to_remove.append(role)
        
        if roles_to_remove:
            try:
                await member.remove_roles(
                    *roles_to_remove, 
                    reason=f"Atualização automática: removendo cargos de relacionamento antigos para status {new_status}"
                )
                removed_roles = len(roles_to_remove)
                logger.info(f"Removidos {removed_roles} cargos de relacionamento de {member}")
            except discord.Forbidden as e:
                logger.error(f"Permissão negada ao remover cargos de {member}: {e}")
                return False
            except discord.HTTPException as e:
                logger.error(f"Erro de HTTP ao remover cargos de {member}: {e}")
                return False
        
        # 2. Obtém o novo cargo a ser adicionado
        new_role_id = RELATIONSHIP_ROLES[new_status]
        new_role = member.guild.get_role(new_role_id)
        
        if not new_role:
            logger.error(f"Cargo não encontrado para o status '{new_status}' (ID: {new_role_id}). Verifique as configurações.")
            return False
        
        # 3. Verifica se o cargo já está atribuído
        if new_role not in member.roles:
            try:
                await member.add_roles(
                    new_role, 
                    reason=f"Atualização automática: adicionando cargo de relacionamento para status {new_status}"
                )
                logger.info(f"Adicionado cargo de relacionamento '{new_role.name}' para {member}")
            except discord.Forbidden as e:
                logger.error(f"Permissão negada ao adicionar cargo {new_role.name} em {member}: {e}")
                return False
            except discord.HTTPException as e:
                logger.error(f"Erro de HTTP ao adicionar cargo {new_role.name} em {member}: {e}")
                return False
        else:
            logger.debug(f"O membro {member} já possui o cargo '{new_role.name}'. Nenhuma alteração necessária.")
        
        logger.info(f"Atualização de cargo de relacionamento concluída com sucesso para {member}. Novo status: {new_status}")
        return True
        
    except Exception as e:
        logger.error(f"ERRO ao atualizar cargo de relacionamento para {member}: {e}", exc_info=True)
        return False

async def send_announcement(interaction: discord.Interaction, message: str, embed: discord.Embed = None):
    """
    Envia um anúncio para o canal de anúncios configurado.
    
    Args:
        interaction: A interação do Discord
        message: Mensagem a ser enviada
        embed: Embed opcional para incluir no anúncio
    """
    try:
        if not interaction or not interaction.guild:
            logger.warning("Não foi possível enviar anúncio: interação ou guild inválida")
            return
            
        channel = interaction.guild.get_channel(ANNOUNCEMENTS_CHANNEL_ID)
        if channel:
            try:
                await channel.send(message, embed=embed)
                logger.info(f"Anúncio enviado para o canal {channel.name}")
            except discord.Forbidden:
                logger.error(f"Sem permissão para enviar mensagem no canal de anúncios {channel.name}")
            except discord.HTTPException as e:
                logger.error(f"Erro ao enviar anúncio: {e}")
        else:
            logger.warning(f"Canal de anúncios com ID {ANNOUNCEMENTS_CHANNEL_ID} não encontrado")
            
    except Exception as e:
        logger.error(f"Erro inesperado em send_announcement: {e}", exc_info=True)

# --- LÓGICA DE INTERAÇÃO --- #

class ActionRequestView(discord.ui.View):
    def __init__(self, from_user: discord.Member, to_user: discord.Member, action_name: str):
        super().__init__(timeout=120.0)
        self.from_user = from_user
        self.to_user = to_user
        self.action_name = action_name.replace(' ', '_')
        self.message = None

    async def interaction_check(self, interaction: discord.Interaction) -> bool:
        return interaction.user.id == self.to_user.id

    async def update_message(self, content: str, view: Optional[discord.ui.View] = None):
        if self.message:
            await self.message.edit(content=content, view=view)

    @discord.ui.button(label="Aceitar", style=discord.ButtonStyle.success)
    async def accept(self, interaction: discord.Interaction, button: discord.ui.Button):
        self.stop()
        key = f"{self.action_name}_accept"
        msg_template = random.choice(MESSAGE_VARIATIONS.get(key, ["Pedido aceito."]))
        response_msg = msg_template.format(user1=self.from_user.mention, user2=self.to_user.mention)
        await send_announcement(interaction, response_msg)
        await interaction.response.defer()
        await self.update_message(f"{self.to_user.mention} aceitou o pedido!", view=None)

    @discord.ui.button(label="Recusar", style=discord.ButtonStyle.danger)
    async def reject(self, interaction: discord.Interaction, button: discord.ui.Button):
        self.stop()
        key = f"{self.action_name}_reject"
        msg_template = random.choice(MESSAGE_VARIATIONS.get(key, ["Pedido recusado."]))
        response_msg = msg_template.format(user1=self.from_user.mention, user2=self.to_user.mention)
        await send_announcement(interaction, response_msg)
        await interaction.response.defer()
        await self.update_message(f"{self.to_user.mention} recusou o pedido.", view=None)

    async def on_timeout(self):
        await self.update_message("Tempo esgotado! O pedido foi ignorado.", view=None)

async def handle_force_action(interaction: discord.Interaction, target_user: discord.Member, action_name: str):
    success = random.choice([True, False])
    user1 = interaction.user.mention
    user2 = target_user.mention
    
    action_key = action_name.replace(' ', '_')
    if success:
        msg_key = f"{action_key}_force_success"
    else:
        msg_key = f"{action_key}_force_fail"
    
    message_template = random.choice(MESSAGE_VARIATIONS.get(msg_key, ["Ação forçada indefinida."]))
    message = message_template.format(user1=user1, user2=user2)
    await interaction.response.send_message(message)

async def handle_request_action(interaction: discord.Interaction, target_user: discord.Member, action_name: str):
    view = ActionRequestView(interaction.user, target_user, action_name)
    
    embed = discord.Embed(
        description=f"{interaction.user.mention} está convidando {target_user.mention} para um(a) **{action_name}**.",
        color=discord.Color.blurple()
    )
    embed.set_author(name=f"Pedido de {action_name.capitalize()}", icon_url=interaction.user.display_avatar.url)
    embed.set_thumbnail(url=target_user.display_avatar.url)
    
    msg_template = random.choice(MESSAGE_VARIATIONS.get(f"{action_name.replace(' ', '_')}_request", ["{user1} quer um(a) {action_name} com {user2}"]))
    initial_msg = msg_template.format(user1=interaction.user.mention, user2=target_user.mention, action_name=action_name)
    
    await interaction.response.send_message(initial_msg, embed=embed, view=view)
    view.message = await interaction.original_response()

# --- COMANDOS --- #

class Relacionamento(commands.Cog):
    def __init__(self, bot: commands.Bot):
        self.bot = bot

    async def handle_member_leave(self, member: discord.Member):
        """Chamado pelo Gerenciador quando um membro sai."""
        user_data = load_user_data()
        member_id_str = str(member.id)

        if member_id_str not in user_data or 'partner_id' not in user_data[member_id_str]:
            return # Membro não estava em um relacionamento

        partner_id = user_data[member_id_str].get('partner_id')
        partner_member = member.guild.get_member(partner_id)

        # Se o parceiro ainda está no servidor
        if partner_member:
            partner_id_str = str(partner_id)
            new_status = "VIUVO"

            # Atualiza os dados do parceiro
            if partner_id_str not in user_data:
                user_data[partner_id_str] = {}
            user_data[partner_id_str]['status'] = new_status
            if 'partner_id' in user_data[partner_id_str]:
                del user_data[partner_id_str]['partner_id']

            await update_relationship_role(partner_member, new_status)

            # Anuncia a viuvez
            channel = member.guild.get_channel(ANNOUNCEMENTS_CHANNEL_ID)
            if channel:
                await channel.send(f"🖤 Com grande pesar, anunciamos que {partner_member.mention} agora é viúvo(a), pois **{member.display_name}** nos deixou.")
        
        # Remove os dados do membro que saiu
        del user_data[member_id_str]
        save_user_data(user_data)

    @app_commands.command(name="abraco", description="Dá um abraço em alguém.")
    @app_commands.describe(
        usuario="A pessoa que você quer abraçar.",
        modo="Escolha entre 'pedir' ou 'forçar' o abraço."
    )
    @app_commands.choices(modo=[
        app_commands.Choice(name="Pedir", value="pedir"),
        app_commands.Choice(name="Forçar", value="forcar"),
    ])
    async def abraco(self, interaction: discord.Interaction, usuario: discord.Member, modo: app_commands.Choice[str] = 'pedir'):
        action_name = "abraco"
        modo_value = modo.value if isinstance(modo, app_commands.Choice) else modo

        if usuario.id == interaction.user.id:
            await interaction.response.send_message("Você não pode interagir consigo mesmo!", ephemeral=True)
            return

        if modo_value == 'forcar':
            await handle_force_action(interaction, usuario, action_name)
        else: # 'pedir'
            await handle_request_action(interaction, usuario, action_name)
    
    @app_commands.command(name="beijo", description="Dá um beijo em alguém.")
    @app_commands.describe(
        usuario="A pessoa que você quer beijar.",
        modo="Escolha entre 'pedir' ou 'forçar' o beijo."
    )
    @app_commands.choices(modo=[
        app_commands.Choice(name="Pedir", value="pedir"),
        app_commands.Choice(name="Forçar", value="forcar"),
    ])
    async def beijo(self, interaction: discord.Interaction, usuario: discord.Member, modo: app_commands.Choice[str] = 'pedir'):
        action_name = "beijo"
        modo_value = modo.value if isinstance(modo, app_commands.Choice) else modo

        if usuario.id == interaction.user.id:
            await interaction.response.send_message("Você não pode interagir consigo mesmo!", ephemeral=True)
            return

        if modo_value == 'forcar':
            await handle_force_action(interaction, usuario, action_name)
        else: # 'pedir'
            await handle_request_action(interaction, usuario, action_name)

    @app_commands.command(name="beijo_de_lingua", description="Dá um beijo de língua em alguém.")
    @app_commands.describe(
        usuario="A pessoa que você quer beijar.",
        modo="Escolha entre 'pedir' ou 'forçar' o beijo."
    )
    @app_commands.choices(modo=[
        app_commands.Choice(name="Pedir", value="pedir"),
        app_commands.Choice(name="Forçar", value="forcar"),
    ])
    async def beijo_de_lingua(self, interaction: discord.Interaction, usuario: discord.Member, modo: app_commands.Choice[str] = 'pedir'):
        action_name = "beijo de lingua"
        modo_value = modo.value if isinstance(modo, app_commands.Choice) else modo

        if usuario.id == interaction.user.id:
            await interaction.response.send_message("Você não pode interagir consigo mesmo!", ephemeral=True)
            return

        if modo_value == 'forcar':
            user_data = load_user_data()
            relationship = get_relationship_status(user_data, interaction.user.id, usuario.id)
            if relationship == 'SOLTEIRO':
                await interaction.response.send_message("Vocês precisam estar em um relacionamento para forçar um beijo de língua!", ephemeral=True)
                return
            await handle_force_action(interaction, usuario, action_name)
        else: # 'pedir'
            await handle_request_action(interaction, usuario, action_name)

    @app_commands.command(name="oba_oba", description="Convida alguém para um... momento especial.")
    @app_commands.describe(
        usuario="A pessoa que você quer convidar."
    )
    async def oba_oba(self, interaction: discord.Interaction, usuario: discord.Member):
        action_name = "oba_oba"

        if usuario.id == interaction.user.id:
            await interaction.response.send_message("Você não pode interagir consigo mesmo!", ephemeral=True)
            return

        # Oba Oba é apenas por pedido
        await handle_request_action(interaction, usuario, action_name)

    
    # --- COMANDOS DE RELACIONAMENTO ---

    @app_commands.command(name="namorar", description="Peça alguém em namoro.")
    @app_commands.describe(usuario="A pessoa que você quer pedir em namoro.")
    async def namorar(self, interaction: discord.Interaction, usuario: discord.Member):
        if usuario.id == interaction.user.id:
            return await interaction.response.send_message("Você não pode namorar a si mesmo!", ephemeral=True)

        user_data = load_user_data()
        author_status = user_data.get(str(interaction.user.id), {}).get('status', 'SOLTEIRO')
        target_status = user_data.get(str(usuario.id), {}).get('status', 'SOLTEIRO')

        allowed_statuses = ['SOLTEIRO', 'DIVORCIADO', 'VIUVO']
        if author_status not in allowed_statuses or target_status not in allowed_statuses:
            return await interaction.response.send_message("Ambos precisam estar solteiros, divorciados ou viúvos para começar um namoro.", ephemeral=True)

        view = RelationshipRequestView(interaction.user, usuario, "NAMORANDO")
        await interaction.response.send_message(f"{usuario.mention}, {interaction.user.mention} está te pedindo em namoro! O que você responde?", view=view)
        view.message = await interaction.original_response()

    @app_commands.command(name="noivar", description="Peça seu parceiro(a) em noivado.")
    @app_commands.describe(usuario="A pessoa com quem você quer noivar.")
    async def noivar(self, interaction: discord.Interaction, usuario: discord.Member):
        if usuario.id == interaction.user.id:
            return await interaction.response.send_message("Você não pode noivar com si mesmo!", ephemeral=True)

        user_data = load_user_data()
        relationship = get_relationship_status(user_data, interaction.user.id, usuario.id)

        if relationship != 'NAMORANDO':
            return await interaction.response.send_message("Vocês precisam estar namorando para noivar!", ephemeral=True)

        view = RelationshipRequestView(interaction.user, usuario, "NOIVO")
        await interaction.response.send_message(f"{usuario.mention}, {interaction.user.mention} está te pedindo em noivado! O que você responde?", view=view)
        view.message = await interaction.original_response()

    @app_commands.command(name="casar", description="Peça seu noivo(a) em casamento.")
    @app_commands.describe(usuario="A pessoa com quem você quer casar.")
    async def casar(self, interaction: discord.Interaction, usuario: discord.Member):
        if usuario.id == interaction.user.id:
            return await interaction.response.send_message("Você não pode casar com si mesmo!", ephemeral=True)

        user_data = load_user_data()
        relationship = get_relationship_status(user_data, interaction.user.id, usuario.id)

        if relationship != 'NOIVO':
            return await interaction.response.send_message("Vocês precisam estar noivos para casar!", ephemeral=True)

        view = RelationshipRequestView(interaction.user, usuario, "CASADO")
        await interaction.response.send_message(f"{usuario.mention}, {interaction.user.mention} está te pedindo em casamento! O que você responde?", view=view)
        view.message = await interaction.original_response()

    @app_commands.command(name="terminar", description="Termine seu relacionamento atual.")
    async def terminar(self, interaction: discord.Interaction):
        user_data = load_user_data()
        user_id_str = str(interaction.user.id)
        user_info = user_data.get(user_id_str, {})
        current_status = user_info.get('status', 'SOLTEIRO')
        partner_id = user_info.get('partner_id')

        if current_status in ['SOLTEIRO', 'DIVORCIADO', 'VIUVO'] or not partner_id:
            return await interaction.response.send_message("Você não está em um relacionamento para terminar.", ephemeral=True)

        partner = interaction.guild.get_member(partner_id)
        new_status = 'DIVORCIADO' if current_status == 'CASADO' else 'SOLTEIRO'

        # Atualiza o usuário que iniciou o término
        user_data[user_id_str]['status'] = new_status
        if 'partner_id' in user_data[user_id_str]:
            del user_data[user_id_str]['partner_id']
        await update_relationship_role(interaction.user, new_status)

        # Atualiza o parceiro, se ele estiver no servidor
        if partner:
            partner_id_str = str(partner.id)
            if partner_id_str not in user_data:
                user_data[partner_id_str] = {}
            user_data[partner_id_str]['status'] = new_status
            if 'partner_id' in user_data[partner_id_str]:
                del user_data[partner_id_str]['partner_id']
            await update_relationship_role(partner, new_status)
            await send_announcement(interaction, f"💔 O relacionamento entre {interaction.user.mention} e {partner.mention} chegou ao fim.")
        else:
            # Se o parceiro não está no servidor, apenas anuncia o término do lado do autor
            await send_announcement(interaction, f"💔 {interaction.user.mention} terminou seu relacionamento.")

        save_user_data(user_data)
        await interaction.response.send_message("Você terminou seu relacionamento.", ephemeral=True)

    @commands.Cog.listener()
    async def on_member_remove(self, member: discord.Member):
        user_data = load_user_data()
        member_id_str = str(member.id)

        # Verifica se o membro que saiu tinha um parceiro
        member_info = user_data.get(member_id_str)
        if not member_info or 'partner_id' not in member_info:
            return # Não estava em relacionamento

        partner_id = member_info.get('partner_id')
        partner_member = member.guild.get_member(partner_id)

        # Se o parceiro ainda está no servidor
        if partner_member:
            partner_id_str = str(partner_id)
            new_status = "VIUVO"

            # Atualiza os dados do parceiro
            if partner_id_str not in user_data:
                user_data[partner_id_str] = {}
            user_data[partner_id_str]['status'] = new_status
            if 'partner_id' in user_data[partner_id_str]:
                del user_data[partner_id_str]['partner_id']

            # Atualiza o cargo
            await update_relationship_role(partner_member, new_status)

            # Anuncia a viuvez
            channel = member.guild.get_channel(ANNOUNCEMENTS_CHANNEL_ID)
            if channel:
                await channel.send(f"🖤 Com grande pesar, anunciamos que {partner_member.mention} agora é viúvo(a), pois **{member.display_name}** nos deixou.")
        
        # Remove os dados do membro que saiu
        if member_id_str in user_data:
            del user_data[member_id_str]

        save_user_data(user_data)

async def change_relationship_status(interaction: discord.Interaction, from_user: discord.Member, to_user: discord.Member, new_status: str):
    user_data = load_user_data()
    from_id_str = str(from_user.id)
    to_id_str = str(to_user.id)
    
    # Atualiza os dados do remetente
    if from_id_str not in user_data:
        user_data[from_id_str] = {}
    user_data[from_id_str]['status'] = new_status
    user_data[from_id_str]['partner_id'] = to_user.id
    
    # Atualiza os dados do destinatário
    if to_id_str not in user_data:
        user_data[to_id_str] = {}
    user_data[to_id_str]['status'] = new_status
    user_data[to_id_str]['partner_id'] = from_user.id
    
    save_user_data(user_data)
    
    # Atualiza os cargos
    await update_relationship_role(from_user, new_status)
    await update_relationship_role(to_user, new_status)
    
    # Envia mensagem de sucesso
    status_names = {
        'NAMORANDO': 'namorando',
        'NOIVO': 'noivos',
        'CASADO': 'casados',
        'SOLTEIRO': 'solteiros',
        'VIUVO': 'viúvos',
        'DIVORCIADO': 'divorciados'
    }
    
    status_name = status_names.get(new_status, new_status.lower())
    
    if new_status in ['NAMORANDO', 'NOIVO', 'CASADO']:
        await send_announcement(
            interaction,
            f"🎉 Parabéns! {from_user.mention} e {to_user.mention} agora estão {status_name}!",
            color=discord.Color.pink()
        )
    elif new_status in ['SOLTEIRO', 'DIVORCIADO', 'VIUVO']:
        await send_announcement(
            interaction,
            f"💔 {from_user.mention} e {to_user.mention} agora estão {status_name}.",
            color=discord.Color.dark_grey()
        )

async def setup(bot: commands.Bot):
    await bot.add_cog(Relacionamento(bot))

class RelationshipRequestView(discord.ui.View):
    def __init__(self, from_user: discord.Member, to_user: discord.Member, new_status: str):
        super().__init__(timeout=180.0)
        self.from_user = from_user
        self.to_user = to_user
        self.new_status = new_status
        self.message = None

    async def interaction_check(self, interaction: discord.Interaction) -> bool:
        return interaction.user.id == self.to_user.id

    @discord.ui.button(label="Aceitar", style=discord.ButtonStyle.success)
    async def accept(self, interaction: discord.Interaction, button: discord.ui.Button):
        await change_relationship_status(interaction, self.from_user, self.to_user, self.new_status)
        await interaction.response.defer()
        if self.message: await self.message.edit(content=f"{self.to_user.mention} aceitou o pedido!", view=None)
        self.stop()

    @discord.ui.button(label="Recusar", style=discord.ButtonStyle.danger)
    async def reject(self, interaction: discord.Interaction, button: discord.ui.Button):
        await interaction.response.send_message(f"{self.to_user.mention} recusou o pedido de namoro de {self.from_user.mention}.", ephemeral=True)
        if self.message: await self.message.edit(content=f"{self.to_user.mention} recusou o pedido.", view=None)
        self.stop()

    async def on_timeout(self):
        request_type = {
            "NAMORANDO": "Pedido de namoro",
            "NOIVO": "Pedido de noivado",
            "CASADO": "Pedido de casamento"
        }.get(self.new_status, "Pedido")
        if self.message: await self.message.edit(content=f"{request_type} expirou!", view=None)
