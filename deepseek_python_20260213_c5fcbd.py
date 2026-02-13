import json
import logging
from telegram import Update, InlineKeyboardButton, InlineKeyboardMarkup
from telegram.ext import Application, CommandHandler, MessageHandler, filters, ContextTypes

# ============ ТВОЙ ТОКЕН ============
BOT_TOKEN = "8388188711:AAEdBNOh96iJjo-L8tg9WygUm-McRpNO6Vs"

# ============ ССЫЛКА НА ТВОЙ МАГАЗИН ============
SHOP_URL = "https://ddexsterr.github.io/purple-market/"

# ============ АДМИНЫ ============
ADMINS = ['dex_s_ter', 'AR1TIG']

# ============ ХРАНИЛИЩЕ ДАННЫХ ============
products = [
    {
        "id": 1,
        "name": "NIKE AIR FORCE 1",
        "category": "КРОССОВКИ",
        "image": "",
        "variations": [
            {"color": "БЕЛЫЙ", "sizes": {"40": 2, "41": 3, "42": 1, "43": 0, "44": 2}},
            {"color": "ЧЕРНЫЙ", "sizes": {"40": 1, "41": 2, "42": 2, "43": 1, "44": 0}}
        ],
        "prices": {"byn": 2200, "usd": 110}
    }
]

requests = []
active_users = set()

# ============ ЛОГИРОВАНИЕ ============
logging.basicConfig(
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    level=logging.INFO
)
logger = logging.getLogger(__name__)

# ============ КОМАНДА СТАРТ ============
async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    user = update.effective_user
    username = user.username or user.first_name
    
    active_users.add(username)
    
    keyboard = [[
        InlineKeyboardButton("🛍️ ОТКРЫТЬ МАГАЗИН", web_app={"url": SHOP_URL})
    ]]
    reply_markup = InlineKeyboardMarkup(keyboard)
    
    await update.message.reply_text(
        f"🌟 Привет, {username}!\n\n"
        f"🟣 **PURPLE LABEL** - магазин вещей из Китая\n\n"
        f"👇 **Нажми кнопку чтобы открыть магазин:**",
        reply_markup=reply_markup,
        parse_mode='Markdown'
    )

# ============ АВТООТВЕТ ============
async def handle_message(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if update.message.text and update.message.text.startswith('/'):
        return
    
    keyboard = [[
        InlineKeyboardButton("🛍️ ОТКРЫТЬ МАГАЗИН", web_app={"url": SHOP_URL})
    ]]
    reply_markup = InlineKeyboardMarkup(keyboard)
    
    await update.message.reply_text(
        f"🟣 **PURPLE LABEL**\n\n"
        f"👇 **Нажми кнопку чтобы открыть магазин:**",
        reply_markup=reply_markup,
        parse_mode='Markdown'
    )

# ============ ОБРАБОТКА ЗАКАЗОВ ============
async def handle_web_app_data(update: Update, context: ContextTypes.DEFAULT_TYPE):
    global products, requests
    
    data = json.loads(update.effective_message.web_app_data.data)
    user = update.effective_user
    username = user.username or user.first_name
    
    if data.get('action') == 'get_data':
        await update.effective_message.reply_web_app_data(
            json.dumps({
                'type': 'products',
                'products': products
            })
        )
    
    elif data.get('action') == 'new_order':
        order = data['order']
        requests.append(order)
        
        for admin in ADMINS:
            try:
                await context.bot.send_message(
                    chat_id=f"@{admin}",
                    text=f"🛒 **НОВЫЙ ЗАКАЗ** от @{username}\n\n"
                         f"💰 Сумма: {order['total']} {order['currency']}",
                    parse_mode='Markdown'
                )
            except:
                pass

# ============ ЗАПУСК ============
def main():
    app = Application.builder().token(BOT_TOKEN).build()
    
    app.add_handler(CommandHandler("start", start))
    app.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND, handle_message))
    app.add_handler(MessageHandler(filters.StatusUpdate.WEB_APP_DATA, handle_web_app_data))
    
    print("✅ БОТ ЗАПУЩЕН!")
    app.run_polling()

if __name__ == "__main__":
    main()