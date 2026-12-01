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
    ffmpeg_path = shutil.which("ffmpeg") or "BRAK!"
    try:
        import davey
        dave_status = f"ZAINSTALOWANY ({getattr(davey, '__version__', 'OK')})"
    except ImportError:
        dave_status = "BRAK BIBLIOTEKI DAVEY!"
    print(f'Zalogowano jako {bot.user} | discord.py: {discord.__version__} | DAVE: {dave_status} | FFmpeg: {ffmpeg_path}')

@bot.command()
async def test(ctx):
    if not ctx.author.voice:
        await ctx.send("Wejdź najpierw na kanał głosowy!")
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
                await ctx.send("⏳ Discord chwilowo blokuje połączenie głosowe. Spróbuj ponownie za chwilę.")
                return

    if not voice_client.is_playing():
        source = discord.FFmpegPCMAudio(
            "sine=frequency=440:duration=5",
            before_options="-f lavfi",
            options="-vn"
        )
        voice_client.play(source)
        await ctx.send("🔊 Puszczam 5-sekundowy sygnał testowy (440 Hz)!")
    else:
        await ctx.send("Już coś gram! Wpisz najpierw `!stop`.")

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
                await ctx.send("⏳ Discord chwilowo blokuje połączenie głosowe. Spróbuj ponownie za chwilę.")
                return

    FFMPEG_OPTIONS = {
        'before_options': '-reconnect 1 -reconnect_streamed 1 -reconnect_delay_max 5 -headers "User-Agent: Mozilla/5.0\r\n"',
        'options': '-vn'
    }
    
    url_radia = "http://s2.radioparty.pl:7000/stream"
    
    def po_zakonczeniu(blad):
        if blad:
            bot.loop.create_task(ctx.send(f"⚠️ Błąd FFmpeg: `{blad}`"))

    if not voice_client.is_playing():
        source = discord.FFmpegPCMAudio(url_radia, **FFMPEG_OPTIONS)
        voice_client.play(source, after=po_zakonczeniu)
        await ctx.send("📻 Odtwarzam Radio Party GEJUCHYY!")
    else:
        await ctx.send("Już coś gram! Wpisz najpierw `!stop`.")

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
