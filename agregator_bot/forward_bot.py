# forward_bot.py
from pyrogram import Client, filters
from pyrogram.types import InlineKeyboardMarkup, InlineKeyboardButton
import config
from db import init_db, add_forward, list_forwards, remove_forward, get_all_forwards


# ---------- Клавіатури ----------
def main_keyboard():
    return InlineKeyboardMarkup([
        [InlineKeyboardButton("🚀 Створити правило пересилки", callback_data="create_forward")],
        [InlineKeyboardButton("📋 Переглянути правила", callback_data="list_forwards")],
    ])


def back_keyboard():
    return InlineKeyboardMarkup([[InlineKeyboardButton("⬅️ Назад", callback_data="back")]])


# ---------- Ініціалізація клієнта ----------
app = Client(
    "forwarder_bot",
    api_id=config.API_ID,
    api_hash=config.API_HASH,
    bot_token=config.BOT_TOKEN
)


# ---------- Команда /start ----------
@app.on_message(filters.command("start"))
async def start(client, message):
    await message.reply_text(
        "Привіт! Я бот для пересилки повідомлень між каналами та групами.\n\n"
        "Використай кнопки нижче для налаштування.",
        reply_markup=main_keyboard()
    )


# ---------- Обробка кнопок ----------
@app.on_callback_query()
async def callback_handler(client, cq):
    data = cq.data

    if data == "create_forward":
        await cq.message.edit_text(
            "Використання:\n\n"
            "`/add_forward <джерело> <приймач> [ключове_слово]`\n\n"
            "Приклад:\n"
            "`/add_forward @source_channel @target_channel`\n"
            "`/add_forward -1001234567890 -1009876543210 акція`",
            reply_markup=back_keyboard()
        )

    elif data == "list_forwards":
        rules = list_forwards()
        if not rules:
            await cq.message.edit_text("Немає жодного правила пересилки.", reply_markup=back_keyboard())
            return

        text = "Список правил пересилки:\n\n"
        for r in rules:
            text += f"{r[0]}. {r[1]} ➡️ {r[2]} (фільтр: {r[3] if r[3] else 'немає'})\n"

        await cq.message.edit_text(text, reply_markup=back_keyboard())

    elif data == "back":
        await cq.message.edit_text("Головне меню:", reply_markup=main_keyboard())


# ---------- Додавання правила ----------
@app.on_message(filters.command("add_forward"))
async def cmd_add_forward(client, message):
    args = message.text.split()
    if len(args) < 3:
        await message.reply_text("❌ Використання: /add_forward <джерело> <приймач> [ключове_слово]")
        return

    src_chat = args[1]
    dst_chat = args[2]
    keyword = args[3] if len(args) >= 4 else None

    add_forward(src_chat, dst_chat, keyword)
    await message.reply_text(
        f"✅ Додано правило: {src_chat} ➡️ {dst_chat} (фільтр: {keyword if keyword else 'немає'})",
        reply_markup=main_keyboard()
    )


# ---------- Видалення правила ----------
@app.on_message(filters.command("remove_forward"))
async def cmd_remove_forward(client, message):
    args = message.text.split()
    if len(args) != 2:
        await message.reply_text("❌ Використання: /remove_forward <id>")
        return

    try:
        fid = int(args[1])
        remove_forward(fid)
        await message.reply_text(f"🗑 Правило з ID {fid} видалено.", reply_markup=main_keyboard())
    except ValueError:
        await message.reply_text("❌ Невірний ID.", reply_markup=main_keyboard())


# ---------- Автоматична пересилка ----------
@app.on_message(filters.group | filters.channel)
async def auto_forward(client, message):
    rules = get_all_forwards()

    for src_chat, dst_chat, keyword in rules:
        # Перевірка, що повідомлення з правильного чату
        if str(message.chat.id) == src_chat.replace("@", "").replace("-100", "") or message.chat.username == src_chat.replace("@", ""):
            
            # Якщо є фільтр - перевіряємо текст
            if keyword and (keyword.lower() not in (message.text or "").lower()):
                continue

            try:
                await message.forward(dst_chat)
                print(f"✅ Переслано з {src_chat} у {dst_chat}")
            except Exception as e:
                print(f"❌ Помилка пересилки: {e}")


# ---------- Точка входу ----------
if __name__ == "__main__":
    init_db()
    print("Бот запущений! Керування через Telegram.")
    app.run()
