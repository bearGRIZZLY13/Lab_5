import asyncio
import aiohttp
import logging
from aiogram import Bot, Dispatcher
from aiogram.filters import Command
from aiogram.types import Message

BOT_TOKEN = "8947638226:AAHodSoTp0UBecA6UgLVjXASoy1BbDka9tg"
API_URL = "https://api.exchangerate-api.com/v4/latest"

logging.basicConfig(level=logging.INFO)
bot = Bot(token=BOT_TOKEN)
dp = Dispatcher()


async def get_exchange_rate(from_currency: str, to_currency: str):
    """
    Получает курс валюты from_currency к to_currency
    Использует ExchangeRate-API (поддерживает 160+ валют, включая RUB)
    """
    url = f"{API_URL}/{from_currency}"

    try:
        async with aiohttp.ClientSession() as session:
            async with session.get(url, timeout=10) as response:
                if response.status == 200:
                    data = await response.json()
                    rates = data.get("rates", {})

                    if to_currency in rates:
                        rate = rates[to_currency]
                        return rate, None
                    else:
                        return None, f"Валюта {to_currency} не найдена. Доступно 160+ валют, включая USD, EUR, RUB, GBP, JPY, CNY"
                else:
                    return None, f"API вернул ошибку: {response.status}"
    except aiohttp.ClientError as e:
        return None, f"Ошибка сети: {e}"
    except Exception as e:
        return None, f"Ошибка: {e}"

# Команда /start запускает бота
@dp.message(Command("start"))
async def cmd_start(message: Message):
    """Приветственное сообщение со списком всех команд"""
    start_text = """
🤖 *Currency Converter Bot*

👋 Привет! Я помогу тебе конвертировать валюты в реальном времени.

━━━━━━━━━━━━━━━━━━━━━━
📋 *СПИСОК КОМАНД*
━━━━━━━━━━━━━━━━━━━━━━

*/start* — Показать это сообщение
*/help* — Подробная справка

*/exchange* — Конвертировать валюту
`Пример:` /exchange 100 USD to EUR

*/rates* — Текущие курсы валют к USD
*/currencies* — Список всех поддерживаемых валют

━━━━━━━━━━━━━━━━━━━━━━
💡 *БЫСТРЫЙ СТАРТ*
━━━━━━━━━━━━━━━━━━━━━━

`/exchange 100 USD to EUR`
`/exchange 5000 RUB to USD`
`150 EUR to GBP`

📊 *Поддерживаемые валюты:*
USD, EUR, RUB, GBP, JPY, CNY, CAD, CHF, AUD, INR, BRL и 150+ других
    """
    await message.answer(start_text, parse_mode="Markdown")

# Команда /help показывает возможности бота
@dp.message(Command("help"))
async def cmd_help(message: Message):
    """Подробная справка"""
    help_text = """
📚 *Подробная инструкция*

💱 *Команда /exchange*
Формат: `/exchange [сумма] [из] to [в]`
Пример: `/exchange 100 USD to EUR`

📊 *Команда /rates*
Показывает текущие курсы основных валют

📋 *Команда /currencies*
Список всех поддерживаемых валют

❓ *Частые ошибки:*
• Неверный формат → используй `/exchange 100 USD to EUR`
• Валюта не найдена → проверь код (USD, EUR, RUB)
• API недоступен → попробуй позже

💡 *Бонус:* Можно писать без команды, например `100 USD to EUR`
    """
    await message.answer(help_text, parse_mode="Markdown")

# Команда /exchange меняет валюту
@dp.message(Command("exchange"))
async def cmd_exchange(message: Message):
    """Конвертация валют: /exchange 100 USD to EUR"""
    parts = message.text.split()

    if len(parts) != 5 or parts[3].lower() != "to":
        await message.answer("❌ Ошибка! Используй: `/exchange 100 USD to EUR`", parse_mode="Markdown")
        return

    _, amount_str, from_curr, _, to_curr = parts

    try:
        amount = float(amount_str)
        if amount <= 0:
            await message.answer("❌ Сумма должна быть больше нуля!")
            return
    except ValueError:
        await message.answer("❌ Ошибка! Сумма должна быть числом.", parse_mode="Markdown")
        return

    await bot.send_chat_action(message.chat.id, "typing")

    rate, error = await get_exchange_rate(from_curr.upper(), to_curr.upper())

    if error:
        await message.answer(f"❌ {error}")
    else:
        result = amount * rate
        await message.answer(
            f"✅ *{amount:.2f} {from_curr.upper()}* = **{result:.2f} {to_curr.upper()}**\n\n"
            f"📊 Курс: 1 {from_curr.upper()} = {rate:.4f} {to_curr.upper()}",
            parse_mode="Markdown"
        )

