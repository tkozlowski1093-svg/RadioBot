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
async def test(ctx):
    if not ctx.author.voice:
        await ctx.send("Wejdź najpierw na kanał głosowy!")
        return

    channel = ctx.author.voice.channel
    voice_client = ctx.voice_client or await channel.connect(timeout=60.0, reconnect=True)

    if not voice_client.is_playing():
        source = discord.FFmpegOpusAudio(
            "sine=frequency=440:duration=5",
            before_options="-f lavfi",
            options="-vn",
            bitrate=128
        )
        voice_client.play(source)
        await ctx.send("🔊 Test 440 Hz (FFmpegOpusAudio)!")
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
        'options': '-vn',
        'bitrate': 128
    }

    url_radia = "http://s2.radioparty.pl:7000/stream"

    def po_zakonczeniu(blad):
        if blad:
            bot.loop.create_task(ctx.send(f"⚠️ Błąd FFmpeg: `{blad}`"))

    if not voice_client.is_playing():
        source = discord.FFmpegOpusAudio(url_radia, **FFMPEG_OPTIONS)
        voice_client.play(source, after=po_zakonczeniu)
        await ctx.send("📻 Odtwarzam Radio Party GEJUCHYY!")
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
