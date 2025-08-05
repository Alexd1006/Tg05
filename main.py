import asyncio
import requests
from aiogram import Bot, Dispatcher, types
from aiogram.filters import Command
from aiogram.types import Message, ReplyKeyboardMarkup, KeyboardButton
from config import TOKEN, THE_CAT_API_KEY, THE_DOG_API_KEY

bot = Bot(token=TOKEN)
dp = Dispatcher()

# Клавиатура для выбора типа животного
animal_type_keyboard = ReplyKeyboardMarkup(
    keyboard=[
        [KeyboardButton(text="🐱 Кошки"), KeyboardButton(text="🐶 Собаки")]
    ],
    resize_keyboard=True
)


# Функция для перевода текста
def translate_text(text: str) -> str:
    if not text:
        return ""
    try:
        url = "https://api.mymemory.translated.net/get"
        params = {"q": text, "langpair": "en|ru"}
        response = requests.get(url, params=params)
        translation = response.json().get("responseData", {}).get("translatedText", text)
        return translation if translation else text
    except:
        return text


# Функции для работы с кошками
def get_cat_breeds():
    url = "https://api.thecatapi.com/v1/breeds"
    headers = {"x-api-key": THE_CAT_API_KEY}
    response = requests.get(url, headers=headers)
    return response.json()


def get_cat_image_by_breed(breed_id):
    url = f"https://api.thecatapi.com/v1/images/search?breed_ids={breed_id}"
    headers = {"x-api-key": THE_CAT_API_KEY}
    response = requests.get(url, headers=headers)
    data = response.json()
    return data[0]['url']


def get_cat_breed_info(breed_name):
    breeds = get_cat_breeds()
    for breed in breeds:
        if breed['name'].lower() == breed_name.lower():
            breed['description_ru'] = translate_text(breed.get('description', ''))
            breed['temperament_ru'] = translate_text(breed.get('temperament', ''))
            return breed
    return None


# Функции для работы с собаками
def get_dog_breeds():
    url = "https://api.thedogapi.com/v1/breeds"
    headers = {"x-api-key": THE_DOG_API_KEY}
    response = requests.get(url, headers=headers)
    return response.json()


def get_dog_image_by_breed(breed_id):
    url = f"https://api.thedogapi.com/v1/images/search?breed_ids={breed_id}"
    headers = {"x-api-key": THE_DOG_API_KEY}
    response = requests.get(url, headers=headers)
    data = response.json()
    return data[0]['url']


def get_dog_breed_info(breed_name):
    breeds = get_dog_breeds()
    for breed in breeds:
        if breed['name'].lower() == breed_name.lower():
            breed['description_ru'] = translate_text(breed.get('description', ''))
            breed['temperament_ru'] = translate_text(breed.get('temperament', ''))
            return breed
    return None


# Обработчики команд
@dp.message(Command("start"))
async def start_command(message: Message):
    await message.answer(
        "Привет! Выбери тип животного:",
        reply_markup=animal_type_keyboard
    )


@dp.message(Command("breeds"))
async def list_breeds_command(message: Message):
    await message.answer("Пожалуйста, сначала выберите тип животного (кошки или собаки).")


@dp.message(lambda message: message.text in ["🐱 Кошки", "🐶 Собаки"])
async def handle_animal_type(message: Message):
    animal_type = "cats" if message.text == "🐱 Кошки" else "dogs"
    breeds = get_cat_breeds() if animal_type == "cats" else get_dog_breeds()
    breeds_list = "\n".join([breed['name'] for breed in breeds])

    await message.answer(
        f"Список доступных пород {'кошек' if animal_type == 'cats' else 'собак'}:\n\n{breeds_list}",
        reply_markup=animal_type_keyboard
    )


@dp.message()
async def send_animal_info(message: Message):
    # Проверяем, есть ли активный выбор типа животного
    if message.text in ["🐱 Кошки", "🐶 Собаки"]:
        return

    # Пробуем найти породу среди кошек
    cat_info = get_cat_breed_info(message.text)
    if cat_info:
        image_url = get_cat_image_by_breed(cat_info['id'])
        info = format_animal_info(cat_info, "кошка")
        await message.answer_photo(photo=image_url, caption=info, reply_markup=animal_type_keyboard)
        return

    # Пробуем найти породу среди собак
    dog_info = get_dog_breed_info(message.text)
    if dog_info:
        image_url = get_dog_image_by_breed(dog_info['id'])
        info = format_animal_info(dog_info, "собака")
        await message.answer_photo(photo=image_url, caption=info, reply_markup=animal_type_keyboard)
        return

    await message.answer(
        "Порода не найдена. Попробуйте еще раз или выберите тип животного:",
        reply_markup=animal_type_keyboard
    )


def format_animal_info(animal_info, animal_type):
    return (
        f"🐱 Порода: {animal_info['name']}\n"
        f"🌍 Происхождение: {animal_info.get('origin', 'Неизвестно')}\n"
        f"📖 Описание: {animal_info.get('description_ru', animal_info.get('description', 'Нет описания'))}\n"
        f"❤️ Характер: {animal_info.get('temperament_ru', animal_info.get('temperament', 'Нет информации'))}\n"
        f"⏳ Продолжительность жизни: {animal_info.get('life_span', 'Неизвестно')} лет\n"
        f"Тип: {animal_type}"
    )


async def main():
    await dp.start_polling(bot)


if __name__ == '__main__':
    asyncio.run(main())