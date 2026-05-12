import logging
import os
from datetime import datetime, timezone

from telegram import InlineKeyboardButton, InlineKeyboardMarkup, Update
from telegram.ext import Application, CallbackQueryHandler, CommandHandler, ContextTypes

logging.basicConfig(
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    level=logging.INFO,
)
logger = logging.getLogger(__name__)

# In Telegram Bot API, bots cannot detect that a person simply "read" a message.
# Workaround: attach a button "I've read" and notify the owner when recipient taps it.

OWNER_CHAT_ID = int(os.getenv("OWNER_CHAT_ID", "0"))
BOT_TOKEN = os.getenv("BOT_TOKEN", "")


def utc_now() -> str:
    return datetime.now(timezone.utc).strftime("%Y-%m-%d %H:%M:%S UTC")


async def start(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    await update.message.reply_text(
        "Привет! Этот бот отправляет отчет владельцу, когда получатель нажимает кнопку 'Прочитал'.\n\n"
        "Команда:\n"
        "/send_readable <chat_id> <текст> — отправить сообщение с кнопкой подтверждения прочтения."
    )


async def send_readable(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    if update.effective_chat is None or update.message is None:
        return

    if OWNER_CHAT_ID == 0:
        await update.message.reply_text("Ошибка: не задан OWNER_CHAT_ID в переменных окружения.")
        return

    if update.effective_chat.id != OWNER_CHAT_ID:
        await update.message.reply_text("Доступно только владельцу бота.")
        return

    if len(context.args) < 2:
        await update.message.reply_text("Использование: /send_readable <chat_id> <текст>")
        return

    try:
        target_chat_id = int(context.args[0])
    except ValueError:
        await update.message.reply_text("chat_id должен быть числом.")
        return

    text = " ".join(context.args[1:])

    keyboard = InlineKeyboardMarkup([
        [InlineKeyboardButton("✅ Прочитал", callback_data=f"read::{update.effective_chat.id}::{target_chat_id}")]
    ])

    sent = await context.bot.send_message(
        chat_id=target_chat_id,
        text=text,
        reply_markup=keyboard,
    )

    await update.message.reply_text(
        f"Сообщение отправлено в чат {target_chat_id}. message_id={sent.message_id}"
    )


async def on_read_callback(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    query = update.callback_query
    if query is None or query.message is None or query.from_user is None:
        return

    await query.answer("Спасибо! Подтверждение отправлено.")

    payload = query.data or ""
    if not payload.startswith("read::"):
        return

    _, owner_id_str, _ = payload.split("::", maxsplit=2)

    try:
        owner_id = int(owner_id_str)
    except ValueError:
        logger.warning("Invalid owner id in callback payload: %s", payload)
        return

    reader = query.from_user
    source_message = query.message

    report = (
        "📩 Отчет о прочтении\n"
        f"Кто подтвердил: @{reader.username or '-'} (id={reader.id}, имя={reader.full_name})\n"
        f"Чат: {source_message.chat.id}\n"
        f"Сообщение: {source_message.message_id}\n"
        f"Время подтверждения: {utc_now()}"
    )

    await context.bot.send_message(chat_id=owner_id, text=report)

    # Disable button after click to avoid repeated confirmations.
    await query.edit_message_reply_markup(reply_markup=None)


def main() -> None:
    if not BOT_TOKEN:
        raise RuntimeError("Set BOT_TOKEN environment variable")

    app = Application.builder().token(BOT_TOKEN).build()
    app.add_handler(CommandHandler("start", start))
    app.add_handler(CommandHandler("send_readable", send_readable))
    app.add_handler(CallbackQueryHandler(on_read_callback, pattern=r"^read::"))

    app.run_polling()


if __name__ == "__main__":
    main()
