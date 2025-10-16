import discord
from discord.ext import commands
from discord import app_commands

from typing import Literal
import json
from datetime import datetime
import uuid

# --- IDs ---
MESTRE_ROLE_ID = 1403410743793025165
RANK_A_ROLE_ID = 1403411308719898836  # Corrigido com ID fornecido
RANK_S_ROLE_ID = 1403411631584837793  # Corrigido com ID fornecido
MODERADOR_ROLE_ID = 1403412056966959334  # Corrigido com ID fornecido

RPG_PLAYER_ROLE_ID = 1403411120441790464

# Lista de cargos que podem ser solicitados
REQUESTABLE_ROLES = {
    "RPG Player": RPG_PLAYER_ROLE_ID,
    # Adicione outros cargos de ranking aqui quando tiver os IDs
}

# Cargos que podem solicitar
REQUESTER_ROLE_IDS = {MESTRE_ROLE_ID, RANK_A_ROLE_ID, RANK_S_ROLE_ID}

class ApprovalView(discord.ui.View):
    def __init__(self, target_user: discord.Member, requested_role: discord.Role, requester: discord.Member):
        super().__init__(timeout=86400) # 24 horas para aprovar
        self.target_user = target_user
        self.requested_role = requested_role
        self.requester = requester

    @discord.ui.button(label="Aprovar", style=discord.ButtonStyle.success)
    async def approve(self, interaction: discord.Interaction, button: discord.ui.Button):
        try:
            # TODO: Adicionar lógica para remover outros cargos de rank
            await self.target_user.add_roles(self.requested_role, reason=f"Aprovado por {interaction.user.display_name}")
            await interaction.response.send_message(f"✅ Cargo **{self.requested_role.name}** aprovado para {self.target_user.mention}.", ephemeral=True)
            await self.requester.send(f"Sua solicitação de cargo para {self.target_user.mention} foi **aprovada**.")
        except discord.HTTPException:
            await interaction.response.send_message("❌ Erro ao adicionar o cargo.", ephemeral=True)
        self.stop()
        # Desabilitar botões após o clique
        for item in self.children:
            item.disabled = True
        await interaction.message.edit(view=self)

    @discord.ui.button(label="Recusar", style=discord.ButtonStyle.danger)
    async def reject(self, interaction: discord.Interaction, button: discord.ui.Button):
        await interaction.response.send_message(f"❌ Solicitação de cargo para {self.target_user.mention} recusada.", ephemeral=True)
        await self.requester.send(f"Sua solicitação de cargo para {self.target_user.mention} foi **recusada**.")
        self.stop()
        for item in self.children:
            item.disabled = True
        await interaction.message.edit(view=self)


import os
BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
EVENTOS_FILE = os.path.join(BASE_DIR, 'eventos.json')

def load_events():
    try:
        with open(EVENTOS_FILE, 'r', encoding='utf-8') as f:
            return json.load(f)
    except (FileNotFoundError, json.JSONDecodeError):
        return {}

def save_events(data):
    with open(EVENTOS_FILE, 'w', encoding='utf-8') as f:
        json.dump(data, f, indent=4)

class EventView(discord.ui.View):
    def __init__(self, event_id):
        super().__init__(timeout=None) # Persistente
        self.event_id = event_id

    @discord.ui.button(label="Participar", style=discord.ButtonStyle.primary, custom_id=f"participar_button")
    async def participar(self, interaction: discord.Interaction, button: discord.ui.Button):
        events = load_events()
        event = events.get(self.event_id)

        if not event:
            return await interaction.response.send_message("❌ Este evento não existe mais.", ephemeral=True)

        user_id_str = str(interaction.user.id)

        if user_id_str in event['participantes']:
            return await interaction.response.send_message("✅ Você já está participando deste evento!", ephemeral=True)

        event['participantes'].append(user_id_str)
        save_events(events)

        # Atualizar o embed
        original_embed = interaction.message.embeds[0]
        original_embed.set_field_at(2, name="👥 Participantes", value=f"{len(event['participantes'])} confirmados", inline=True)

        await interaction.message.edit(embed=original_embed)
        await interaction.response.send_message("🎉 Inscrição confirmada! Você está participando do evento.", ephemeral=True)

