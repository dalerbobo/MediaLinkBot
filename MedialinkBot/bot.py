import logging
import asyncio
import os

from aiogram import Bot, Dispatcher, types
from aiogram.filters import Command
from aiogram.types import InlineKeyboardMarkup, InlineKeyboardButton, FSInputFile
from aiogram.types import ReplyKeyboardMarkup, KeyboardButton
from aiogram.types import FSInputFile
import yt_dlp

TOKEN = "8797976234:AAHDjavlFDrLf7WfLAeZ9sUb5_qNpCTnvu4"

from aiohttp import ClientTimeout

bot = Bot(token=TOKEN, session=None)
dp = Dispatcher()
logging.getLogger("aiogram").setLevel(logging.CRITICAL)
logging.getLogger("yt_dlp").setLevel(logging.CRITICAL)
logging.basicConfig(level=logging.ERROR)

# ---------------- START ----------------


@dp.message(Command("start"))
async def start(message: types.Message):

    keyboard = InlineKeyboardMarkup(
        inline_keyboard=[
            [
                InlineKeyboardButton(text="🎧 MP3", callback_data="menu_mp3"),
                InlineKeyboardButton(text="🖼 Обложка HD", callback_data="menu_cover"),
            ],
            [
                InlineKeyboardButton(text="📚 Помощь", callback_data="menu_help"),
                InlineKeyboardButton(text="ℹ️ О боте", callback_data="menu_about"),
            ],
            [InlineKeyboardButton(text="🌐 Поддержка", callback_data="menu_support")],
        ]
    )

    text = (
        "🎵 <b>MediaLink Bot</b>\n\n"
        "Добро пожаловать 👋\n\n"
        "⚡ Скачать MP3 из YouTube\n"
        "🖼 Получить HD обложку видео\n"
        "📊 Информация о ролике\n\n"
        "━━━━━━━━━━━━━━━\n\n"
        "📥 Отправьте ссылку YouTube\n"
        "и выберите действие ниже."
    )

    await message.answer_photo(
        photo=FSInputFile("banner.jpg"),
        caption=text,
        reply_markup=keyboard,
        parse_mode="HTML",
    )

    @dp.callback_query(lambda c: c.data == "menu_mp3")
    async def mp3_menu(callback: types.CallbackQuery):
        await callback.message.answer(
            "🎧 MP3\n\n" "Отправь ссылку YouTube и выбери MP3 для загрузки аудио."
        )

    @dp.callback_query(lambda c: c.data == "menu_cover")
    async def cover_menu(callback: types.CallbackQuery):
        await callback.message.answer(
            "🖼 Обложка HD\n\n"
            "Отправь ссылку YouTube и выбери Обложку для получения HD изображения."
        )

    @dp.callback_query(lambda c: c.data == "menu_help")
    async def help_menu(callback: types.CallbackQuery):
        await callback.message.answer(
            "📚 Помощь\n\n"
            "1. Отправь ссылку YouTube\n"
            "2. Выбери MP3 или Обложку\n"
            "3. Получи результат"
        )


@dp.callback_query(lambda c: c.data == "menu_about")
async def about_menu(callback: types.CallbackQuery):

    await callback.message.answer(
        "ℹ️ MediaLink Bot\n\n"
        "Версия: 1.0\n"
        "Разработчик: Daler\n\n"
        "Поддержка загрузки MP3 и обложек."
    )


@dp.callback_query(lambda c: c.data == "menu_support")
async def support_menu(callback: types.CallbackQuery):

    await callback.message.answer(
        "🌐 Поддержка\n\n" "По вопросам работы бота обращайтесь к администратору."
    )


# ---------------- HANDLE LINKS ----------------


@dp.message()
async def handle_link(message: types.Message):

    url = message.text

    if not ("youtube.com" in url or "youtu.be" in url):
        return

    ydl_opts = {
        "quiet": True,
        "no_warnings": True,
    }

    with yt_dlp.YoutubeDL(ydl_opts) as ydl:
        info = ydl.extract_info(url, download=False)

    title = info.get("title", "Unknown")
    duration = info.get("duration", 0)
    views = info.get("view_count", 0)
    thumbnail = info.get("thumbnail")

    minutes = duration // 60
    seconds = duration % 60

    if "youtube.com" in url or "youtu.be" in url:
        keyboard = InlineKeyboardMarkup(
            inline_keyboard=[
                [InlineKeyboardButton(text="🎧 MP3", callback_data=f"audio|{url}")],
                [InlineKeyboardButton(text="🖼 Превью", callback_data=f"thumb|{url}")],
            ]
        )

        caption = (
            f"🎬 {title}\n\n"
            f"👀 Просмотры: {views:,}\n"
            f"⏱ Длительность: {minutes}:{seconds:02d}\n\n"
            f"Выбери качество:"
        )

        await message.answer_photo(
            photo=thumbnail, caption=caption, reply_markup=keyboard
        )

    else:
        await message.answer("❌ Поддерживается только YouTube")


