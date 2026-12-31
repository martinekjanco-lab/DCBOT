MEBER BOT — HOSTED DEPLOYMENT PACKAGE
=====================================

This package is prepared for cloud hosting. You do NOT need Python installed on
your own Windows computer. The hosting provider builds and runs the Docker image.

IMPORTANT: This ZIP does not itself create a hosting account, deploy the bot, or
invite the bot to Discord. You must deploy it in your own hosting account and
authorize the bot into your server.

RECOMMENDED: RAILWAY
--------------------
1. Create/sign in to an account at https://railway.com/
2. Create a new GitHub repository (private is recommended) at https://github.com/
3. Upload the contents of this ZIP to that repository (not the ZIP file itself).
   Keep bot.py, Dockerfile, railway.json and requirements.txt at the repository root.
4. In Railway, choose New Project > Deploy from GitHub Repo and select the repo.
5. Open the deployed service's Variables section and add:
      DISCORD_BOT_TOKEN = your Discord bot token
6. Add a persistent volume to the service, mounted at /data, so the selected role
   configuration survives restarts/redeploys.
7. Deploy. Check the service logs for "Meber Bot is online."

The provider may require a paid plan or trial/payment details. Check its current
pricing before deploying.

DISCORD BOT SETUP
-----------------
1. Go to https://discord.com/developers/applications
2. Create an application named Meber Bot, then add a Bot user.
3. In Bot > Privileged Gateway Intents, enable SERVER MEMBERS INTENT.
4. Copy the bot token and add it as DISCORD_BOT_TOKEN in Railway Variables.
   Never put your real token in GitHub or share it with anyone.
5. In OAuth2 > URL Generator, select scopes:
      bot
      applications.commands
   Select bot permissions:
      Manage Roles
      View Channels
      Send Messages
6. Open the generated OAuth2 URL and invite the bot to your server.
   The server invite link you supplied is not the bot authorization link.

CONFIGURE THE ROLE
------------------
1. Create the role you want members to receive in Discord.
2. In Server Settings > Roles, move the Meber Bot role ABOVE that role.
3. Confirm Meber Bot has Manage Roles permission.
4. In your server, an administrator runs:
      /meberbot role set
   Then choose the target role in the role picker.
5. The bot assigns it to current members and automatically to new members.
   Use /meberbot status to check the selected role.

NOTES
-----
- This bot does not remove any other roles.
- Only server administrators can change the configured role.
- If the bot is offline, it cannot process joins.
- Keep the /data volume attached to preserve config.json.
- Never share your Discord bot token. If it was exposed, reset it in the Developer Portal.
