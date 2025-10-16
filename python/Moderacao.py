import discord
from discord.ext import commands
from discord import app_commands

# --- IDs ---
RULES_CHANNEL_ID = 1403370247964069908
REACTION_ROLE_ID = 1403411176305463326

class Moderacao(commands.Cog):
    def __init__(self, bot: commands.Bot):
        self.bot = bot

    @app_commands.command(name="limpar", description="Limpa uma quantidade de mensagens do canal atual.")
    @app_commands.describe(quantidade="O número de mensagens para apagar (entre 1 e 100).")
    @app_commands.checks.has_permissions(manage_messages=True)
    async def limpar(self, interaction: discord.Interaction, quantidade: app_commands.Range[int, 1, 100]):
        await interaction.response.defer(ephemeral=True)
        deleted = await interaction.channel.purge(limit=quantidade)
        await interaction.followup.send(f"{len(deleted)} mensagens foram apagadas.", ephemeral=True)

    @app_commands.command(name="enviar-regras", description="Envia a mensagem de regras para o canal de regras.")
    @app_commands.checks.has_permissions(administrator=True)
    async def enviar_regras(self, interaction: discord.Interaction):
        rules_channel = self.bot.get_channel(RULES_CHANNEL_ID)
        if not rules_channel:
            return await interaction.response.send_message("Canal de regras não encontrado.", ephemeral=True)

        embed = discord.Embed(
            title="📜 REGRAS DO SERVIDOR",
            description=(
                "**1.** Respeite todos os membros do servidor.\n"
                "**2.** Sem conteúdo ofensivo ou discriminatório.\n"
                "**3.** Mantenha o chat limpo e organizado.\n"
                f"**4.** Links apenas em <#1403374978497515663>.\n\n"
                "*Divirta-se!*"
            ),
            color=discord.Color.blue()
        )
        embed.set_footer(text="Reaja com ✅ para aceitar as regras e ter acesso ao servidor!")

        message = await rules_channel.send(embed=embed)
        await message.add_reaction("✅")
        await interaction.response.send_message("Mensagem de regras enviada!", ephemeral=True)

async def setup(bot: commands.Bot):
    await bot.add_cog(Moderacao(bot))