# ---------------- CALLBACKS ----------------


@dp.callback_query()
async def callbacks(callback: types.CallbackQuery):

    await callback.answer("⏳ Processing...")

    action, url = callback.data.split("|", 1)

    loading = await callback.message.answer("⏳ Downloading...")

    try:

        # ---------------- VIDEO ----------------

        if action.isdigit():

            if os.path.exists("video.mp4"):
                os.remove("video.mp4")

            quality = action

            ydl_opts = {
                "format": f"bestvideo[height<={quality}]+bestaudio/best[height<={quality}]",
                "outtmpl": "%(title)s.%(ext)s",
                "quiet": True,
                "no_warnings": True,
                "noplaylist": True,
                "continuedl": False,
                "nopart": True,
                "retries": 10,
                "fragment_retries": 10,
                "extractor_args": {"youtube": {"player_client": ["android"]}},
            }

            with yt_dlp.YoutubeDL(ydl_opts) as ydl:
                info = ydl.extract_info(url, download=True)
                filename = ydl.prepare_filename(info)

            await asyncio.sleep(2)

            if not os.path.exists(filename):
                await loading.delete()
                await callback.message.answer("❌ Видео не найдено")
                return

            print("VIDEO FILE:", filename)

            print("VIDEO FILE:", filename)
            print("FILE EXISTS:", os.path.exists(filename))
            print("FILE SIZE:", os.path.getsize(filename))

            print("VIDEO FILE:", filename)
            print("FILE EXISTS:", os.path.exists(filename))
            print("FILE SIZE MB:", round(os.path.getsize(filename) / 1024 / 1024, 2))

            print("FILE SIZE MB:", round(os.path.getsize(filename) / 1024 / 1024, 2))

            video = FSInputFile(filename)

            print("SENDING FILE...")
            await callback.message.answer_document(
                document=video, caption="🎬 Video downloaded"
            )
            print("FILE SENT")

            print("SENDING FILE...")

            await callback.message.answer_document(
                document=video, caption="🎬 Test document"
            )

            print("FILE SENT")

            await loading.delete()

            os.remove(filename)

        # ---------------- AUDIO ----------------

        elif action == "audio":

            if os.path.exists("audio.mp3"):
                os.remove("audio.mp3")

            ydl_opts = {
                "format": "bestaudio/best",
                "outtmpl": "%(title)s.%(ext)s",
                "quiet": True,
                "noplaylist": True,
                "retries": 10,
                "extractor_args": {"youtube": {"player_client": ["android"]}},
                "postprocessors": [
                    {
                        "key": "FFmpegExtractAudio",
                        "preferredcodec": "mp3",
                        "preferredquality": "192",
                    }
                ],
            }

            with yt_dlp.YoutubeDL(ydl_opts) as ydl:
                info = ydl.extract_info(url, download=True)

            title = info["title"]

            audio_file = None

            for f in os.listdir():
                if f.endswith(".mp3"):
                    audio_file = f
                    break

            print("TITLE:", title)

            for f in os.listdir():
                print("FILE:", f)

            await asyncio.sleep(2)

            if audio_file is None:
                await loading.delete()
                await callback.message.answer("❌ Аудио не найдено")
                return
            audio = FSInputFile(audio_file)

            await bot.send_audio(
                chat_id=callback.message.chat.id,
                audio=audio,
                caption="🎧 Audio downloaded",
            )

            await loading.delete()

            os.remove(audio_file)

    except Exception as e:

        print(e)

        await loading.delete()

        await callback.message.answer("❌ Ошибка загрузки.\nПопробуй другое видео.")


# ---------------- MAIN ----------------


async def main():

    print("BOT STARTED")

    await dp.start_polling(bot)


if __name__ == "__main__":
    asyncio.run(main())
