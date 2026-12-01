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
    print(f'Zalogowano jako {bot.user}', flush=True)

@bot.command()
async def diag(ctx):
    ffmpeg_ok = bool(shutil.which("ffmpeg"))
    opus_ok = discord.opus.is_loaded()
    try:
        import davey
        dave_info = f"TAK ({getattr(davey, '__version__', 'OK')})"
    except ImportError:
        dave_info = "NIE (BRAK PACZKI DAVEY!)"

    vc_dave = "Brak połączenia głosowego"
    if ctx.voice_client:
        vc_dave = f"Połączony | Protocol/Mode: {getattr(ctx.voice_client, 'mode', 'nieznany')}"

    await ctx.send(
        f"**Diagnostyka bota:**\n"
        f"• `discord.py`: `{discord.__version__}`\n"
        f"• `davey` (E2EE DAVE): `{dave_info}`\n"
        f"• `FFmpeg`: `{ffmpeg_ok}`\n"
        f"• `libopus`: `{opus_ok}`\n"
        f"• Status voice: `{vc_dave}`"
    )

@bot.command()
async def test(ctx):
    if not ctx.author.voice:
        await ctx.send("Wejdź najpierw na kanał głosowy!")
        return

    channel = ctx.author.voice.channel
    voice_client = ctx.voice_client or await channel.connect(timeout=60.0, reconnect=True)

    if not voice_client.is_playing():
        source = discord.FFmpegPCMAudio(
            "sine=frequency=440:duration=5",
            before_options="-f lavfi",
            options="-vn"
        )
        voice_client.play(source)
        await ctx.send("🔊 Test 440 Hz uruchomiony!")
    else:
        await ctx.send("Już coś gram! Wpisz `!stop`.")

@bot.command()
async def graj(ctx):
    if not ctx.author.voice:
        await ctx.send("Musisz być na kanale głosowym, abym mógł dołączyć!")
        return

    channel = ctx.author.voice.channel
    voice_client = ctx.voice_client or await channel.connect(timeout=60.0, reconnect=True)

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
        await ctx.send("📻 Odtwarzam strumień testowy radia!")
    else:
        await ctx.send("Już coś gram! Wpisz `!stop`.")

@bot.command()
async def stop(ctx):
    if ctx.voice_client:
        await ctx.voice_client.disconnect(force=True)
        await ctx.send("Wyszedłem z kanału.")
    else:
        await ctx.send("Nie ma mnie na kanale!")

TOKEN = os.environ.get("DISCORD_TOKEN")
if TOKEN:
    bot.run(TOKEN)
