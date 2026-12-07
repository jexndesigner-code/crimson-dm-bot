# Crimson DM Setup — Railway

A minimal Discord bot that creates a black/red server layout with one slash command: `/setup`.

## 1. Discord Developer Portal
1. Open https://discord.com/developers/applications
2. Select your bot application.
3. In **Bot**, reset/copy the bot token. Keep it secret.
4. In **OAuth2 → URL Generator**, select scopes:
   - `bot`
   - `applications.commands`
5. Select bot permissions:
   - Manage Channels
   - Manage Roles
   - View Channels
   - Send Messages
   - Read Message History
   - Connect
   - Speak
6. Open the generated invite URL and add the bot to your server.

The bot's highest role must be above the roles it needs to manage. The person running `/setup` needs **Manage Server** permission.

## 2. Deploy on Railway
1. Upload these three files (`bot.py`, `requirements.txt`, `Procfile`) to a GitHub repository.
2. Open https://railway.com/ and create a project from that GitHub repository.
3. In the Railway service, open **Variables** and add:
   - Name: `DISCORD_TOKEN`
   - Value: your bot token
4. Deploy. The service should stay running as a worker.

## 3. Use it
In your Discord server, type `/setup` and run **Create the Crimson DM server layout**.

The bot creates missing roles, categories, and channels. It does not delete existing channels or roles. If matching category names already exist, it reuses them. The staff category is made private to the staff roles created by this template.

## Notes
- Discord may take a short time to show a newly synced slash command.
- This is a starter layout, not an exact copy of another server.
- Do not share your bot token with anyone or paste it into chat.
