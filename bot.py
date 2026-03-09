import os
from typing import Dict

import discord
from discord.ext import commands

from checkers import CheckersGame


TOKEN = os.getenv("DISCORD_TOKEN")
PREFIX = "!"


intents = discord.Intents.default()
intents.message_content = True
bot = commands.Bot(command_prefix=PREFIX, intents=intents)

# Una partida por canal
active_games: Dict[int, CheckersGame] = {}


@bot.event
async def on_ready() -> None:
    print(f"Conectado como {bot.user}")


@bot.command(name="damas_nueva")
async def damas_nueva(ctx: commands.Context, opponent: discord.Member) -> None:
    if opponent.bot:
        await ctx.send("No puedes iniciar una partida contra otro bot.")
        return

    if opponent.id == ctx.author.id:
        await ctx.send("No puedes jugar contra ti mismo.")
        return

    channel_id = ctx.channel.id
    if channel_id in active_games:
        await ctx.send("Ya existe una partida activa en este canal.")
        return

    game = CheckersGame(player1_id=ctx.author.id, player2_id=opponent.id)
    active_games[channel_id] = game

    await ctx.send(
        f"Partida creada: {ctx.author.mention} (Negras ⚫) vs {opponent.mention} (Rojas 🔴)\n"
        f"Comienza {ctx.author.mention}.\n\n{game.render()}"
    )


@bot.command(name="damas_tablero")
async def damas_tablero(ctx: commands.Context) -> None:
    game = active_games.get(ctx.channel.id)
    if not game:
        await ctx.send("No hay partida activa en este canal. Usa `!damas_nueva @jugador`.")
        return

    await ctx.send(game.render())


@bot.command(name="damas_mover")
async def damas_mover(ctx: commands.Context, from_square: str, to_square: str) -> None:
    game = active_games.get(ctx.channel.id)
    if not game:
        await ctx.send("No hay partida activa en este canal.")
        return

    from_pos = game.parse_square(from_square)
    to_pos = game.parse_square(to_square)
    if from_pos is None or to_pos is None:
        await ctx.send("Formato inválido. Ejemplo: `!damas_mover A3 B4`.")
        return

    result = game.move(from_pos, to_pos, ctx.author.id)
    if not result.ok:
        await ctx.send(result.message)
        return

    msg = result.message + "\n\n" + game.render()

    if result.winner is not None:
        winner_id = game.player1_id if result.winner == 1 else game.player2_id
        msg += f"\n\n🎉 ¡Partida terminada! Ganador: <@{winner_id}>"
        del active_games[ctx.channel.id]

    await ctx.send(msg)


@bot.command(name="damas_rendirse")
async def damas_rendirse(ctx: commands.Context) -> None:
    game = active_games.get(ctx.channel.id)
    if not game:
        await ctx.send("No hay partida activa en este canal.")
        return

    is_p1 = ctx.author.id == game.player1_id
    is_p2 = ctx.author.id == game.player2_id
    if not (is_p1 or is_p2):
        await ctx.send("No participas en esta partida.")
        return

    winner_id = game.player2_id if is_p1 else game.player1_id
    del active_games[ctx.channel.id]
    await ctx.send(f"🏳️ {ctx.author.mention} se ha rendido. Ganador: <@{winner_id}>")


def main() -> None:
    if not TOKEN:
        raise RuntimeError("Falta DISCORD_TOKEN en variables de entorno.")
    bot.run(TOKEN)


if __name__ == "__main__":
    main()
