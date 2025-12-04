import os
import logging
import random
from telegram import Update, InlineKeyboardButton, InlineKeyboardMarkup
from telegram.ext import (
    Application, CommandHandler, MessageHandler,
    filters, ContextTypes, ConversationHandler, CallbackQueryHandler
)

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# In-memory storage (simple)
cargo_requests = []

TARIFFS = {
    'economy': {'name': 'Эконом', 'pickup': 300, 'city_km': 25, 'outcity_km': 35, 'driver_help': 250, 'loader': 0, 'description': '• Подача: 300₽\n• 25₽/км в городе\n• 35₽/км за городом\n• Помощь водителя: 250₽'},
    'standard': {'name': 'Стандарт', 'pickup': 350, 'city_km': 30, 'outcity_km': 40, 'driver_help': 300, 'loader': 500, 'description': '• Подача: 350₽\n• 30₽/км в городе\n• 40₽/км за городом\n• Помощь водителя: 300₽\n• Грузчики: 500₽/точка'},
    'comfort': {'name': 'Комфорт', 'pickup': 400, 'city_km': 35, 'outcity_km': 45, 'driver_help': 350, 'loader': 700, 'priority': True, 'description': '• Подача: 400₽\n• 35₽/км в городе\n• 45₽/км за городом\n• Помощь водителя: 350₽\n• Грузчики: 700₽/точка\n• Приоритетная подача'}
}

TIME_WINDOWS = ["09:00 - 11:00", "11:00 - 13:00", "13:00 - 15:00", "15:00 - 17:00", "17:00 - 19:00"]

# Conversation states
CARGO_FROM, CARGO_TO, CARGO_TYPE, CARGO_CONTACT, CARGO_SERVICES, CARGO_TIME, CARGO_CALCULATE = range(7)

def calculate_distance_api(from_addr, to_addr):
    # placeholder, replace with real API if needed
    return random.randint(5, 150)

def get_services_text(services):
    text = []
    if services.get('driver_help'):
        text.append("Помощь водителя")
    if services.get('loaders') and services.get('loader_points', 0) > 0:
        text.append(f"Грузчики ({services.get('loader_points')} точка{'а' if services.get('loader_points') > 1 else ''})")
    return ", ".join(text) if text else "Без дополнительных услуг"

async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    keyboard = [
        [InlineKeyboardButton("🚚 Я перевозчик", callback_data='role_carrier')],
        [InlineKeyboardButton("📦 Я грузовладелец", callback_data='role_cargo')]
    ]
    if update.callback_query:
        await update.callback_query.answer()
        await update.callback_query.edit_message_text(
            "👋 Добро пожаловать в сервис грузоперевозок!\nВыберите свою роль:",
            reply_markup=InlineKeyboardMarkup(keyboard)
        )
    else:
        await update.message.reply_text(
            "👋 Добро пожаловать в сервис грузоперевозок!\nВыберите свою роль:",
            reply_markup=InlineKeyboardMarkup(keyboard)
        )

# For brevity and safety we implement minimal handlers: role menus and /start
async def role_carrier_menu(update: Update, context: ContextTypes.DEFAULT_TYPE):
    query = update.callback_query
    await query.answer()
    keyboard = [
        [InlineKeyboardButton("📋 Посмотреть заявки", callback_data='view_available')],
        [InlineKeyboardButton("🏠 Главное меню", callback_data='back_to_main')]
    ]
    await query.edit_message_text(
        "🚚 *Меню перевозчика*\n\nЗдесь вы можете посмотреть доступные заявки и принять их.",
        parse_mode='Markdown',
        reply_markup=InlineKeyboardMarkup(keyboard)
    )

async def cargo_menu(update: Update, context: ContextTypes.DEFAULT_TYPE):
    query = update.callback_query
    await query.answer()
    keyboard = [
        [InlineKeyboardButton("📝 Оставить груз", callback_data='leave_cargo')],
        [InlineKeyboardButton("📋 Мои заявки", callback_data='my_cargo_requests')],
        [InlineKeyboardButton("◀️ Назад", callback_data='back_to_main')]
    ]
    await query.edit_message_text(
        "📦 *Меню грузовладельца*\n\nЗдесь вы можете оставить заявку на перевозку груза",
        parse_mode='Markdown',
        reply_markup=InlineKeyboardMarkup(keyboard)
    )

def build_application(token: str):
    app = Application.builder().token(token).build()
    app.add_handler(CommandHandler("start", start))
    app.add_handler(CallbackQueryHandler(role_carrier_menu, pattern='^role_carrier$'))
    app.add_handler(CallbackQueryHandler(cargo_menu, pattern='^role_cargo$'))
    return app
