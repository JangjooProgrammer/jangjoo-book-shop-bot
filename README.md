# Jangjoo Book Shop Bot

An book shopping bot application.

## Features
- Book search and browsing
- Purchase functionality
- User authentication

## Technologies
- Python
- FastAPI
- SQLite

## Setup
1. Clone the repository
2. Install dependencies: `pip install -r requirements.txt`
3. Configure `.env` file with required variables
4. Run: `python main.py`

## `.env` Variables
- `BOT_TOKEN`: Telegram bot token
- `ADMIN_IDS`: Comma-separated admin user IDs
- `DATABASE_PATH`: Path to SQLite database

## Security
- Never commit `.env` files
- The `.gitignore` includes `.env`, `*.db`, `*.session`, `__pycache__`