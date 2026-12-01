import discord
from discord.ext import commands
import asyncio
import os

intents = discord.Intents.default()
intents.message_content = True

bot = commands.Bot(command_prefix='!', intents=intents)

@bot.event
async def on_ready():
    print(f'Zalogowano pomyślnie jako {bot.user}, Mości Panie!')

@bot.command()
async def graj(ctx):
    if not ctx.author.voice:
        await ctx.send("Musisz być na kanale głosowym, abym mógł dołączyć!")
        return
        
    channel = ctx.author.voice.channel
    
    # Jeśli bot już siedzi na kanale, użyj tego połączenia zamiast łączyć od nowa!
    voice_client = ctx.voice_client
    if not voice_client:
        try:
            voice_client = await channel.connect(timeout=60.0, reconnect=True)
        except asyncio.TimeoutError:
            # Jeśli po 60s połączenie nadal wisi w tle, poczekaj 12s aż Discord je dokończy
            await asyncio.sleep(12)
            voice_client = ctx.voice_client
            if not voice_client:
                await ctx.send("❌ Discord zbyt długo łączy z kanałem głosowym. Spróbuj wpisać `!graj` jeszcze raz za chwilę.")
                return

    FFMPEG_OPTIONS = {
        'before_options': '-reconnect 1 -reconnect_streamed 1 -reconnect_delay_max 5 -headers "User-Agent: Mozilla/5.0\r\n"',
        'options': '-vn'
    }
    
    url_radia = "http://s2.radioparty.pl:7000/stream"
    
    if not voice_client.is_playing():
        source = discord.FFmpegPCMAudio(url_radia, **FFMPEG_OPTIONS)
        voice_client.play(source)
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
