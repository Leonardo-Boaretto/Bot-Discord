import asyncio
from typing import List, Dict, Optional, Set
import discord
import logging

# Configuração de logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# Defina a hierarquia dos cargos de rank aqui (do menor para o maior)
RANK_HIERARCHY = [
    1403411176305463326,  # RANK E - menor nível
    1403411226880638987,  # RANK D
    1403411461111288020,  # RANK C
    1403411420594311208,  # RANK B
    1403411308719898836,  # RANK A
    1403411631584837793,  # RANK S - maior nível
]

def get_highest_role(member: discord.Member, role_ids: List[int]) -> Optional[discord.Role]:
    """Retorna o cargo mais alto da hierarquia que o membro possui."""
    member_role_ids = {role.id for role in member.roles}
    
    # Percorre a hierarquia do maior para o menor
    for role_id in reversed(role_ids):
        if role_id in member_role_ids:
            return discord.utils.get(member.guild.roles, id=role_id)
    return None

async def cleanup_rank_roles(member: discord.Member) -> None:
    """Remove todos os cargos de rank, mantendo apenas o mais alto."""
    if not RANK_HIERARCHY:
        return
    
    try:
        highest_role = get_highest_role(member, RANK_HIERARCHY)
        if not highest_role:
            return
            
        # Remove todos os cargos de rank, exceto o mais alto
        roles_to_remove = []
        try:
            for role_id in RANK_HIERARCHY:
                if role_id != highest_role.id:
                    role = discord.utils.get(member.guild.roles, id=role_id)
                    if role and role in member.roles:
                        roles_to_remove.append(role)
            
            if roles_to_remove:
                try:
                    await member.remove_roles(*roles_to_remove, reason="Limpeza automática de cargos de rank")
                    logger.info(f"Removidos {len(roles_to_remove)} cargos de rank de {member}")
                except discord.Forbidden:
                    logger.error(f"Sem permissão para remover cargos de {member}")
                except discord.HTTPException as e:
                    logger.error(f"Erro ao remover cargos de {member}: {e}")
        except Exception as e:
            logger.error(f"Erro inesperado em cleanup_rank_roles para {member}: {e}", exc_info=True)

    except Exception as e:
        logger.error(f"Erro inesperado em cleanup_rank_roles para {member}: {e}", exc_info=True)

async def cleanup_relationship_roles(member: discord.Member) -> None:
    """Remove todos os cargos de relacionamento, mantendo apenas o mais recente."""
    try:
        from python.Relacionamento import RELATIONSHIP_ROLES
        
        # Obtém o status atual do membro
        from python.Relacionamento import load_user_data
        user_data = load_user_data()
        user_id = str(member.id)
        
        if not user_data or user_id not in user_data or 'status' not in user_data[user_id]:
            return
            
        current_status = user_data[user_id].get('status', '').upper()
        if not current_status or current_status not in RELATIONSHIP_ROLES:
            return
            
        current_role_id = RELATIONSHIP_ROLES[current_status]
        roles_to_remove = []
        
        try:
            # Primeiro verifica se o membro já tem o cargo correto
            current_role = discord.utils.get(member.guild.roles, id=current_role_id)
            has_correct_role = current_role in member.roles if current_role else False
            
            # Verifica se tem algum cargo de relacionamento que não deveria ter
            for status, role_id in RELATIONSHIP_ROLES.items():
                if status != current_status:
                    role = discord.utils.get(member.guild.roles, id=role_id)
                    if role and role in member.roles:
                        roles_to_remove.append(role)
            
            # Se não tem o cargo correto, adiciona
            if current_role and not has_correct_role:
                try:
                    await member.add_roles(current_role, reason="Atualização de status de relacionamento")
                    logger.info(f"Adicionado cargo de relacionamento {current_role.name} para {member}")
                except discord.Forbidden:
                    logger.error(f"Sem permissão para adicionar cargo de relacionamento para {member}")
                except discord.HTTPException as e:
                    logger.error(f"Erro ao adicionar cargo de relacionamento para {member}: {e}")
            
            # Remove os cargos antigos
            if roles_to_remove:
                try:
                    await member.remove_roles(*roles_to_remove, reason="Limpeza automática de cargos de relacionamento")
                    logger.info(f"Removidos {len(roles_to_remove)} cargos de relacionamento de {member}")
                except discord.Forbidden:
                    logger.error(f"Sem permissão para remover cargos de relacionamento de {member}")
                except discord.HTTPException as e:
                    logger.error(f"Erro ao remover cargos de relacionamento de {member}: {e}")
                    
        except Exception as e:
            logger.error(f"Erro inesperado em cleanup_relationship_roles para {member}: {e}", exc_info=True)

    except Exception as e:
        logger.error(f"Erro inesperado em cleanup_relationship_roles para {member}: {e}", exc_info=True)

async def check_member_roles(member: discord.Member) -> None:
    """
    Verifica e limpa os cargos de rank e relacionamento de um membro.
    
    Args:
        member: O membro do Discord cujos cargos serão verificados
        
    Esta função executa as seguintes verificações:
    1. Verifica permissões do bot
    2. Limpa cargos de rank duplicados (mantendo apenas o mais alto)
    3. Atualiza cargos de relacionamento de acordo com o status atual
    """
    if not member or not member.guild or not member.guild.me:
        logger.warning("Membro, servidor ou bot não disponível")
        return
        
    try:
        # Log de início da verificação
        logger.info(f"Iniciando verificação de cargos para {member} (ID: {member.id}) no servidor {member.guild.name}")
        
        # Verifica se o bot tem permissão para gerenciar cargos
        if not member.guild.me.guild_permissions.manage_roles:
            logger.error(f"Sem permissão para gerenciar cargos no servidor {member.guild.name}")
            return
        
        # Verifica se o membro ainda está no servidor
        try:
            await member.guild.fetch_member(member.id)
        except discord.NotFound:
            logger.warning(f"Membro {member} não encontrado no servidor {member.guild.name}")
            return
        except discord.HTTPException as e:
            logger.error(f"Erro ao buscar membro {member} no servidor: {e}")
            return
        
        # Executa as verificações em paralelo
        logger.debug(f"Iniciando limpeza de cargos para {member}")
        
        # Usando gather para executar as tarefas em paralelo
        results = await asyncio.gather(
            cleanup_rank_roles(member),
            cleanup_relationship_roles(member),
            return_exceptions=True
        )
        
        # Verifica se houve erros nas tarefas
        for i, result in enumerate(results):
            if isinstance(result, Exception):
                task_name = "limpeza de rank" if i == 0 else "limpeza de relacionamento"
                logger.error(f"Erro na tarefa de {task_name} para {member}: {result}", exc_info=result)
        
        logger.info(f"Verificação de cargos concluída para {member}")
        
    except discord.Forbidden as e:
        logger.error(f"Permissão negada ao verificar cargos de {member}: {e}")
    except discord.HTTPException as e:
        logger.error(f"Erro de HTTP ao verificar cargos de {member}: {e}")
    except Exception as e:
        logger.error(f"Erro inesperado ao verificar cargos de {member}: {e}", exc_info=True)
    finally:
        # Pequena pausa para evitar rate limits
        await asyncio.sleep(0.5)
