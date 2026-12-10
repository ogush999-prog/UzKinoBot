import asyncio
import os
import httpx
from aiogram import Bot, Dispatcher, types
from aiogram.filters import CommandStart
from dotenv import load_dotenv

load_dotenv()

BOT_TOKEN = os.getenv("BOT_TOKEN")
TMDB_API_KEY = os.getenv("TMDB_API_KEY")

bot = Bot(token=BOT_TOKEN)
dp = Dispatcher()

@dp.message(CommandStart())
async def start_handler(message: types.Message):
    await message.answer(
        "🎬 Salom! Men kino topib beruvchi botman.\n"
        "Qidirmoqchi bo‘lgan kino nomini yozing (masalan: Interstellar, Avatar, Titanik):"
    )

@dp.message()
async def search_movie(message: types.Message):
    query = message.text.strip()
    if not query:
        return

    wait_msg = await message.answer("🔍 Qidirilmoqda...")

    url = "https://api.themoviedb.org/3/search/movie"
    params = {
        "api_key": TMDB_API_KEY,
        "query": query,
        "language": "ru-RU"
    }

    try:
        async with httpx.AsyncClient(timeout=15) as client:
            response = await client.get(url, params=params)
            data = response.json()

        results = data.get("results", [])
        if not results:
            await wait_msg.edit_text("😔 Afsuski, bu nom bilan kino topilmadi. Boshqa nom yozib ko‘ring.")
            return

        movie = results[0]
        title = movie.get("title", "Noma'lum")
        release_date = movie.get("release_date", "Noma'lum")
        rating = movie.get("vote_average", 0)
        overview = movie.get("overview") or "Tavsif mavjud emas."
        poster_path = movie.get("poster_path")

        caption = (
            f"🎬 <b>{title}</b>\n"
            f"📅 Yili: {release_date}\n"
            f"⭐ Reyting: {rating:.1f}/10\n\n"
            f"📝 <b>Qisqacha:</b>\n{overview[:700]}"
        )

        await wait_msg.delete()

        if poster_path:
            poster_url = f"https://image.tmdb.org/t/p/w500{poster_path}"
            await message.answer_photo(
                photo=poster_url,
                caption=caption,
                parse_mode="HTML"
            )
        else:
            await message.answer(caption, parse_mode="HTML")

    except Exception as e:
        await wait_msg.edit_text(f"❌ Xatolik yuz berdi: {str(e)}")

async def main():
    await bot.delete_webhook(drop_pending_updates=True)
    await dp.start_polling(bot)

if __name__ == "__main__":
    asyncio.run(main())
