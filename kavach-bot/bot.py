import discord
from discord.ext import commands
import config
import os

# Define intents
intents = discord.Intents.default()
intents.guilds = True
intents.message_content = True # If you need to read messages

bot = commands.Bot(command_prefix="!", intents=intents)

@bot.event
async def on_ready():
    print(f"Logged in as {bot.user}")

@bot.event
async def on_guild_join(guild):
    print(f"Joined {guild.name}")
    # Auto setup logic would go here

if __name__ == "__main__":
    if not config.TOKEN:
        print("Error: DISCORD_TOKEN not found in environment variables.")
    else:
        bot.run(config.TOKEN)