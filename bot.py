import asyncio
import uuid
from aiogram import Bot, Dispatcher, types
from aiogram.types import FSInputFile
from aiogram.filters import Command
from aiogram import exceptions
import os

# ====== تنظیمات ======
BOT_TOKEN = os.getenv("BOT_TOKEN")  # توکن ربات
ADMIN_ID = int(os.getenv("ADMIN_ID"))  # آی‌دی ادمین

bot = Bot(token=BOT_TOKEN)
dp = Dispatcher()

# دیکشنری برای ذخیره فایل‌ها
files = {}

# ====== دستور /start ======
@dp.message(Command("start"))
async def cmd_start(message: types.Message):
    await message.answer("سلام! 👋\nفایل خودت رو بفرست (فقط ادمین می‌تونه آپلود کنه).")

# ====== دریافت فایل از ادمین ======
@dp.message()
async def handle_file(message: types.Message):
    # فقط ادمین می‌تونه فایل آپلود کنه
    if message.from_user.id != ADMIN_ID:
        return

    file = None

    if message.document:
        file = message.document
    elif message.photo:
        file = message.photo[-1]  # بزرگترین سایز عکس
    elif message.video:
        file = message.video
    elif message.animation:  # گیف
        file = message.animation
    else:
        await message.answer("نوع فایل پشتیبانی نمی‌شود.")
        return

    # تولید شناسه یکتا برای فایل
    file_id = str(uuid.uuid4())
    files[file_id] = file

    await message.answer(f"📎 فایل ذخیره شد.\nلینک موقت برای کاربران:\n/get_{file_id}")

# ====== ارسال فایل به کاربر ======
@dp.message()
async def send_file_to_user(message: types.Message):
    if message.text and message.text.startswith("/get_"):
        file_id = message.text.replace("/get_", "")
        if file_id not in files:
            await message.answer("❌ لینک منقضی شده یا اشتباه است.")
            return

        file = files[file_id]

        # ارسال بر اساس نوع فایل
        try:
            if file.mime_type.startswith("image/"):
                msg_file = await message.answer_photo(file.file_id)
            elif file.mime_type.startswith("video/"):
                msg_file = await message.answer_video(file.file_id)
            elif file.mime_type.startswith("application/") or file.mime_type.startswith("text/"):
                msg_file = await message.answer_document(file.file_id)
            elif file.mime_type.startswith("animation/"):
                msg_file = await message.answer_animation(file.file_id)
            else:
                await message.answer("نوع فایل پشتیبانی نمی‌شود.")
                return

            # پیام هشدار به کاربر
            msg_notice = await message.answer("⚠️ این فایل فقط برای 1 دقیقه در این چت در دسترس است و بعد از 1 دقیقه پاک خواهد شد.")

            # حذف پیام کاربر بعد از 1 دقیقه
            await asyncio.sleep(60)
            await bot.delete_message(chat_id=message.chat.id, message_id=msg_file.message_id)
            await bot.delete_message(chat_id=message.chat.id, message_id=msg_notice.message_id)

        except exceptions.TelegramAPIError as e:
            await message.answer(f"❌ خطا در ارسال فایل: {e}")

# ====== اجرای ربات ======
async def main():
    print("🤖 Bot is running...")
    await dp.start_polling(bot)

if __name__ == "__main__":
    import asyncio
    asyncio.run(main())
