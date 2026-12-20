# GPT Gram

A [Codex](https://developers.openai.com/codex/skills/) skill for reading Telegram chats, following replies, and working with shared files. It uses [Telethon](https://github.com/LonamiWebs/Telethon) and your Telegram account.

Ask Codex to find the original assignment in a group, check later replies for changes, and compare the final requirements with the attached slides. It can link back to the messages it used.

## Installation

Run these commands in a local terminal with Python 3.10+ and Tk installed.

```sh
git clone https://github.com/pymlex/gpt-gram.git ~/.agents/skills/gpt-gram
cd ~/.agents/skills/gpt-gram
python -m venv .venv
```

Activate the environment with `source .venv/bin/activate` on macOS or Linux, or `.\.venv\Scripts\Activate.ps1` in Windows PowerShell.

```sh
python -m pip install -r requirements.txt
python scripts/gram.py login
```

Get your API ID and hash from [Telegram API development tools](https://my.telegram.org/apps). Enter them in the terminal. On your phone, open **Settings > Devices > Link Desktop Device** and scan the QR code in the local window. If you use two-step verification, enter your password in the terminal.

Start a new Codex chat and try:

> Use $gpt-gram to find the latest syllabus in my study group. Check whether the instructor changed any deadlines after posting it. Link the replies.

## Access

The [reader](scripts/gram.py) exposes read and download commands for cloud chats. Telegram grants the session account access, including the ability to send messages. Keep `~/.gpt-gram/` private. It contains your API settings and a reusable session. Telegram secret chats are unavailable.

Codex receives the messages and files it reads as context. To revoke access, terminate the GPT Gram session in Telegram under **Settings > Devices**. See [SKILL.md](SKILL.md) for the commands.
