import asyncio
import os
from aiogram import Bot, Dispatcher
from aiogram.client.default import DefaultBotProperties
from aiogram.enums import ParseMode
from aiogram.filters import CommandStart
from aiogram.types import Message, FSInputFile
from dotenv import load_dotenv

# بارگذاری تنظیمات از فایل .env
load_dotenv()
BOT_TOKEN = os.getenv("BOT_TOKEN")
ADMIN_ID = os.getenv("ADMIN_ID")

# ساخت نمونه Bot و Dispatcher
bot = Bot(token=BOT_TOKEN, default=DefaultBotProperties(parse_mode=ParseMode.HTML))
dp = Dispatcher()

# حافظه‌ی موقت برای فایل‌ها
uploaded_files = {}


# شروع ربات
@dp.message(CommandStart())
async def start_cmd(message: Message):
    await message.answer("سلام 👋\nمن یه ربات آپلودر هستم!\nفقط کافیه یه فایل برام بفرستی.")


# وقتی ادمین فایل ارسال کنه
@dp.message(lambda msg: msg.from_user.id == int(ADMIN_ID) and msg.document)
async def admin_upload(message: Message):
    file_id = message.document.file_id
    file_name = message.document.file_name
    file_link_id = str(len(uploaded_files) + 1)

    uploaded_files[file_link_id] = {
        "file_id": file_id,
        "file_name": file_name
    }

    await message.answer(
        f"✅ فایل ذخیره شد!\n"
        f"📎 لینک دریافت برای کاربران:\n"
        f"https://t.me/{(await bot.get_me()).username}?start={file_link_id}"
    )


# وقتی کاربر با لینک استارت وارد بشه
@dp.message(CommandStart(deep_link=True))
async def get_file(message: Message, command: CommandStart):
    file_link_id = command.args

    if file_link_id not in uploaded_files:
        await message.answer("❌ فایل مورد نظر پیدا نشد.")
        return

    file_data = uploaded_files[file_link_id]
    file = FSInputFile.from_file_id(file_data["file_id"])

    sent_message = await message.answer_document(
        document=file,
        caption=f"📦 {file_data['file_name']}\n\n⏳ این فایل بعد از ۱ دقیقه حذف می‌شود."
    )

    # صبر کن ۶۰ ثانیه
    await asyncio.sleep(60)

    try:
        # حذف پیام از چت کاربر
        await bot.delete_message(chat_id=message.chat.id, message_id=sent_message.message_id)
        # حذف پیام کاربر (استارت)
        await bot.delete_message(chat_id=message.chat.id, message_id=message.message_id)
    except Exception as e:
        print(f"⚠️ خطا در حذف پیام: {e}")

    # حذف فایل از حافظه
    del uploaded_files[file_link_id]


async def main():
    print("🤖 Bot is running...")
    await dp.start_polling(bot)

if __name__ == "__main__":
    asyncio.run(main())

msg_file = await message.answer_document(FSInputFile(files[file_id].file_path))
await asyncio.sleep(60)
await bot.delete_message(chat_id=message.chat.id, message_id=msg_file.message_id)

elif message.text and message.text.startswith("/get_"):
    file_id = message.text.replace("/get_", "")
    if file_id in files:
        # ارسال فایل به کاربر
        msg_file = await message.answer_document(FSInputFile(files[file_id].file_path))
        # پیام هشدار
        msg_notice = await message.answer("⚠️ این فایل فقط برای 1 دقیقه در این چت در دسترس است و بعد از 1 دقیقه پاک خواهد شد.")
        # حذف پیام کاربر بعد از 1 دقیقه
        await asyncio.sleep(60)
        await bot.delete_message(chat_id=message.chat.id, message_id=msg_file.message_id)
        await bot.delete_message(chat_id=message.chat.id, message_id=msg_notice.message_id)
    else:
        await message.answer("❌ لینک منقضی شده یا اشتباه است.")

