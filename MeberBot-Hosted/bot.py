import json
import os
from pathlib import Path

import discord
from discord import app_commands
from discord.ext import commands
from dotenv import load_dotenv

load_dotenv()

TOKEN = os.getenv("DISCORD_BOT_TOKEN", "").strip()
CONFIG_PATH = Path(os.getenv("CONFIG_PATH", "/data/config.json"))


def load_config():
    try:
        CONFIG_PATH.parent.mkdir(parents=True, exist_ok=True)
        if CONFIG_PATH.exists():
            return json.loads(CONFIG_PATH.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError) as exc:
        print(f"Could not load config: {exc}")
    return {}


def save_config(data):
    CONFIG_PATH.parent.mkdir(parents=True, exist_ok=True)
    CONFIG_PATH.write_text(json.dumps(data, indent=2), encoding="utf-8")


intents = discord.Intents.default()
intents.members = True
bot = commands.Bot(command_prefix="!", intents=intents)
config = load_config()


async def apply_role(member: discord.Member, role: discord.Role):
    if member.bot or role in member.roles:
        return False
    await member.add_roles(role, reason="Meber Bot: configured member role")
    return True


@bot.event
async def on_ready():
    try:
        synced = await bot.tree.sync()
        print(f"Logged in as {bot.user}; synced {len(synced)} slash command(s).")
    except Exception as exc:
        print(f"Slash command sync failed: {exc}")
    print("Meber Bot is online.")


@bot.event
async def on_member_join(member: discord.Member):
    role_id = config.get(str(member.guild.id))
    if not role_id:
        return
    role = member.guild.get_role(int(role_id))
    if role is None:
        print(f"Configured role {role_id} was not found in {member.guild.name}.")
        return
    try:
        await apply_role(member, role)
    except discord.Forbidden:
        print("Cannot assign role: check Manage Roles and the bot's role position.")
    except discord.HTTPException as exc:
        print(f"Discord API error while assigning role: {exc}")


meberbot = app_commands.Group(name="meberbot", description="Configure Meber Bot")
role_group = app_commands.Group(
    name="role", description="Configure the Meber member role"
)


@role_group.command(name="set", description="Set the Meber role and assign it to current members")
@app_commands.describe(role="The server role to use as the Meber role")
@app_commands.checks.has_permissions(administrator=True)
async def set_role(interaction: discord.Interaction, role: discord.Role):
    guild = interaction.guild
    if guild is None:
        await interaction.response.send_message("Use this command in a server.", ephemeral=True)
        return

    bot_member = guild.me
    if bot_member is None or not bot_member.guild_permissions.manage_roles:
        await interaction.response.send_message(
            "I need the Manage Roles permission.", ephemeral=True
        )
        return
    if role.is_default():
        await interaction.response.send_message(
            "Choose a normal server role, not @everyone.", ephemeral=True
        )
        return
    if role >= bot_member.top_role:
        await interaction.response.send_message(
            "Move Meber Bot's role above the role it needs to assign, then try again.",
            ephemeral=True,
        )
        return

    config[str(guild.id)] = role.id
    try:
        save_config(config)
    except OSError as exc:
        await interaction.response.send_message(
            f"Could not save the role setting: {exc}", ephemeral=True
        )
        return

    await interaction.response.send_message(
        f"Meber role set to {role.mention}. I'm now assigning it to current members; "
        "new members will receive it automatically."
    )

    assigned = already_had = failed = 0
    try:
        async for member in guild.fetch_members(limit=None):
            try:
                if await apply_role(member, role):
                    assigned += 1
                else:
                    already_had += 1
            except (discord.Forbidden, discord.HTTPException):
                failed += 1
    except discord.HTTPException:
        failed += 1

    await interaction.followup.send(
        f"Finished: added the role to **{assigned}** member(s); "
        f"already had it: **{already_had}**; failed: **{failed}**."
    )


@meberbot.command(name="status", description="Show the configured Meber role")
async def status(interaction: discord.Interaction):
    if interaction.guild is None:
        await interaction.response.send_message("Use this in your server.", ephemeral=True)
        return
    role_id = config.get(str(interaction.guild.id))
    role = interaction.guild.get_role(int(role_id)) if role_id else None
    if role is None:
        await interaction.response.send_message(
            "No Meber role is configured. An administrator can use "
            "`/meberbot role set`.", ephemeral=True
        )
    else:
        await interaction.response.send_message(f"Current Meber role: {role.mention}")


meberbot.add_command(role_group)
bot.tree.add_command(meberbot)


@set_role.error
async def set_role_error(interaction: discord.Interaction, error: app_commands.AppCommandError):
    if isinstance(error, app_commands.MissingPermissions):
        message = "Only server administrators can set the Meber role."
    else:
        message = "Could not set the role. Check the bot permissions and role hierarchy."
        print(f"Command error: {error}")
    if interaction.response.is_done():
        await interaction.followup.send(message, ephemeral=True)
    else:
        await interaction.response.send_message(message, ephemeral=True)


if not TOKEN:
    raise SystemExit("DISCORD_BOT_TOKEN is missing. Set it in your hosting service's Variables.")

bot.run(TOKEN)
