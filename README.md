# 🎮 Steam Daily Deal Bot

An automated bot that scans Steam deals with discounts of 90% or more and posts them to Discord when triggered. The project uses Python, the CheapShark API, and GitHub Actions for manual runs.

## ✨ Features

- Scans Steam deals on demand via GitHub Actions.
- Accepts discounts from 90% through 100%, including free games.
- Skips records missing a title, Steam app ID, price or valid discount.
- Sorts deals by discount percentage in descending order.
- Splits Discord messages into multiple parts, up to 10 deals per message.
- Supports local execution with `.env` and GitHub deployment with Secrets.

## 📁 Project Structure

```text
.
|-- .github/
|   `-- workflows/
|       `-- daily_check.yml
|-- src/
|   |-- main.py
|   |-- notifier.py
|   `-- steam_api.py
|-- .gitignore
|-- .editorconfig
|-- requirements.txt
|-- README.md
`-- README.vi.md
```

## 🛠 Requirements

- Python 3.11
- A Discord webhook URL

## 🚀 Local Setup

```bash
python -m venv .venv
.venv\Scripts\activate
pip install -r requirements.txt
```

Create a `.env` file in the repository root:

```env
DISCORD_WEBHOOK_URL=https://discord.com/api/webhooks/your_webhook_here
```

Run the bot locally:

```bash
python src/main.py
```

## ⚙️ GitHub Actions Setup

Create a repository secret named `DISCORD_WEBHOOK_URL`:

1. Go to `Settings` -> `Secrets and variables` -> `Actions`.
2. Click `New repository secret`.
3. Set the name to `DISCORD_WEBHOOK_URL`.
4. Paste your Discord webhook URL as the value.

Open **Actions → Steam Daily Deal Bot → Run workflow** to start a scan. The workflow currently has no automatic schedule.

## 📣 Discord Output

On each run, the bot will:

- Call CheapShark to fetch Steam deals.
- Filter deals with discounts of 90% or higher.
- Sort them by `% savings` descending.
- Send them to Discord in chunks of up to 10 embeds.

Each embed contains:

- Game title
- Steam Store link
- Original price
- Sale price
- Discount percentage
- Game header image

## ℹ️ No-Deal Behavior

If no deals meet the 90% threshold, the bot only writes a log message and does not send anything to Discord.

## 🔐 Environment Variables

- `DISCORD_WEBHOOK_URL`: primary webhook URL.
- `DISCORD_WEBHOOK`: fallback variable still accepted by `src/notifier.py`.

## Offline checks

See [test instructions](tests/README.md) to verify filtering and delivery without sending Discord messages.

## Partial Discord delivery

The bot trims both webhook values and uses the fallback if the primary is blank.
Use the direct webhook URL. Redirects stop delivery, as do other non-2xx responses.
If part 2 fails, part 1 may already be visible. Check the channel before rerunning
because a new run starts at part 1.

## 📦 Dependencies

- `requests`
- `python-dotenv`
- `pytz`

## 📝 Encoding Note

The repository should be saved in UTF-8. If your terminal displays broken characters, verify:

- your editor is saving files as `UTF-8`
- your PowerShell or terminal session is reading the correct encoding

The repository includes [.editorconfig](.editorconfig) to reduce encoding-related issues in future edits.

## 🌐 Language Versions

- English: [README.md](README.md)
- Vietnamese: [README.vi.md](README.vi.md)
