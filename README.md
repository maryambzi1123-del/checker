# Discord Username Monitor

A fast, proxy-rotating username availability monitor for Discord that uses **only `requests`** (no `pycurl`). It supports multi-threading, live stats (R/s), and optional notifications via **Discord webhooks** and **Telegram**.

> This repo is a drop-in, requests-only remake of a pycurl-based tool.

## ✨ Features
- Rotating user-agents and proxies (HTTP/HTTPS)
- Optional Discord & Telegram notifications

---

## 📦 Quickstart

```bash
cd discord-username-monitor
python -m venv .venv && source .venv/bin/activate   # Windows: .venv\Scripts\activate
pip install -r requirements.txt
cp config.example.json config.json
# Edit config.json (thread count, webhooks/tokens)
# Put proxies in data/proxies.txt and usernames in data/usernames.txt
python tool_requests.py
```

### Files to edit / prepare
- `config.json` — copy from the example and fill in your values
- `data/proxies.txt` — one proxy per line: either `IP:PORT` or `IP:PORT:USER:PASS`
- `data/usernames.txt` — one username per line (without `@`)

---

## ⚙️ Configuration

`config.example.json` (copy to `config.json` and edit):
```json
{
  "threads": 50,
  "enable_notifications": {
    "discord": false,
    "telegram": false
  },
  "discord_webhook": "",
  "telegram_bot_token": "",
  "telegram_chat_id": ""
}
```

**Notes**
- If `config.json` is missing, the tool will create one for you on first run.
- Set `"discord": true` or `"telegram": true` to enable notifications and provide the values.

---

## 🧪 Proxy & Username files

- `data/proxies.txt`
  - `IP:PORT`
  - `IP:PORT:USER:PASS`

- `data/usernames.txt`
  - One username per line, e.g.:
    ```
    dreamy
    comet
    hyperbeam
    ```

---

## 🖥️ What you’ll see
A live status line like:
```
[Running] Available: (3) [ Attempts: 12,345 | R/s: 97 | Rate-Limit: 4 | Err: 1 ]
```
When a username is available, you’ll also see:
```
[+] Username @example is available
```

---

## 🔔 Notifications (Optional)
- **Discord**: set `discord_webhook` to your webhook URL and enable `"discord": true`
- **Telegram**: set `telegram_bot_token` and `telegram_chat_id`, then enable `"telegram": true`

---

## 🛡️ Tips
- Too man threads may trigger rate limits (HTTP 429). This tool backs off briefly and retries.
- Use a WIDE pool of proxies.

---

## 🐍 Run
```bash
python tool_requests.py
```

---

## 🧰 Tech
- Python 3.9+
- [`requests`](https://pypi.org/project/requests/)

---

