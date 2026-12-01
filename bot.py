import discord
from discord.ext import commands
import os

intents = discord.Intents.default()
intents.message_content = True

bot = commands.Bot(command_prefix='!', intents=intents)

@bot.event
async def on_ready():
    print(f'Zalogowano jako {bot.user}', flush=True)

@bot.command()
async def graj(ctx):
    if not ctx.author.voice:
        await ctx.send("Musisz być na kanale głosowym!")
        return

    channel = ctx.author.voice.channel
    voice_client = ctx.voice_client or await channel.connect(timeout=60.0, reconnect=True)

    FFMPEG_OPTIONS = {
        'before_options': '-reconnect 1 -reconnect_streamed 1 -reconnect_delay_max 5 -headers "User-Agent: Mozilla/5.0\r\n"',
        'options': '-vn'
    }

    url_radia = "http://s4.radioparty.pl:8000/"

    def po_zakonczeniu(blad):
        if blad:
            print(f'BLAD FFMPEG: {blad}', flush=True)

    if not voice_client.is_playing():
        source = discord.FFmpegPCMAudio(url_radia, **FFMPEG_OPTIONS)
        voice_client.play(source, after=po_zakonczeniu)
        await ctx.send("📻 Odtwarzam Radio Party!")
    else:
        await ctx.send("Już gram! Wpisz najpierw `!stop`.")

@bot.command()
async def stop(ctx):
    if ctx.voice_client:
        await ctx.voice_client.disconnect(force=True)
        await ctx.send("Wyszedłem z kanału.")

TOKEN = os.environ.get("DISCORD_TOKEN")
if TOKEN:
    bot.run(TOKEN)
