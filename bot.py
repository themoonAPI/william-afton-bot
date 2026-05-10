import discord
from discord import app_commands
import random
import os
import json
import asyncio

# === YOUR TOKEN HERE ===
TOKEN = "MTUwMzA5NjY5NDY5MzMwMjQ1Mw.GaaRfy.ln_wT9hu10pyTGzHCSwxCLAt0jvtYbnBU7JFqY"

intents = discord.Intents.default()

class WilliamBot(discord.Client):
    def __init__(self):
        super().__init__(intents=intents)
        self.tree = app_commands.CommandTree(self)
        self.channel_id = None
        self.load_channel()

    def load_channel(self):
        if os.path.exists('config.json'):
            with open('config.json', 'r') as f:
                data = json.load(f)
                self.channel_id = data.get('channel_id')

    def save_channel(self, channel_id):
        self.channel_id = channel_id
        with open('config.json', 'w') as f:
            json.dump({'channel_id': channel_id}, f)

    async def setup_hook(self):
        await self.tree.sync()
        print(f"✅ {self.user} is ready!")
        self.bg_task = self.loop.create_task(self.post_every_25min())

    async def post_every_25min(self):
        await self.wait_until_ready()
        while not self.is_closed():
            if self.channel_id:
                try:
                    channel = self.get_channel(self.channel_id)
                    if channel:
                        num = random.randint(1, 10)
                        file = discord.File(f'images/wa{num}.png')
                        await channel.send(file=file)
                except Exception as e:
                    print(f"Error: {e}")
            await asyncio.sleep(25 * 60)  # 25 minutes

bot = WilliamBot()

@bot.tree.command(name="william", description="Sends 2 random William Afton pictures")
async def william(interaction: discord.Interaction):
    chosen = random.sample(range(1, 11), 2)
    files = [discord.File(f'images/wa{num}.png') for num in chosen]
    await interaction.response.send_message(files=files)

@bot.tree.command(name="minutely", description="Set the channel for every 25 min posts")
@app_commands.describe(channel="Channel to post in")
async def set_channel(interaction: discord.Interaction, channel: discord.TextChannel):
    bot.save_channel(channel.id)
    await interaction.response.send_message(f"✅ Auto posts enabled in {channel.mention} every 25 minutes!")

@bot.tree.command(name="remove", description="Disable the every 25 min auto posts")
async def remove_channel(interaction: discord.Interaction):
    if bot.channel_id:
        bot.channel_id = None
        if os.path.exists('config.json'):
            os.remove('config.json')
        await interaction.response.send_message("🛑 Auto posts disabled.")
    else:
        await interaction.response.send_message("No auto-post channel set.")

@bot.event
async def on_ready():
    print(f'🤖 Bot logged in as {bot.user}')

bot.run(TOKEN)