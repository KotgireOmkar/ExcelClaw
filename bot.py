import os
import logging
from dotenv import load_dotenv
from telegram import Update
from telegram.ext import Application, CommandHandler, MessageHandler, filters, ContextTypes
from excel_handler import ExcelHandler

# Enable logging
logging.basicConfig(
    format="%(asctime)s - %(name)s - %(levelname)s - %(message)s", level=logging.INFO
)
logger = logging.getLogger(__name__)

# Dictionary to map chat_id -> downloaded file path
user_sessions = {}

async def start(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    """Send a message when the command /start is issued."""
    await update.message.reply_text(
        "Hi! Send me an Excel file (.xlsx or .xls) and I'll keep it ready. "
        "Then, you can send me text prompts describing what you want to change, and I will do my best!"
    )

async def handle_document(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    """Download the uploaded excel file."""
    doc = update.message.document
    if not (doc.file_name.endswith('.xlsx') or doc.file_name.endswith('.xls')):
        await update.message.reply_text("Please upload a valid Excel file (.xlsx or .xls).")
        return
        
    chat_id = update.message.chat_id
    file = await context.bot.get_file(doc.file_id)
    
    # Store locally in a temp path or a dedicated dir
    os.makedirs('data', exist_ok=True)
    file_path = f"data/{chat_id}_{doc.file_name}"
    
    await file.download_to_drive(file_path)
    
    user_sessions[chat_id] = file_path
    
    # Sanity check with ExcelHandler
    try:
        handler = ExcelHandler(file_path)
        cols, _ = handler.get_context()
        await update.message.reply_text(
            f"File received! Detected columns: {', '.join(cols)}\n"
            "Now you can tell me what to do with it. For example: 'Drop the Age column', or 'Sort by Date in descending order'."
        )
    except Exception as e:
        await update.message.reply_text(f"Sorry, I couldn't process this file. Error: {e}")

async def handle_text(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    """Handle text messages and apply LLM-generated code to the uploaded file."""
    chat_id = update.message.chat_id
    prompt = update.message.text
    
    if chat_id not in user_sessions:
        await update.message.reply_text("Please upload an Excel file first.")
        return
        
    file_path = user_sessions[chat_id]
    
    msg = await update.message.reply_text("Processing your request... 🤖")
    
    try:
        handler = ExcelHandler(file_path)
        handler.apply_prompt(prompt)
        
        # Save output and send back
        output_path = f"data/{chat_id}_modified.xlsx"
        handler.export(output_path)
        
        await context.bot.send_document(
            chat_id=chat_id, 
            document=open(output_path, 'rb'),
            caption="Here is your modified file!"
        )
        
        # We can update the session file_path to the modified one, so subsequent changes chain on top
        # Alternatively, we leave the base file as-is and they always work off the original.
        # It's usually better to chain:
        os.replace(output_path, file_path)
        
    except Exception as e:
        await msg.edit_text(f"Failed to process your request. Error:\n```\n{e}\n```", parse_mode="Markdown")
        logger.exception("Error processing prompt: %s", e)
    else:
        await msg.delete()

def main() -> None:
    """Start the bot."""
    load_dotenv()
    
    token = os.getenv("TELEGRAM_BOT_TOKEN")
    if not token:
        logger.error("TELEGRAM_BOT_TOKEN not set in environment.")
        return

    # Create the Application and pass it your bot's token.
    application = Application.builder().token(token).build()

    # on different commands - answer in Telegram
    application.add_handler(CommandHandler("start", start))

    # on non command i.e message - update the excel
    application.add_handler(MessageHandler(filters.Document.ALL, handle_document))
    application.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND, handle_text))

    # Run the bot until the user presses Ctrl-C
    logger.info("Bot is starting...")
    application.run_polling(allowed_updates=Update.ALL_TYPES)

if __name__ == "__main__":
    main()