class ComandosComplexos(commands.Cog):
    def __init__(self, bot: commands.Bot):
        self.bot = bot

    @app_commands.command(name="solicitar-cargo", description="Solicita um cargo para outro usuário (requer aprovação).")
    @app_commands.describe(usuario="O usuário para quem você está solicitando o cargo.", cargo="O cargo que você deseja solicitar.")
    async def solicitar_cargo(self, interaction: discord.Interaction, usuario: discord.Member, cargo: Literal['RPG Player']): # Adicionar outros cargos aqui
        # 1. Verificar permissão do solicitante
        author_roles = {role.id for role in interaction.user.roles}
        if not author_roles.intersection(REQUESTER_ROLE_IDS):
            return await interaction.response.send_message("Você não tem permissão para usar este comando.", ephemeral=True)

        # 2. Obter o objeto do cargo solicitado
        role_id = REQUESTABLE_ROLES.get(cargo)
        if not role_id:
            return await interaction.response.send_message("Cargo inválido.", ephemeral=True)
        
        requested_role = interaction.guild.get_role(role_id)
        if not requested_role:
            return await interaction.response.send_message(f"O cargo '{cargo}' não foi encontrado no servidor.", ephemeral=True)

        # 3. Enviar pedido para moderadores
        mod_role = interaction.guild.get_role(MODERADOR_ROLE_ID)
        if not mod_role:
            return await interaction.response.send_message("Cargo de moderação não configurado. Contate um admin.", ephemeral=True)

        mods = [member for member in interaction.guild.members if mod_role in member.roles]
        if not mods:
            return await interaction.response.send_message("Nenhum moderador online para aprovar a solicitação.", ephemeral=True)

        view = ApprovalView(usuario, requested_role, interaction.user)
        embed = discord.Embed(
            title="📬 Solicitação de Cargo",
            description=f"**Solicitante:** {interaction.user.mention}\n**Usuário Alvo:** {usuario.mention}\n**Cargo Solicitado:** {requested_role.mention}",
            color=discord.Color.gold()
        )

        for mod in mods:
            try:
                await mod.send(embed=embed, view=view)
            except discord.Forbidden:
                pass  # Não foi possível enviar DM para o moderador

        await interaction.response.send_message("Sua solicitação foi enviada para a moderação.", ephemeral=True)

    @app_commands.command(name="criar-evento", description="Cria um novo evento no servidor.")
    @app_commands.describe(
        titulo="O título do evento.",
        descricao="A descrição detalhada do evento.",
        data_hora="Data e hora do evento (formato: DD/MM/AAAA HH:MM)",
        canal_anuncio="O canal onde o anúncio do evento será enviado."
    )
    @app_commands.checks.has_role(MODERADOR_ROLE_ID) # Apenas moderadores podem criar eventos
    async def criar_evento(self, interaction: discord.Interaction, titulo: str, descricao: str, data_hora: str, canal_anuncio: discord.TextChannel):
        try:
            # Converter a string de data/hora para um objeto datetime
            event_time = datetime.strptime(data_hora, '%d/%m/%Y %H:%M')
        except ValueError:
            return await interaction.response.send_message("Formato de data/hora inválido. Use `DD/MM/AAAA HH:MM`.", ephemeral=True)

        event_id = str(uuid.uuid4())
        events = load_events()

        events[event_id] = {
            'titulo': titulo,
            'descricao': descricao,
            'data_hora': event_time.isoformat(),
            'criador_id': interaction.user.id,
            'canal_id': canal_anuncio.id,
            'participantes': []
        }

        save_events(events)

        embed = discord.Embed(
            title=f"🎉 Novo Evento: {titulo}",
            description=descricao,
            color=discord.Color.purple(),
            timestamp=event_time
        )
        embed.set_author(name=f"Criado por {interaction.user.display_name}", icon_url=interaction.user.avatar.url)
        embed.add_field(name="🗓️ Data e Hora", value=f"<t:{int(event_time.timestamp())}:F>", inline=True)
        embed.add_field(name="📍 Local", value=f"Será anunciado", inline=True)
        embed.add_field(name="👥 Participantes", value="0 confirmados", inline=True)
        embed.set_footer(text=f"ID do Evento: {event_id}")

        view = EventView(event_id)

        try:
            await canal_anuncio.send(embed=embed, view=view)
            await interaction.response.send_message(f"✅ Evento '{titulo}' criado com sucesso e anunciado em {canal_anuncio.mention}!", ephemeral=True)
        except discord.Forbidden:
            await interaction.response.send_message("❌ Não tenho permissão para enviar mensagens nesse canal.", ephemeral=True)

    @criar_evento.error
    async def criar_evento_error(self, interaction: discord.Interaction, error: app_commands.AppCommandError):
        if isinstance(error, app_commands.MissingRole):
            await interaction.response.send_message("Você não tem permissão para criar eventos.", ephemeral=True)
        else:
            await interaction.response.send_message("Ocorreu um erro ao criar o evento.", ephemeral=True)

    @app_commands.command(name="votacao", description="Cria uma votação com até 5 opções.")
    @app_commands.describe(
        topico="O tópico da votação.",
        opcao1="Primeira opção de voto.",
        opcao2="Segunda opção de voto.",
        opcao3="Terceira opção de voto (opcional).",
        opcao4="Quarta opção de voto (opcional).",
        opcao5="Quinta opção de voto (opcional)."
    )
    async def votacao(self, interaction: discord.Interaction, topico: str, opcao1: str, opcao2: str, opcao3: str = None, opcao4: str = None, opcao5: str = None):
        opcoes = [opcao1, opcao2, opcao3, opcao4, opcao5]
        opcoes_validas = [op for op in opcoes if op is not None]

        if len(opcoes_validas) < 2:
            return await interaction.response.send_message("Você precisa fornecer pelo menos 2 opções para a votação.", ephemeral=True)

        embed = discord.Embed(
            title=f"📊 Votação: {topico}",
            description="Reaja com o número correspondente para votar!",
            color=discord.Color.blue()
        )
        embed.set_author(name=f"Votação criada por {interaction.user.display_name}", icon_url=interaction.user.avatar.url)

        emojis = ['1️⃣', '2️⃣', '3️⃣', '4️⃣', '5️⃣']

        for i, opcao in enumerate(opcoes_validas):
            embed.add_field(name=f"{emojis[i]} Opção {i+1}", value=opcao, inline=False)

        await interaction.response.send_message("Votação criada!", ephemeral=True)
        message = await interaction.channel.send(embed=embed)

        for i in range(len(opcoes_validas)):
            await message.add_reaction(emojis[i])

async def setup(bot: commands.Bot):
    await bot.add_cog(ComandosComplexos(bot))
