import asyncio
import json
import os

from telethon import TelegramClient
from telethon.sessions import StringSession

try:
    from dotenv import load_dotenv
    load_dotenv()
except ImportError:
    pass  # GitHub Actions injects env vars directly

API_ID   = int(os.environ["API_ID"])
API_HASH = os.environ["API_HASH"]
SOURCE   = int(os.environ["SOURCE_ID"])
RECIPIENTS = [r.strip() for r in os.environ["RECIPIENTS"].split(",") if r.strip()]
SESSION_STRING = os.environ.get("SESSION_STRING", "")

HERE  = os.path.dirname(os.path.abspath(__file__))
STATE = os.path.join(HERE, "papers_last_id.json")
SESS  = StringSession(SESSION_STRING) if SESSION_STRING else os.path.join(HERE, "papers_session")
DELAY = 2


def load_last():
    if os.path.exists(STATE):
        return json.load(open(STATE)).get("last_id")
    return None


def save_last(i):
    json.dump({"last_id": i}, open(STATE, "w"))


async def main():
    async with TelegramClient(SESS, API_ID, API_HASH) as client:
        last = load_last()

        if last is None:
            latest = await client.get_messages(SOURCE, limit=1)
            seed = latest[0].id if latest else 0
            save_last(seed)
            print(f"First run — seeded state at message id {seed}. Nothing forwarded.")
            return

        msgs = [m async for m in client.iter_messages(SOURCE, min_id=last)]
        if not msgs:
            print("No new messages.")
            return

        targets = []
        for phone in RECIPIENTS:
            try:
                targets.append((phone, await client.get_entity(phone)))
            except Exception as e:
                print(f"Skip {phone}: {e}")

        if not targets:
            print("No resolvable recipients; aborting without advancing state.")
            return

        for m in reversed(msgs):  # oldest first
            for phone, entity in targets:
                try:
                    await m.forward_to(entity)
                    print(f"msg {m.id} -> {phone} ok")
                except Exception as e:
                    print(f"msg {m.id} -> {phone} FAIL: {e}")
                await asyncio.sleep(DELAY)

        save_last(max(m.id for m in msgs))
        print(f"Forwarded {len(msgs)} message(s) to {len(targets)} recipient(s).")


if __name__ == "__main__":
    asyncio.run(main())
