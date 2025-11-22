# -*- coding: utf-8 -*-

import os
import sys
import json
import time
import signal
import random
import threading
from queue import Queue
from typing import List

import requests

BANNER = "checker y7mx Server v2.0 "

USER_AGENTS = [
    "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/124.0 Safari/537.36",
    "Mozilla/5.0 (Macintosh; Intel Mac OS X 13_4) AppleWebKit/605.1.15 (KHTML, like Gecko) Version/17.4 Safari/605.1.15",
    "Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/123.0 Safari/537.36",
    "Mozilla/5.0 (iPhone; CPU iPhone OS 17_4 like Mac OS X) AppleWebKit/605.1.15 (KHTML, like Gecko) Version/17.4 Mobile/15E148 Safari/604.1",
]

DISCORD_ATTEMPT_ENDPOINTS = [
    "https://discord.com/api/v9/unique-username/username-attempt-unauthed",
    "https://canary.discord.com/api/v9/unique-username/username-attempt-unauthed",
]

DELAY_BETWEEN = 0.5  # كما كان

class Counters:
    def __init__(self):
        self.lock = threading.Lock()
        self.available = 0
        self.attempts = 0
        self.errors = 0
        self.running = True

class Notifications:
    def __init__(self, cfg: dict):
        self.enable_discord = str(cfg.get("enable_notifications", {}).get("discord", "false")).lower() == "true"
        self.enable_telegram = str(cfg.get("enable_notifications", {}).get("telegram", "false")).lower() == "true"
        self.discord_webhook = cfg.get("discord_webhook", "")
        self.telegram_bot_token = cfg.get("telegram_bot_token", "")
        self.telegram_chat_id = cfg.get("telegram_chat_id", "")
        self.telegram_photo_url = cfg.get("telegram_photo_url", "")

    def send_discord(self, username: str):
        if not self.enable_discord or not self.discord_webhook:
            return
        payload = {
            "content": "@everyone",
            "embeds": [{"title": f"Username Available: @{username}", "color": 16711680}]
        }
        try:
            requests.post(self.discord_webhook, json=payload, timeout=10)
        except:
            pass

    # إرسال Telegram غير متزامن
    def send_telegram_async(self, username: str):
        threading.Thread(target=self.send_telegram, args=(username,), daemon=True).start()

    def send_telegram(self, username: str):
        if not self.enable_telegram or not (self.telegram_bot_token and self.telegram_chat_id):
            return

        # إرسال صورة إذا موجودة
        if self.telegram_photo_url:
            url = f"https://api.telegram.org/bot{self.telegram_bot_token}/sendPhoto"
            payload = {
                "chat_id": self.telegram_chat_id,
                "photo": self.telegram_photo_url,
                "caption": f"Claim ~ @{username}"
            }
            try:
                requests.get(url, params=payload, timeout=10)
                return
            except:
                pass

        # fallback بدون صورة
        url = f"https://api.telegram.org/bot{self.telegram_bot_token}/sendMessage"
        params = {"chat_id": self.telegram_chat_id, "text": f"Claim ~ @{username}"}
        try:
            requests.get(url, params=params, timeout=10)
        except:
            pass

class DataLoader:
    def __init__(self, data_dir="data"):
        self.data_dir = data_dir
        os.makedirs(self.data_dir, exist_ok=True)
        self.proxies_file = os.path.join(self.data_dir, "proxies.txt")
        self.usernames_file = os.path.join(self.data_dir, "usernames.txt")
        for path in (self.proxies_file, self.usernames_file):
            if not os.path.exists(path):
                with open(path, "w", encoding="utf-8") as f:
                    pass

    def load_usernames(self) -> List[str]:
        with open(self.usernames_file, "r", encoding="utf-8") as f:
            items = [line.strip() for line in f if line.strip()]
        if not items:
            print("[-] No usernames found in data/usernames.txt")
            sys.exit(1)
        return items

    def load_proxies(self) -> List[str]:
        with open(self.proxies_file, "r", encoding="utf-8") as f:
            raw = [line.strip() for line in f if line.strip()]
        if not raw:
            print("[-] No proxies found in data/proxies.txt")
            sys.exit(1)
        proxies = []
        for p in raw:
            parts = p.split(":")
            if len(parts) == 2:
                host, port = parts
                proxies.append(f"http://{host}:{port}")
            elif len(parts) == 4:
                host, port, user, pwd = parts
                proxies.append(f"http://{user}:{pwd}@{host}:{port}")
        if not proxies:
            print("[-] No valid proxies parsed")
            sys.exit(1)
        return proxies

