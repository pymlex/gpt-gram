# GPT Gram

A [Codex](https://developers.openai.com/codex/skills/) skill for reading Telegram chats, following replies, and working with shared files. It uses [Telethon](https://github.com/LonamiWebs/Telethon) and your Telegram account.

Ask Codex to find the original assignment in a group, check later replies for changes, and compare the final requirements with the attached slides. It can link back to the messages it used.

## Installation

Paste this into Codex on a desktop with Git, Python 3.10+ and Tk:

> Clone https://github.com/pymlex/gpt-gram into ~/.agents/skills/gpt-gram and run python gram.py from that directory. Keep it running while I sign in. Check that authorization succeeded.

The [launcher](gram.py) creates a virtual environment and installs the dependencies. On first use, enter your [Telegram API ID and hash](https://my.telegram.org/apps) in the local dialogs. If TELEGRAM_API_ID and TELEGRAM_API_HASH are already set, the QR window opens directly.

On your phone, open **Settings > Devices > Link Desktop Device** and scan the code. Enter your two-step password in the local dialog if prompted. The session persists across Codex chats.

Start a new Codex chat and try:

> Use $gpt-gram to find the latest syllabus in my study group. Check whether the instructor changed any deadlines after posting it. Link the replies.

## Access

The [reader](scripts/gram.py) exposes read and download commands for cloud chats. Telegram grants the session account access, including the ability to send messages. Keep `~/.gpt-gram/` private. It contains your API settings and a reusable session. Telegram secret chats are unavailable.

Codex receives the messages and files it reads as context. To revoke access, terminate the GPT Gram session in Telegram under **Settings > Devices**. See [SKILL.md](SKILL.md) for the commands.
