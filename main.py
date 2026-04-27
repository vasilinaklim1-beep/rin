import logging
import asyncio
from telegram import Update
from telegram.ext import ApplicationBuilder, CommandHandler, MessageHandler, filters, ContextTypes

# Включаем логирование
logging.basicConfig(format='%(asctime)s - %(name)s - %(levelname)s - %(message)s', level=logging.INFO)
logger = logging.getLogger(__name__)

# Замените 'YOUR_TOKEN' на токен вашего бота
TOKEN = '8787222970:AAH3SeCcF5oI5Jy0ULtc1ghLPKIdXbQ4HSk'
OWNER_ID = '7429613200'  # Замените на ID владельца бота

# Словарь для хранения ID пользователей и их сообщений
user_messages = {}


async def start(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    await update.message.reply_text(
        "просто анонка\n\n<blockquote><i>Создано с помощью @ReFatherBot</i></blockquote>",
        parse_mode='HTML'
    )


async def echo(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    try:
        # Получаем имя пользователя
        username = update.message.from_user.username or "Без имени"
        user_id = update.message.from_user.id
        message_text = update.message.text

        # Формируем сообщение для владельца
        owner_message = f"@{username} (ID: {user_id}): {message_text}"
        user_messages[user_id] = message_text  # Сохраняем сообщение пользователя
        await context.bot.send_message(chat_id=OWNER_ID, text=owner_message)

        # Отвечаем пользователю в том же чате
        reply_message = await update.message.reply_text("✅ Сообщение успешно отправлено")

        # Ждем 2 секунды и удаляем сообщение
        await asyncio.sleep(2)
        await context.bot.delete_message(chat_id=reply_message.chat.id, message_id=reply_message.message_id)

    except Exception as e:
        logger.error(f"Ошибка в обработке сообщения: {e}")


async def respond_to_user(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    if update.message.from_user.id == int(OWNER_ID):
        # Проверяем, есть ли текст сообщения и ID пользователя
        if len(context.args) < 2:
            await update.message.reply_text("Используйте: /reply <user_id> <ваш ответ>")
            return

        user_id = context.args[0]
        response_text = ' '.join(context.args[1:])

        if int(user_id) in user_messages:
            await context.bot.send_message(chat_id=user_id, text=response_text)
            await update.message.reply_text("✅ Ответ отправлен!")
        else:
            await update.message.reply_text("Пользователь не найден или не отправлял сообщения.")


def main() -> None:
    # Создаем приложение и передаем ему токен бота
    application = ApplicationBuilder().token(TOKEN).build()

    # Обработчик команды /start
    application.add_handler(CommandHandler("start", start))

    # Обработчик текстовых сообщений
    application.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND, echo))

    # Обработчик команды для ответа пользователю
    application.add_handler(CommandHandler("reply", respond_to_user))

    # Запускаем бота
    application.run_polling()


if __name__ == '__main__':
    main()