class UsernameChecker(threading.Thread):
    def __init__(self, q: Queue, proxies: List[str], counters: Counters, notifier: Notifications, timeout: float = 8.0):
        super().__init__(daemon=True)
        self.q = q
        self.proxies = proxies
        self.counters = counters
        self.notifier = notifier
        self.timeout = timeout
        self.session = requests.Session()

    def run(self):
        local_checked = 0
        max_retries = 3

        while self.counters.running:
            try:
                username = self.q.get(timeout=0.5)
            except:
                continue

            endpoint = random.choice(DISCORD_ATTEMPT_ENDPOINTS)
            headers = {"User-Agent": random.choice(USER_AGENTS), "Content-Type": "application/json"}
            data = {"username": username}
            proxy_url = random.choice(self.proxies)
            proxies = {"http": proxy_url, "https": proxy_url}

            attempt = 0
            got_result = False
            while attempt < max_retries and not got_result and self.counters.running:
                attempt += 1
                try:
                    resp = self.session.post(endpoint, json=data, headers=headers, proxies=proxies, timeout=self.timeout)
                    code = resp.status_code
                    text = resp.text

                    if code == 429:
                        time.sleep(1 * attempt)
                        continue
                    if code >= 500:
                        time.sleep(0.5 * attempt)
                        continue

                    try:
                        data_json = resp.json()
                    except:
                        data_json = {}

                    with self.counters.lock:
                        self.counters.attempts += 1
                        taken_val = None
                        if isinstance(data_json, dict) and "taken" in data_json:
                            taken_val = data_json.get("taken")
                        else:
                            if '"taken":false' in text:
                                taken_val = False
                            elif '"taken":true' in text:
                                taken_val = True

                        if taken_val is False:
                            self.counters.available += 1
                            status = "متاح ✅"
                            try:
                                self.notifier.send_discord(username)
                                self.notifier.send_telegram_async(username)  # <<< الآن غير متزامن
                            except:
                                pass
                        elif taken_val is True:
                            status = "غير متاح ❌"
                        else:
                            status = "غير مؤكد ❓"

                        local_checked += 1
                        print(f"{username} : {status} | مفحوص: {self.counters.attempts} | متاح: {self.counters.available}")

                    got_result = True

                except:
                    if attempt >= max_retries:
                        with self.counters.lock:
                            self.counters.errors += 1
                        self.q.put(username)
            
            self.q.task_done()
            time.sleep(DELAY_BETWEEN)

            if local_checked % 300 == 0 and local_checked != 0:
                print("\n[!] Pausing for 1 minute...")
                time.sleep(60)

def stop(counters: Counters):
    with counters.lock:
        counters.running = False
    print("\n[:::] Stopping...")

def main():
    os.system('cls' if os.name == 'nt' else 'clear')
    print(BANNER)

    cfg_path = "config.json"
    if not os.path.exists(cfg_path):
        with open(cfg_path, "w", encoding="utf-8") as dst:
            dst.write(json.dumps({"threads": 50, "enable_notifications": {"discord": False, "telegram": False}}, indent=2))

    with open(cfg_path, "r", encoding="utf-8") as f:
        cfg = json.load(f)

    threads = int(cfg.get("threads", 50))
    notifier = Notifications(cfg)

    loader = DataLoader("data")
    usernames = loader.load_usernames()
    proxies = loader.load_proxies()

    print(f"\n[ - ] Threads: {threads}")
    print(f"[ - ] Usernames: {len(usernames)}")
    print(f"[ - ] Proxies: {len(proxies)}\n")

    input("Start checking users... Press Enter to continue.")

    q = Queue()
    for u in usernames:
        q.put(u)

    counters = Counters()

    workers = [UsernameChecker(q, proxies, counters, notifier) for _ in range(threads)]
    for w in workers:
        w.start()

    def handle_sigint(signum, frame):
        stop(counters)
    signal.signal(signal.SIGINT, handle_sigint)

    try:
        while counters.running:
            if q.empty():
                for u in usernames:
                    q.put(u)
            time.sleep(0.25)
    finally:
        stop(counters)
        for w in workers:
            w.join(timeout=1.0)

if __name__ == "__main__":
    main()
