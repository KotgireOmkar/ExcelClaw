# 📊 Excel Bot — AI-Powered Telegram Excel Editor

A Telegram bot that accepts Excel files and applies changes using **natural language prompts**, powered by **Groq (Llama 3.3 70B)** and **Pandas**.

---

## ✨ Features

- 📁 Upload any `.xlsx` or `.xls` file directly in Telegram
- 💬 Describe what you want done in plain English
- 🤖 The bot uses an LLM to generate and execute the correct Pandas code
- 📤 Receive the modified Excel file back instantly
- 🔗 Changes are **chained** — each prompt builds on the previous result

## 🗂 Example Prompts

| Prompt | What it does |
|---|---|
| `Add a Total column by multiplying Price and Quantity` | Creates a new `Total` column |
| `Sort by Date in descending order` | Sorts the sheet by date |
| `Remove rows where Sales is less than 100` | Filters out low-sales rows |
| `Rename column Name to Full Name` | Renames a column |
| `Drop the Age column` | Removes a column entirely |

---

## 🚀 Setup

### 1. Clone the repository
```bash
git clone https://github.com/YOUR_USERNAME/excel-bot.git
cd excel-bot
```

### 2. Install dependencies
```bash
pip install -r requirements.txt
```

### 3. Configure environment variables
Copy the example env file and fill in your keys:
```bash
cp .env.example .env
```

Edit `.env`:
```
TELEGRAM_BOT_TOKEN=your_telegram_bot_token
GROQ_API_KEY=your_groq_api_key
```

- Get a **Telegram Bot Token** from [@BotFather](https://t.me/BotFather)
- Get a **Groq API Key** from [console.groq.com](https://console.groq.com)

### 4. Run the bot
```bash
python bot.py
```

---

## 🏗 Project Structure

```
excel-bot/
├── bot.py              # Telegram bot handlers & entry point
├── excel_handler.py    # Excel reading, code execution, and export
├── llm.py              # Groq LLM integration for code generation
├── requirements.txt    # Python dependencies
├── .env.example        # Template for environment variables
└── .gitignore
```

## 📦 Dependencies

| Package | Purpose |
|---|---|
| `python-telegram-bot` | Telegram Bot API |
| `pandas` | DataFrame manipulation |
| `openpyxl` | Read/write `.xlsx` files |
| `python-calamine` | Handle Strict Open XML format |
| `xlrd` | Handle legacy `.xls` files |
| `groq` | LLM API (Llama 3.3 70B) |
| `python-dotenv` | Load `.env` variables |

---

## ⚠️ Disclaimer

This bot uses an LLM to generate and `exec()` Python code on your data. It is intended for **personal use**. Do not expose it publicly without adding proper sandboxing.
