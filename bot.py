import discord
from discord.ext import commands
import os

intents = discord.Intents.default()
intents.message_content = True

bot = commands.Bot(command_prefix='!', intents=intents)

@bot.event
async def on_ready():
    print(f'Zalogowano pomyślnie jako {bot.user}, Mości Panie!')

@bot.command()
async def test(ctx):
    if not ctx.author.voice:
        await ctx.send("Wejdź najpierw na kanał głosowy!")
        return

    channel = ctx.author.voice.channel
    voice_client = ctx.voice_client or await channel.connect()

    if not voice_client.is_playing():
        source = discord.FFmpegPCMAudio(
            "sine=frequency=440:duration=5",
            before_options="-f lavfi",
            options="-vn"
        )
        voice_client.play(source)
        await ctx.send("🔊 Puszczam 5-sekundowy sygnał testowy (440 Hz)!")

@bot.command()
async def graj(ctx):
    if not ctx.author.voice:
        await ctx.send("Musisz być na kanale głosowym, abym mógł dołączyć!")
        return
        
    channel = ctx.author.voice.channel
    voice_client = ctx.voice_client or await channel.connect()

    FFMPEG_OPTIONS = {
        'before_options': '-reconnect 1 -reconnect_streamed 1 -reconnect_delay_max 5 -headers "User-Agent: Mozilla/5.0\r\n"',
        'options': '-vn'
    }
    
    url_radia = "http://s2.radioparty.pl:7000/stream"
    
    def po_zakonczeniu(blad):
        if blad:
            print(f"Błąd FFmpeg: {blad}")
            bot.loop.create_task(ctx.send(f"⚠️ Strumień przerwał z błędem: `{blad}`"))

    if not voice_client.is_playing():
        source = discord.FFmpegPCMAudio(url_radia, **FFMPEG_OPTIONS)
        voice_client.play(source, after=po_zakonczeniu)
        await ctx.send("📻 Odtwarzam Radio Party GEJUCHYY!")
    else:
        await ctx.send("Już coś gram!")

@bot.command()
async def stop(ctx):
    if ctx.voice_client:
        await ctx.voice_client.disconnect()
        await ctx.send("Wyszedłem z kanału. Cisza w eterze!")
    else:
        await ctx.send("Nie ma mnie na żadnym kanale!")

TOKEN = os.environ.get("DISCORD_TOKEN") 

if TOKEN:
    bot.run(TOKEN)
else:
    print("BŁĄD: Nie znaleziono zmiennej DISCORD_TOKEN!")
