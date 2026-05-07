# Daily Update Telegram Bot

A Telegram bot that sends users a personalised daily report containing:
- Current weather and Air Quality Index (AQI) for their city
- Top 5 news headlines from major Indian news sources

## Features

- Conversational setup via `/start` — collects city, country, and preferred delivery time
- Weather data powered by [WeatherAPI](https://www.weatherapi.com/)
- News data powered by [NewsAPI](https://newsapi.org/)
- Daily reports delivered automatically at the user's chosen time (UTC)
- `/stop` command to cancel updates at any time

## Requirements

- Python 3.11+
- A Telegram bot token (create one via [@BotFather](https://t.me/BotFather))
- A [WeatherAPI](https://www.weatherapi.com/) key
- A [NewsAPI](https://newsapi.org/) key

## Setup

### 1. Clone the repository

```bash
git clone <repo-url>
cd <repo-directory>
```

### 2. Install dependencies

```bash
pip install -r requirements.txt
```

Or if using `pyproject.toml`:

```bash
pip install .
```

### 3. Configure environment variables

Create a `.env` file in the project root (or set these in your environment / hosting secrets):

```
TELEGRAM_BOT_TOKEN=your_telegram_bot_token
WEATHER_API_KEY=your_weatherapi_key
NEWS_API_KEY=your_newsapi_key
```

> On Replit, add these via the **Secrets** tab — no `.env` file needed.

### 4. Run the bot

```bash
python main.py
```

You should see `Bot is running...` in the console.

## Usage

1. Open Telegram and search for your bot.
2. Send `/start` and follow the prompts to enter your city, country, and preferred report time (HH:MM, 24-hour UTC).
3. The bot will confirm and send your daily report at the scheduled time.
4. Send `/stop` at any time to cancel updates.

## Project Structure

```
main.py          # Main bot logic
pyproject.toml   # Project metadata and dependencies
README.md        # This file
```
