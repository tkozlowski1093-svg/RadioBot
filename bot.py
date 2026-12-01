import discord
from discord.ext import commands
import asyncio
import os
import shutil

intents = discord.Intents.default()
intents.message_content = True

bot = commands.Bot(command_prefix='!', intents=intents)

@bot.event
async def on_ready():
    print(f'Zalogowano jako {bot.user} | FFmpeg: {shutil.which("ffmpeg")}')

@bot.command()
async def graj(ctx):
    if not ctx.author.voice:
        await ctx.send("Musisz być na kanale głosowym, abym mógł dołączyć!")
        return

    if not shutil.which("ffmpeg"):
        await ctx.send("❌ BŁĄD: Na serwerze Railway nie ma zainstalowanego `ffmpeg`!")
        return
        
    channel = ctx.author.voice.channel
    voice_client = ctx.voice_client

    if not voice_client:
        try:
            voice_client = await channel.connect(timeout=60.0, reconnect=True)
        except asyncio.TimeoutError:
            await asyncio.sleep(10)
            voice_client = ctx.voice_client
            if not voice_client:
                await ctx.send("⏳ Discord chwilowo blokuje połączenie głosowe (rate-limit). Odczekaj 2 minuty lub zmień region kanału głosowego.")
                return

    FFMPEG_OPTIONS = {
        'before_options': '-reconnect 1 -reconnect_streamed 1 -reconnect_delay_max 5 -headers "User-Agent: Mozilla/5.0\r\n"',
        'options': '-vn'
    }
    
    url_radia = "https://stream.rcs.revma.com/ypqt40u0x1zuv"
    
    def po_zakonczeniu(blad):
        if blad:
            bot.loop.create_task(ctx.send(f"⚠️ Błąd FFmpeg: `{blad}`"))

    if not voice_client.is_playing():
        source = discord.FFmpegPCMAudio(url_radia, **FFMPEG_OPTIONS)
        voice_client.play(source, after=po_zakonczeniu)
        await ctx.send("📻 Odtwarzam Radio Party GEJUCHYY!")
    else:
        await ctx.send("Już coś gram!")

@bot.command()
async def stop(ctx):
    if ctx.voice_client:
        await ctx.voice_client.disconnect(force=True)
        await ctx.send("Wyszedłem z kanału. Cisza w eterze!")
    else:
        await ctx.send("Nie ma mnie na żadnym kanale!")

TOKEN = os.environ.get("DISCORD_TOKEN") 

if TOKEN:
    bot.run(TOKEN)
else:
    print("BŁĄD: Nie znaleziono zmiennej DISCORD_TOKEN!")
