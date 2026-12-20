"""Read Telegram cloud chats from a local Codex installation."""

import argparse
import asyncio
import json
import os
import sys
from getpass import getpass
from pathlib import Path

from telethon import TelegramClient, errors, functions, utils

STATE = Path.home() / ".gpt-gram"


def emit(**data):
    print(json.dumps(data, ensure_ascii=False), flush=True)


async def login(client):
    import tkinter as tk

    import qrcode
    from PIL import ImageTk

    root = tk.Tk()
    root.title("GPT Gram | Telegram > Settings > Devices > Link Desktop Device")
    label = tk.Label(root)
    label.pack()
    closed = False

    def close():
        nonlocal closed
        closed = True

    root.protocol("WM_DELETE_WINDOW", close)
    qr = await client.qr_login()
    try:
        while True:
            image = ImageTk.PhotoImage(qrcode.make(qr.url).get_image())
            label.configure(image=image)
            wait = asyncio.create_task(qr.wait())
            while not wait.done():
                root.update()
                if closed:
                    wait.cancel()
                    await asyncio.gather(wait, return_exceptions=True)
                    return
                await asyncio.sleep(0.05)
            try:
                await wait
                break
            except asyncio.TimeoutError:
                await qr.recreate()
    except errors.SessionPasswordNeededError:
        root.withdraw()
        await client.sign_in(password=getpass("Telegram two-step password: "))
    finally:
        root.destroy()


async def read(client, args):
    if args.command == "chats":
        async for dialog in client.iter_dialogs():
            if args.query.casefold() in dialog.name.casefold():
                emit(chat=dialog.id, title=dialog.name)
        return

    peer = await client.get_input_entity(args.chat)
    if args.command == "topics":
        result = await client(functions.messages.GetForumTopicsRequest(
            peer, None, 0, 0, 100, q=args.query or None))
        for topic in result.topics:
            if hasattr(topic, "title"):
                emit(topic=topic.id, title=topic.title)
        if result.count > len(result.topics):
            print("Partial list. Narrow the topic query.", file=sys.stderr)
        return

    if args.command == "download":
        message = await client.get_messages(peer, ids=args.message)
        if not message or not (message.document or message.photo):
            raise SystemExit("No document or photo on this message.")
        with args.path.open("xb") as stream:
            await client.download_media(message, file=stream)
        emit(path=str(args.path.resolve()), bytes=args.path.stat().st_size)
        return

    # Telethon ignores server-side search when fetching forum replies.
    local_search = bool(args.topic and args.search)
    remaining = args.limit
    async for m in client.iter_messages(
        peer, limit=None if local_search else args.limit, offset_id=args.before, min_id=args.after,
        reply_to=args.topic, search=None if local_search else args.search or None
    ):
        if local_search and args.search.casefold() not in (m.raw_text or "").casefold():
            continue
        sender = utils.get_display_name(m.sender) if m.sender else None
        link = None
        if m.is_channel:
            link = f"https://t.me/c/{m.peer_id.channel_id}/{m.id}"
        emit(id=m.id, date=m.date.isoformat(), sender=sender, sender_id=m.sender_id,
             reply=m.reply_to_msg_id, topic=getattr(m.reply_to, "reply_to_top_id", None),
             text=m.raw_text, link=link, album=m.grouped_id,
             file=m.file.name if m.file else None, media=m.file.mime_type if m.file else None)
        remaining -= 1
        if remaining <= 0:
            break


async def main(args):
    STATE.mkdir(mode=0o700, exist_ok=True)
    config = STATE / "api.json"
    if not config.exists():
        if args.command != "login":
            raise SystemExit("Run login in a private terminal first.")
        api = dict(api_id=int(input("Telegram API ID: ")), api_hash=getpass("API hash: ").strip())
        config.write_text(json.dumps(api), encoding="utf-8")
    client = TelegramClient(str(STATE / "telegram"), **json.loads(config.read_text("utf-8")),
                            device_model="GPT Gram")
    await client.connect()
    try:
        authorized = await client.is_user_authorized()
        if args.command == "login" and not authorized:
            await login(client)
            authorized = await client.is_user_authorized()
        if args.command in ("login", "status"):
            emit(authorized=authorized)
        elif not authorized:
            raise SystemExit("Session expired. Run login again.")
        else:
            await read(client, args)
    finally:
        await client.disconnect()


def parse_args():
    parser = argparse.ArgumentParser(description=__doc__)
    commands = parser.add_subparsers(dest="command", required=True)
    for name in ("login", "status", "chats", "topics", "messages", "download"):
        cmd = commands.add_parser(name)
        if name in ("topics", "messages", "download"):
            cmd.add_argument("chat", type=int)
        if name in ("chats", "topics"):
            cmd.add_argument("query", nargs="?", default="")
        if name == "messages":
            cmd.add_argument("--search", default="")
            for flag in ("before", "after", "topic", "limit"):
                cmd.add_argument("--" + flag, type=int,
                                 default={"topic": None, "limit": 50}.get(flag, 0))
        if name == "download":
            cmd.add_argument("message", type=int)
            cmd.add_argument("path", type=Path)
    return parser.parse_args()


if __name__ == "__main__":
    os.umask(0o077)
    sys.stdout.reconfigure(encoding="utf-8")
    asyncio.run(main(parse_args()))