# Команда /rates — показывает курсы популярных валют
@dp.message(Command("rates"))
async def cmd_rates(message: Message):
    """Показывает курсы популярных валют к USD"""
    await bot.send_chat_action(message.chat.id, "typing")

    popular_currencies = ["EUR", "GBP", "RUB", "JPY", "CNY", "CAD", "CHF", "AUD"]
    result_text = "💰 *Курсы валют относительно USD:*\n\n"

    for currency in popular_currencies:
        rate, error = await get_exchange_rate("USD", currency)
        if not error:
            result_text += f"• 1 USD = {rate:.4f} {currency}\n"
        else:
            result_text += f"• 1 USD = ❌ {currency} (ошибка)\n"

    result_text += "\n📅 *Данные от ExchangeRate-API*"
    await message.answer(result_text, parse_mode="Markdown")

# Команда /currencies — показывает список поддерживаемых валют
@dp.message(Command("currencies"))
async def cmd_currencies(message: Message):
    """Показывает список поддерживаемых валют"""
    currencies_text = """
📋 *Поддерживаемые валюты (более 160):*

**Основные:**
• USD - Доллар США
• EUR - Евро
• RUB - Российский рубль
• GBP - Фунт стерлингов
• JPY - Японская йена

**Другие популярные:**
• CNY - Китайский юань
• CAD - Канадский доллар
• CHF - Швейцарский франк
• AUD - Австралийский доллар
• INR - Индийская рупия
• BRL - Бразильский реал
• ZAR - Южноафриканский ранд

💡 *Совет:* Вводи коды валют заглавными буквами (USD, EUR, RUB)
    """
    await message.answer(currencies_text, parse_mode="Markdown")

# Взаимодействие бота с обычными сообщениями
@dp.message()
async def handle_text(message: Message):
    """Обработка простого текста: 100 USD to EUR (без команды /exchange)"""
    text = message.text.strip()
    parts = text.split()

    if len(parts) == 4 and parts[2].lower() == "to":
        amount_str, from_curr, _, to_curr = parts[0], parts[1], parts[2], parts[3]

        try:
            amount = float(amount_str)
            if amount <= 0:
                await message.answer("❌ Сумма должна быть больше нуля!")
                return
        except ValueError:
            await message.answer("❌ Сумма должна быть числом! Например: `100 USD to EUR`", parse_mode="Markdown")
            return

        await bot.send_chat_action(message.chat.id, "typing")
        rate, error = await get_exchange_rate(from_curr.upper(), to_curr.upper())

        if error:
            await message.answer(f"❌ {error}")
        else:
            result = amount * rate
            await message.answer(
                f"✅ *{amount:.2f} {from_curr.upper()}* = **{result:.2f} {to_curr.upper()}**\n\n"
                f"📊 Курс: 1 {from_curr.upper()} = {rate:.4f} {to_curr.upper()}",
                parse_mode="Markdown"
            )
        return

    # Вариант 2: "100 USD in EUR" (альтернативный формат)
    if len(parts) == 4 and parts[2].lower() == "in":
        amount_str, from_curr, _, to_curr = parts[0], parts[1], parts[2], parts[3]

        try:
            amount = float(amount_str)
        except ValueError:
            await message.answer("❌ Сумма должна быть числом!")
            return

        await bot.send_chat_action(message.chat.id, "typing")
        rate, error = await get_exchange_rate(from_curr.upper(), to_curr.upper())

        if error:
            await message.answer(f"❌ {error}")
        else:
            result = amount * rate
            await message.answer(f"✅ {amount} {from_curr.upper()} = {result:.2f} {to_curr.upper()}")
        return

    # Если ничего не подошло — показываем подсказку
    await message.answer(
        "🤖 *Я бот для конвертации валют!*\n\n"
        "📌 *Попробуй один из этих форматов:*\n"
        "• `/exchange 100 USD to EUR`\n"
        "• `100 USD to EUR`\n"
        "• `100 USD in EUR`\n\n"
        "📚 `/help` — показать все команды",
        parse_mode="Markdown"
    )
async def main():
    print("🚀 Бот запущен и готов к работе...")
    await bot.delete_webhook(drop_pending_updates=True)
    await dp.start_polling(bot)


if __name__ == "__main__":
    asyncio.run(main())