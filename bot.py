# bot.py
import os

import discord
import nacl
import random
import asyncio
from pprint import pprint
from dotenv import load_dotenv
from discord.ext import commands
from collections import deque

load_dotenv()
TOKEN = os.getenv('DISCORD_TOKEN')
GUILD = os.getenv('DISCORD_GUILD')

intents=discord.Intents.default()
# intents.members = True
intents.message_content = True

queue = deque([])

bot = commands.Bot(
    command_prefix=commands.when_mentioned_or('!'),
    intents = intents
    )

@bot.command(name='99')
async def nine_nine(ctx):
    brooklyn_99_quotes = [
        'I\'m the human form of the 💯 emoji.',
        'Bingpot!',
        (
            'Cool. Cool cool cool cool cool cool cool, '
            'no doubt no doubt no doubt no doubt.'
        ),
        "🦢",
        "🦆"
    ]

    response = random.choice(brooklyn_99_quotes)
    await ctx.send(response)

@bot.command(name="mp3")
async def enqueue(ctx, *filename):
    filename = ' '.join(filename)

    if (not valid_music_file_name(filename)):
        await ctx.send(f'Cannot play "{filename}"')
        return

    voice = ctx.message.author.voice
    if voice is None:
        await ctx.send("Please join a voice channel")
        return

    if ctx.voice_client is not None:
        await ctx.voice_client.move_to(voice.channel)
    else:
        await voice.channel.connect()

    queue.append(filename)
    await ctx.send(f'Enqueued "{filename}" at position {len(queue)}')
    if (not ctx.voice_client.is_playing()):
        await play_next(ctx.channel,ctx.voice_client)


@bot.command(name='stop')
async def stop(ctx):

    if (ctx.voice_client.is_playing()):
        ctx.voice_client.stop()
        await ctx.send(f"Ok, I'll be quiet")
        return

async def play_next(channel,voice_client):
    if (len(queue) == 0):
        await channel.send(f'The music has come to an end.')
        await voice_client.disconnect()
        return
    if (voice_client.is_playing()):
        return
    song = queue.popleft()
    await channel.send(f'Now playing: "{song}" ({len(queue)} left in queue)')
    source = discord.PCMVolumeTransformer(discord.FFmpegPCMAudio(full_music_name(song)))
    voice_client.play(
        source,
        after=lambda e: asyncio.run_coroutine_threadsafe( play_next(channel,voice_client), bot.loop )
    )

def full_music_name(filename):
    return "./music/"+filename
def valid_music_file_name(filename):
    pprint(filename)
    fn = full_music_name(filename)
    return (os.path.normpath(fn).startswith('music/') and os.path.isfile(fn))

# comandi da implementare
# lista file
# accoda file
# pulisci coda
# suona tutta cartella e sottocartelle
# scarica da YT
# scarica playlist da YT
bot.run(TOKEN)