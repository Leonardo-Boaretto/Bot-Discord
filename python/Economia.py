import os
import json
import discord
from discord.ext import commands
from discord import app_commands
from typing import Optional
import random
import asyncio
from datetime import datetime, timedelta

# Importando as funções de gerenciamento de dados do Perfil.py para evitar duplicação
from python.Perfil import load_user_data, save_user_data

# --- Configuração ---
MINING_COOLDOWN_HOURS = 1
BANCO_ROLE_ID = 1405718603315019846  # ID do cargo Banco

class Economia(commands.Cog):
    def __init__(self, bot: commands.Bot):
        self.bot = bot

    @app_commands.command(name="minerar", description="Minere para ganhar moedas.")
    async def minerar(self, interaction: discord.Interaction):
        user_id = str(interaction.user.id)
        user_data = load_user_data()

        if user_id not in user_data:
            await interaction.response.send_message("Você precisa criar um perfil primeiro com `/definir-descricao`.", ephemeral=True)
            return

        # --- Verificação do Cooldown ---
        now = datetime.now()
        last_mined_str = user_data[user_id].get("last_mined")
        if last_mined_str:
            last_mined = datetime.fromisoformat(last_mined_str)
            cooldown = timedelta(hours=MINING_COOLDOWN_HOURS)
            if now < last_mined + cooldown:
                tempo_restante = (last_mined + cooldown) - now
                await interaction.response.send_message(f"Você já minerou recentemente. Tente novamente em `{str(tempo_restante).split('.')[0]}`.", ephemeral=True)
                return

        # --- Lógica de Mineração ---
        ganhos = random.randint(1, 100) / 100.0  # Gera um valor entre 0.01 e 1.00
        user_data[user_id]['balance'] = user_data[user_id].get('balance', 0) + ganhos
        user_data[user_id]['last_mined'] = now.isoformat()
        save_user_data(user_data)

        await interaction.response.send_message(f"⛏️ Você minerou e ganhou `{ganhos:.2f}` moedas!", ephemeral=True)

    @app_commands.command(name="transferir", description="Transfere moedas para outro usuário.")
    @app_commands.describe(
        usuario="O usuário para quem você quer transferir moedas.",
        valor="A quantidade de moedas a ser transferida."
    )
    async def transferir(self, interaction: discord.Interaction, usuario: discord.Member, valor: float):
        author_id = str(interaction.user.id)
        target_id = str(usuario.id)
        user_data = load_user_data()

        if author_id == target_id:
            await interaction.response.send_message("Você não pode transferir moedas para si mesmo.", ephemeral=True)
            return

        if valor <= 0:
            await interaction.response.send_message("O valor da transferência deve ser positivo.", ephemeral=True)
            return

        # --- Verificação de Perfil e Saldo ---
        if author_id not in user_data or target_id not in user_data:
            await interaction.response.send_message("Ambos os usuários precisam ter um perfil criado.", ephemeral=True)
            return

        author_balance = user_data[author_id].get('balance', 0)
        if author_balance < valor:
            await interaction.response.send_message("Você não tem moedas suficientes para essa transferência.", ephemeral=True)
            return

        # --- Realizar a Transferência ---
        user_data[author_id]['balance'] -= valor
        user_data[target_id]['balance'] = user_data[target_id].get('balance', 0) + valor
        save_user_data(user_data)

        await interaction.response.send_message(f"✅ Você transferiu `{valor:.2f}` moedas para {usuario.mention} com sucesso!", ephemeral=True)

    @app_commands.command(name="tigrinho", description="Teste sua sorte no jogo do tigrinho!")
    @app_commands.describe(valor="O valor que você quer apostar.")
    async def tigrinho(self, interaction: discord.Interaction, valor: float):
        user_id = str(interaction.user.id)
        user_data = load_user_data()

        if user_id not in user_data:
            await interaction.response.send_message("Você precisa criar um perfil primeiro com `/definir-descricao`.", ephemeral=True)
            return

        if valor <= 0:
            await interaction.response.send_message("O valor da aposta deve ser positivo.", ephemeral=True)
            return

        author_balance = user_data[user_id].get('balance', 0)
        if author_balance < valor:
            await interaction.response.send_message("Você não tem moedas suficientes para essa aposta.", ephemeral=True)
            return

        # --- Lógica do Jogo --- 
        emojis = {
            '🍒': 2,  # Multiplicador 2x
            '🍊': 2,
            '🍋': 2,
            '🍇': 5,  # Multiplicador 5x
            '💎': 10, # Multiplicador 10x
            'BAR': 20 # Multiplicador 20x
        }
        
        # Pesa a roleta para ser mais difícil ganhar prêmios altos
        slot_options = ['🍒'] * 25 + ['🍊'] * 20 + ['🍋'] * 15 + ['🍇'] * 10 + ['💎'] * 5 + ['BAR'] * 2
        
        grid = [[random.choice(slot_options) for _ in range(3)] for _ in range(3)]

        # --- Verificação de Ganhos ---
        ganho_total = 0
        ganho_emoji = None

        # Checar linhas e colunas
        for i in range(3):
            if grid[i][0] == grid[i][1] == grid[i][2]: # Linha
                ganho_emoji = grid[i][0]
                ganho_total = valor * emojis[ganho_emoji]
                break
            if grid[0][i] == grid[1][i] == grid[2][i]: # Coluna
                ganho_emoji = grid[0][i]
                ganho_total = valor * emojis[ganho_emoji]
                break
        
        # Checar diagonais
        if not ganho_emoji:
            if grid[0][0] == grid[1][1] == grid[2][2]:
                ganho_emoji = grid[0][0]
                ganho_total = valor * emojis[ganho_emoji]
            elif grid[0][2] == grid[1][1] == grid[2][0]:
                ganho_emoji = grid[0][2]
                ganho_total = valor * emojis[ganho_emoji]

        # --- Atualizar Saldo e Enviar Resposta ---
        resultado_str = "\n".join([" ".join(row) for row in grid])
        embed = discord.Embed(title="🎰 Jogo do Tigrinho 🎰", color=discord.Color.gold())
        embed.add_field(name="Resultado", value=f"**{resultado_str}**", inline=False)

        if ganho_total > 0:
            user_data[user_id]['balance'] += ganho_total - valor # Adiciona o lucro
            embed.description = f"🎉 PARABÉNS! Você ganhou `{ganho_total:.2f}` moedas com uma linha de {ganho_emoji}!"
            embed.color = discord.Color.green()
        else:
            user_data[user_id]['balance'] -= valor
            embed.description = f"💔 Que pena! Você perdeu `{valor:.2f}` moedas. Tente novamente!"
            embed.color = discord.Color.red()
        
        save_user_data(user_data)
        embed.set_footer(text=f"Seu novo saldo: {user_data[user_id]['balance']:.2f} moedas")

        await interaction.response.send_message(embed=embed, ephemeral=True)


    @app_commands.command(name="apostar", description="Aposte seu dinheiro em um jogo de cartas simples.")
    @app_commands.describe(valor="A quantidade de moedas a apostar.")
    async def apostar(self, interaction: discord.Interaction, valor: float):
        user_id = str(interaction.user.id)
        user_data = load_user_data()

        if user_id not in user_data:
            await interaction.response.send_message("Você precisa criar um perfil primeiro com `/criar-perfil`.", ephemeral=True)
            return

        if valor <= 0:
            await interaction.response.send_message("O valor da aposta deve ser positivo.", ephemeral=True)
            return

        author_balance = user_data[user_id].get('balance', 0)
        if author_balance < valor:
            await interaction.response.send_message("Você não tem moedas suficientes para essa aposta.", ephemeral=True)
            return

        # --- Lógica do Jogo de Cartas ---
        await interaction.response.defer(ephemeral=True)

        cartas = {
            "A": 14, "2": 2, "3": 3, "4": 4, "5": 5, "6": 6, "7": 7, "8": 8, "9": 9, "10": 10, "J": 11, "Q": 12, "K": 13
        }
        naipes = ["♠️", "♥️", "♦️", "♣️"]

        carta_jogador_nome, carta_jogador_valor = random.choice(list(cartas.items()))
        naipe_jogador = random.choice(naipes)

        carta_casa_nome, carta_casa_valor = random.choice(list(cartas.items()))
        naipe_casa = random.choice(naipes)

        embed = discord.Embed(title="🃏 Jogo de Cartas", color=discord.Color.dark_orange())
        embed.add_field(name="Sua Carta", value=f"**{carta_jogador_nome}** {naipe_jogador}", inline=True)
        embed.add_field(name="Carta da Casa", value="**?**", inline=True)
        
        # Mensagem inicial com a carta do jogador
        await interaction.followup.send(embed=embed, ephemeral=True)
        
        # Pausa para suspense
        await asyncio.sleep(3)

        # Revela a carta da casa e o resultado
        embed.set_field_at(1, name="Carta da Casa", value=f"**{carta_casa_nome}** {naipe_casa}", inline=True)

        if carta_jogador_valor > carta_casa_valor:
            user_data[user_id]['balance'] += valor
            embed.description = f"🎉 **Você venceu!**\nSua carta (`{carta_jogador_nome}`) foi maior. Você ganhou `{valor:.2f}` moedas."
            embed.color = discord.Color.green()
        elif carta_jogador_valor < carta_casa_valor:
            user_data[user_id]['balance'] -= valor
            embed.description = f"💔 **Você perdeu!**\nSua carta (`{carta_jogador_nome}`) foi menor. Você perdeu `{valor:.2f}` moedas."
            embed.color = discord.Color.red()
        else:
            embed.description = f"⚖️ **Empate!**\nAs duas cartas (`{carta_jogador_nome}`) são iguais. Ninguém ganhou ou perdeu."
            embed.color = discord.Color.light_grey()

        save_user_data(user_data)
        embed.set_footer(text=f"Seu novo saldo: {user_data[user_id]['balance']:.2f} moedas")

        # Edita a mensagem original com o resultado final
        await interaction.edit_original_response(embed=embed)


    @app_commands.command(name="criar-bet", description="[Banco] Cria uma 'aposta' para a casa sempre ganhar.")
    @app_commands.describe(nome_da_aposta="O nome da 'aposta' para registrar nos livros.")
    async def criar_bet(self, interaction: discord.Interaction, nome_da_aposta: str):
        # Verifica se o usuário tem o cargo "Banco"
        banco_role = interaction.guild.get_role(BANCO_ROLE_ID)
        if banco_role not in interaction.user.roles:
            await interaction.response.send_message("Apenas membros com o cargo 'Banco' podem usar este comando.", ephemeral=True)
            return

        user_id = str(interaction.user.id)
        user_data = load_user_data()

        if user_id not in user_data:
            await interaction.response.send_message("Você precisa ter um perfil para usar este comando.", ephemeral=True)
            return

        # Lógica da "aposta" da casa
        ganho = random.randint(100, 100000)
        user_data[user_id]['balance'] = user_data[user_id].get('balance', 0) + ganho

        save_user_data(user_data)

        # Mensagens narrativas humorísticas
        mensagens = [
            f"A aposta '{nome_da_aposta}' foi um sucesso estrondoso! A casa lucrou `{ganho:,.2f}` moedas e os donos foram vistos comprando um iate novo.",
            f"Com a aposta '{nome_da_aposta}', a casa de apostas lavou tanto dinheiro que o rio mais próximo ficou mais limpo. Lucro de `{ganho:,.2f}` moedas.",
            f"A 'manipulação de resultados' na aposta '{nome_da_aposta}' funcionou perfeitamente. A casa embolsa `{ganho:,.2f}` moedas e ninguém desconfia de nada... ainda.",
            f"Os resultados da aposta '{nome_da_aposta}' foram... surpreendentes. Surpreendentemente lucrativos para a casa, que faturou `{ganho:,.2f}` moedas.",
            f"Graças à aposta '{nome_da_aposta}', a casa conseguiu pagar suas dívidas com a máfia e ainda sobrou `{ganho:,.2f}` moedas para um cafezinho."
        ]

        embed = discord.Embed(
            title="💰 Balanço da Casa de Apostas 💰",
            description=random.choice(mensagens),
            color=discord.Color.gold()
        )
        embed.set_footer(text=f"Novo saldo do Banco: {user_data[user_id]['balance']:,.2f} moedas")

        await interaction.response.send_message(embed=embed)


async def setup(bot: commands.Bot):
    await bot.add_cog(Economia(bot))
