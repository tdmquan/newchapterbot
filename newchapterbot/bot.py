import requests
from bs4 import BeautifulSoup
import json
import os

STATE_FILE = "state.json"

BOT_TOKEN = os.getenv("BOT_TOKEN")
CHAT_ID = os.getenv("CHAT_ID")

MANGA_LIST = json.loads(os.getenv("MANGA_LIST", "{}"))


def get_latest_chapter(url):
    headers = {"User-Agent": "Mozilla/5.0"}
    r = requests.get(url, headers=headers, timeout=10)
    soup = BeautifulSoup(r.text, "html.parser")

    chap = soup.select_one(".works-chapter-item a")
    if not chap:
        return None, None

    return chap.text.strip(), chap["href"]


def load_state():
    try:
        with open(STATE_FILE) as f:
            return json.load(f)
    except:
        return {}


def save_state(data):
    with open(STATE_FILE, "w") as f:
        json.dump(data, f)


def send_telegram(message):
    url = f"https://api.telegram.org/bot{BOT_TOKEN}/sendMessage"
    data = {"chat_id": CHAT_ID, "text": message}
    requests.post(url, data=data)


def main():
    state = load_state()

    for name, url in MANGA_LIST.items():
        try:
            latest_name, latest_link = get_latest_chapter(url)
            if not latest_name:
                continue

            last_saved = state.get(name)

            if latest_name != last_saved:
                msg = f"📢 {name} có chap mới!\n{latest_name}\n{latest_link}"
                send_telegram(msg)
                state[name] = latest_name

        except Exception as e:
            send_telegram(f"⚠️ Lỗi khi check {name}")

    save_state(state)


if __name__ == "__main__":
    main()
