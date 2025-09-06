from aiogram import Dispatcher, types, Bot, F
from aiogram.filters.command import Command
import asyncio
from dotenv import load_dotenv
import os
from aiogram.fsm.state import StatesGroup, State
from aiogram.fsm.context import FSMContext
import sqlite3

load_dotenv()  
TOKEN = os.getenv("TOKEN")
ADMIN_ID = 7216274474

con = sqlite3.connect("kurslar.db")
cur = con.cursor()

def create_table():
    cur.execute("""
    CREATE TABLE IF NOT EXISTS kurs(
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        course_name TEXT,
        price TEXT,
        info TEXT,
        course_teacher TEXT
    )
    """)
    con.commit()

create_table()

class RegisterForm(StatesGroup):
    course_name = State()
    price = State()
    info = State()
    course_teacher = State()

bot = Bot(token=TOKEN)
dp = Dispatcher()

def main_keyboard(user_id):
    if user_id == ADMIN_ID:
        kbs = [
            [types.KeyboardButton(text="O'quv kurslari")],
            [types.KeyboardButton(text="Bizning avzalliklarimiz")],
            [types.KeyboardButton(text="Kurs qo'shish")]
        ]
    else:
        kbs = [
            [types.KeyboardButton(text="O'quv kurslari")],
            [types.KeyboardButton(text="Bizning avzalliklarimiz")]
        ]
    return types.ReplyKeyboardMarkup(keyboard=kbs, resize_keyboard=True)

@dp.message(Command("start"))
async def greeting(message: types.Message):
    await message.answer("Salom, hush kelibsiz!", reply_markup=main_keyboard(message.from_user.id))

@dp.message(F.text == "Bizning avzalliklarimiz")
async def about_us(message: types.Message):
    await message.answer("Bizning avzalliklarimiz:58742652365236526523652")

@dp.message(F.text == "Kurs qo'shish")
async def add_course(message: types.Message, state: FSMContext):
    if message.from_user.id != ADMIN_ID:
        await message.answer("Siz admin emasz")
        return
    await message.answer("Kurs nomini kiriting:")
    await state.set_state(RegisterForm.course_name)

@dp.message(RegisterForm.course_name)
async def name_course(message: types.Message, state: FSMContext):
    await state.update_data(course_name=message.text)
    await message.answer("Kurs narxini kiriting:")
    await state.set_state(RegisterForm.price)

@dp.message(RegisterForm.price)
async def course_price(message: types.Message, state: FSMContext):
    await state.update_data(price=message.text)
    await message.answer("Kurs haqida ma'lumot kiriting:")
    await state.set_state(RegisterForm.info)

@dp.message(RegisterForm.info)
async def info_course(message: types.Message, state: FSMContext):
    await state.update_data(info=message.text)
    await message.answer("Kurs o'qituvchisi kim?")
    await state.set_state(RegisterForm.course_teacher)

@dp.message(RegisterForm.course_teacher)
async def info_teacher(message: types.Message, state: FSMContext):
    await state.update_data(course_teacher=message.text)
    data = await state.get_data()

    course_name = data.get("course_name") 
    price = data.get("price") 
    info = data.get("info") 
    course_teacher = data.get("course_teacher")

    cur.execute("INSERT INTO kurs(course_name, price, info, course_teacher) VALUES (?, ?, ?, ?)",(course_name, price, info,course_teacher))
    con.commit()

    await message.answer(" Kurs qoshildi!", reply_markup=main_keyboard(message.from_user.id))
    await state.clear()

@dp.message(F.text == "O'quv kurslari")
async def show_courses(message: types.Message):
    res = cur.execute("SELECT course_name FROM kurs").fetchall()
    if not res:
        await message.answer("Hozircha kurslar mavjud emas.")
        return

    kb = [[types.KeyboardButton(text=row[0])] for row in res]
    kb.append([types.KeyboardButton(text="Orqaga")])

    await message.answer("Mavjud kurslar:", 
                         reply_markup=types.ReplyKeyboardMarkup(keyboard=kb, resize_keyboard=True))

@dp.message()
async def show_course_info(message: types.Message):
    if message.text == "Orqaga":
        await message.answer("Asosiy menyu:", reply_markup=main_keyboard(message.from_user.id))
        return

    course = cur.execute("SELECT * FROM kurs WHERE course_name = ?", (message.text,)).fetchone()
    if course:
        text = f"{course[1]}\nNarxi: {course[2]}\n{course[3]}\nOqituvchi: {course[4]}"
        await message.answer(text)

async def main():
    await dp.start_polling(bot)

if __name__ == "__main__":
    asyncio.run(main())
