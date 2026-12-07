import os
import discord
from discord.ext import commands
from discord import app_commands

TOKEN = os.getenv("DISCORD_TOKEN")
if not TOKEN:
    raise RuntimeError("Set DISCORD_TOKEN in Railway Variables.")

intents = discord.Intents.default()
bot = commands.Bot(command_prefix="!", intents=intents)

ROLE_SPECS = [
    ("👑・Founder", 0xB00020),
    ("⚜️・Owner", 0x8B0018),
    ("🛡️・Administrator", 0xA00020),
    ("🔨・Moderator", 0x650010),
    ("💎・VIP", 0xD6B6C5),
    ("✅・Verified", 0xE6E6E6),
    ("👤・Member", 0xB8B8B8),
]

CATEGORY_SPECS = [
    ("━━ INFORMATION ━━", [
        ("📜・rules", "text"),
        ("📢・announcements", "text"),
        ("📌・information", "text"),
        ("🎭・roles", "text"),
    ]),
    ("━━ COMMUNITY ━━", [
        ("💬・chat", "text"),
        ("📸・media", "text"),
        ("🤖・commands", "text"),
        ("🔊・General", "voice"),
        ("🎮・Gaming", "voice"),
    ]),
    ("━━ SUPPORT ━━", [
        ("🎫・support", "text"),
        ("❓・questions", "text"),
    ]),
    ("━━ STAFF ━━", [
        ("🔒・staff-chat", "text"),
        ("🔒・staff-logs", "text"),
        ("🔒・staff-voice", "voice"),
    ]),
]

STAFF_ROLE_NAMES = {
    "👑・Founder",
    "⚜️・Owner",
    "🛡️・Administrator",
    "🔨・Moderator",
}

@bot.event
async def on_ready():
    try:
        synced = await bot.tree.sync()
        print(f"Logged in as {bot.user}; synced {len(synced)} slash commands.")
    except Exception as exc:
        print(f"Command sync failed: {exc}")

@bot.tree.command(name="setup", description="Create the Crimson DM server layout")
@app_commands.checks.has_permissions(manage_guild=True)
@app_commands.guild_only()
async def setup(interaction: discord.Interaction):
    guild = interaction.guild
    await interaction.response.defer(ephemeral=True, thinking=True)

    created_roles = 0
    created_categories = 0
    created_channels = 0

    # Create roles first so staff permissions can be applied to the staff category.
    roles_by_name = {role.name: role for role in guild.roles}
    for name, color in ROLE_SPECS:
        if name not in roles_by_name:
            role = await guild.create_role(
                name=name,
                colour=discord.Colour(color),
                reason="Crimson DM server setup"
            )
            roles_by_name[name] = role
            created_roles += 1

    staff_overwrites = {
        guild.default_role: discord.PermissionOverwrite(view_channel=False)
    }
    for role_name in STAFF_ROLE_NAMES:
        role = roles_by_name.get(role_name)
        if role:
            staff_overwrites[role] = discord.PermissionOverwrite(
                view_channel=True,
                send_messages=True,
                read_message_history=True,
                connect=True,
                speak=True
            )

    categories_by_name = {category.name: category for category in guild.categories}

    for category_name, channel_specs in CATEGORY_SPECS:
        category = categories_by_name.get(category_name)

        if category is None:
            if category_name == "━━ STAFF ━━":
                category = await guild.create_category(
                    category_name,
                    overwrites=staff_overwrites,
                    reason="Crimson DM server setup"
                )
            else:
                category = await guild.create_category(
                    category_name,
                    reason="Crimson DM server setup"
                )
            categories_by_name[category_name] = category
            created_categories += 1
        elif category_name == "━━ STAFF ━━":
            # Apply staff privacy to the matching category and its synced channels.
            await category.edit(
                overwrites=staff_overwrites,
                reason="Crimson DM staff permissions"
            )

        existing_names = {channel.name for channel in category.channels}
        for channel_name, channel_type in channel_specs:
            if channel_name in existing_names:
                continue

            if channel_type == "text":
                await guild.create_text_channel(
                    channel_name,
                    category=category,
                    reason="Crimson DM server setup"
                )
            else:
                await guild.create_voice_channel(
                    channel_name,
                    category=category,
                    reason="Crimson DM server setup"
                )
            created_channels += 1

    await interaction.followup.send(
        "🔴 **Crimson DM setup finished.**\n"
        f"New roles: **{created_roles}**\n"
        f"New categories: **{created_categories}**\n"
        f"New channels: **{created_channels}**\n\n"
        "Existing channels and roles were not deleted. "
        "Check the role order in Server Settings → Roles if staff roles need to manage other roles.",
        ephemeral=True
    )

@setup.error
async def setup_error(interaction: discord.Interaction, error: app_commands.AppCommandError):
    if isinstance(error, app_commands.MissingPermissions):
        message = "You need **Manage Server** permission to run /setup."
    elif isinstance(error, app_commands.NoPrivateMessage):
        message = "Run this command inside your Discord server."
    else:
        message = f"Setup failed: `{error}`"

    if interaction.response.is_done():
        await interaction.followup.send(message, ephemeral=True)
    else:
        await interaction.response.send_message(message, ephemeral=True)

bot.run(TOKEN)
