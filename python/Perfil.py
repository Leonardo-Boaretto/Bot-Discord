import os
import json
import logging
import discord
from discord.ext import commands
from discord import app_commands
from typing import Optional, Dict, Any

# Configuração de logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

from python.Relacionamento import get_relationship_status  # Importa a função de status

# --- Configuração ---
import os
BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
USER_DATA_FILE = os.path.join(BASE_DIR, 'user_data.json')

# --- Funções Auxiliares ---
def load_user_data() -> Dict[str, Any]:
    """Carrega os dados dos usuários do arquivo JSON."""
    try:
        if os.path.exists(USER_DATA_FILE):
            with open(USER_DATA_FILE, 'r', encoding='utf-8') as f:
                return json.load(f)
        return {}
    except json.JSONDecodeError as e:
        logger.error(f"Erro ao decodificar o arquivo {USER_DATA_FILE}: {e}")
        return {}
    except Exception as e:
        logger.error(f"Erro inesperado ao carregar dados do usuário: {e}", exc_info=True)
        return {}

def save_user_data(data: Dict[str, Any]) -> bool:
    """Salva os dados dos usuários no arquivo JSON.
    
    Returns:
        bool: True se os dados foram salvos com sucesso, False caso contrário.
    """
    try:
        # Cria o diretório se não existir
        os.makedirs(os.path.dirname(USER_DATA_FILE), exist_ok=True)
        
        # Salva em um arquivo temporário primeiro
        temp_file = f"{USER_DATA_FILE}.tmp"
        with open(temp_file, 'w', encoding='utf-8') as f:
            json.dump(data, f, ensure_ascii=False, indent=4)
            
        # Substitui o arquivo antigo pelo novo
        if os.path.exists(USER_DATA_FILE):
            os.replace(temp_file, USER_DATA_FILE)
        else:
            os.rename(temp_file, USER_DATA_FILE)
            
        return True
    except (IOError, OSError, json.JSONEncodeError) as e:
        logger.error(f"Erro ao salvar dados do usuário: {e}", exc_info=True)
        # Tenta remover o arquivo temporário em caso de erro
        try:
            if os.path.exists(temp_file):
                os.remove(temp_file)
        except:
            pass
        return False
    except Exception as e:
        logger.error(f"Erro inesperado ao salvar dados do usuário: {e}", exc_info=True)
        return False

# --- Configuração de Ranks ---
RANK_ROLES = {
    "RANK S": 1403411631584837793,
    "RANK A": 1403411308719898836,
    "RANK B": 1403411420594311208,
    "RANK C": 1403411461111288020,
    "RANK D": 1403411226880638987,
    "RANK E": 1403411176305463326,
}

def get_user_rank(member: discord.Member) -> str:
    """Retorna o rank mais alto que o membro possui.
    
    Args:
        member: O membro do Discord para verificar o rank
        
    Returns:
        str: O nome do rank mais alto ou "Sem Rank" se não tiver nenhum
    """
    if not member or not hasattr(member, 'roles'):
        return "Sem Rank"
        
    try:
        for rank, role_id in RANK_ROLES.items():
            if discord.utils.get(member.roles, id=role_id):
                return rank
        return "Sem Rank"
    except Exception as e:
        logger.error(f"Erro ao obter rank de {member}: {e}", exc_info=True)
        return "Erro ao verificar rank"

class Perfil(commands.Cog):
    def __init__(self, bot: commands.Bot):
        self.bot = bot

    @app_commands.command(name="criar-perfil", description="Cria seu perfil no servidor.")
    @app_commands.describe(
        apelido="Seu apelido no servidor.",
        descricao="Sua descrição de perfil."
    )
    async def criar_perfil(self, interaction: discord.Interaction, apelido: str, descricao: str):
        user_id = str(interaction.user.id)
        user_data = load_user_data()

        if user_id in user_data:
            await interaction.response.send_message("❌ Você já tem um perfil! Use `/editar-perfil` para alterá-lo.", ephemeral=True)
            return

        user_data[user_id] = {
            'apelido': apelido,
            'description': descricao,
            'balance': 50,
            'status': 'SOLTEIRO',
            'partner_id': None,
            'last_mined': None
        }
        save_user_data(user_data)

        await interaction.response.send_message("✅ Perfil criado com sucesso! Use `/perfil` para vê-lo.", ephemeral=True)

    @app_commands.command(name="editar-perfil", description="Edita seu apelido ou descrição.")
    @app_commands.describe(
        apelido="Seu novo apelido.",
        descricao="Sua nova descrição."
    )
    async def editar_perfil(self, interaction: discord.Interaction, apelido: Optional[str] = None, descricao: Optional[str] = None):
        user_id = str(interaction.user.id)
        user_data = load_user_data()

        if user_id not in user_data:
            await interaction.response.send_message("❌ Você ainda não tem um perfil. Use `/criar-perfil` primeiro.", ephemeral=True)
            return

        if apelido:
            user_data[user_id]['apelido'] = apelido
        if descricao:
            user_data[user_id]['description'] = descricao
        
        save_user_data(user_data)
        await interaction.response.send_message("✅ Perfil atualizado com sucesso!", ephemeral=True)

    @app_commands.command(name="perfil", description="Mostra o perfil de um usuário.")
    @app_commands.describe(usuario="O usuário para ver o perfil (opcional, padrão: você mesmo)")
    async def perfil(self, interaction: discord.Interaction, usuario: Optional[discord.Member] = None):
        target_user = usuario or interaction.user
        user_id = str(target_user.id)
        user_data = load_user_data()

        if user_id not in user_data:
            msg = f"O usuário {target_user.mention} ainda não tem um perfil. Peça para ele usar `/criar-perfil`."
            if target_user == interaction.user:
                msg = "Você ainda não tem um perfil. Use `/criar-perfil` para começar."
            await interaction.response.send_message(msg, ephemeral=True)
            return

        profile = user_data[user_id]

        embed = discord.Embed(
            title=f"{profile.get('apelido', target_user.display_name)}",
            description=f'"_{profile.get("description", "Sem descrição..." )}_"',
            color=target_user.color or discord.Color.purple()
        )
        embed.set_thumbnail(url=target_user.display_avatar.url)

        # --- Campos de Informação ---
        embed.add_field(name="💰 Saldo", value=f"`{profile.get('balance', 0):.2f}` moedas", inline=True)
        
        # Obtém o status do relacionamento
        user_data = load_user_data()
        status_info = profile.get('status', 'SOLTEIRO')
        partner_id = profile.get('partner_id')
        
        if partner_id:
            partner = interaction.guild.get_member(partner_id)
            if partner:
                status_info = f"{status_info} com {partner.mention}"
            else:
                status_info = f"{status_info} (parceiro não está mais no servidor)"
                
        embed.add_field(name="❤️ Status", value=status_info, inline=True)
        
        rank_info = get_user_rank(target_user)
        embed.add_field(name="🏆 Rank", value=rank_info, inline=True)

        embed.set_footer(text=f"ID do Usuário: {target_user.id}")

        await interaction.response.send_message(embed=embed, ephemeral=True)

async def setup(bot: commands.Bot):
    await bot.add_cog(Perfil(bot))