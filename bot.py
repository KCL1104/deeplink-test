"""
Telegram Bot - 交易所 Deep Link 快捷開啟
支援 OKX、Binance、Bybit 永續合約介面

使用方式：
1. pip install python-telegram-bot --break-system-packages
2. 設定環境變數 TELEGRAM_BOT_TOKEN
3. 設定 BRIDGE_PAGE_URL 為你部署的橋接頁面網址
4. python bot.py
"""

import os
import logging
from dotenv import load_dotenv
from telegram import Update, InlineKeyboardButton, InlineKeyboardMarkup
from telegram.ext import Application, CommandHandler, CallbackQueryHandler, ContextTypes

# 載入 .env 檔案
load_dotenv()

# ============================================
# 配置
# ============================================
BOT_TOKEN = os.getenv("TELEGRAM_BOT_TOKEN")
BRIDGE_PAGE_URL = os.getenv("BRIDGE_PAGE_URL")

# 支援的交易所
EXCHANGES = {
    "okx": {"name": "OKX", "emoji": "🟢"},
    "binance": {"name": "Binance", "emoji": "🟡"},
    "bybit": {"name": "Bybit", "emoji": "🟠"},
}

# 熱門交易對
POPULAR_PAIRS = [
    "BTC-USDT-SWAP",
    "ETH-USDT-SWAP",
    "SOL-USDT-SWAP",
    "DOGE-USDT-SWAP",
    "XRP-USDT-SWAP",
]

# 日誌設定
logging.basicConfig(
    format="%(asctime)s - %(name)s - %(levelname)s - %(message)s",
    level=logging.INFO
)
logger = logging.getLogger(__name__)


# ============================================
# 工具函數
# ============================================
def build_bridge_url(exchange: str, pair: str) -> str:
    """建構橋接頁面 URL"""
    return f"{BRIDGE_PAGE_URL}?exchange={exchange}&pair={pair}"


def create_trade_keyboard(exchange: str = "okx") -> InlineKeyboardMarkup:
    """建立交易對選擇鍵盤"""
    keyboard = []
    
    # 熱門交易對（每行 2 個）
    row = []
    for pair in POPULAR_PAIRS:
        coin = pair.split("-")[0]
        url = build_bridge_url(exchange, pair)
        row.append(InlineKeyboardButton(f"📈 {coin}", url=url))
        if len(row) == 2:
            keyboard.append(row)
            row = []
    if row:
        keyboard.append(row)
    
    # 切換交易所
    exchange_buttons = []
    for ex_id, ex_info in EXCHANGES.items():
        if ex_id != exchange:
            exchange_buttons.append(
                InlineKeyboardButton(
                    f"{ex_info['emoji']} 切換 {ex_info['name']}",
                    callback_data=f"switch_{ex_id}"
                )
            )
    keyboard.append(exchange_buttons)
    
    return InlineKeyboardMarkup(keyboard)


def create_custom_pair_keyboard(exchange: str, pair: str) -> InlineKeyboardMarkup:
    """建立自定義交易對的開啟按鈕"""
    url = build_bridge_url(exchange, pair)
    keyboard = [
        [InlineKeyboardButton(f"🚀 開啟 {pair}", url=url)],
        [InlineKeyboardButton("🌐 使用網頁版", url=f"{url}&mode=web")],
        [InlineKeyboardButton("📋 選擇其他交易對", callback_data=f"menu_{exchange}")]
    ]
    return InlineKeyboardMarkup(keyboard)


# ============================================
# 命令處理
# ============================================
async def start(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    """處理 /start 命令"""
    welcome_text = """
🎯 **交易快捷開啟 Bot**

快速開啟交易所 App 的永續合約介面！

**使用方式：**
• `/trade` - 選擇熱門交易對
• `/trade BTC` - 開啟 BTC 永續合約
• `/okx ETH` - 用 OKX 開啟 ETH 合約
• `/binance SOL` - 用 Binance 開啟 SOL 合約
• `/bybit DOGE` - 用 Bybit 開啟 DOGE 合約

**支援交易所：**
🟢 OKX | 🟡 Binance | 🟠 Bybit

點擊下方按鈕開始交易 👇
"""
    await update.message.reply_text(
        welcome_text,
        parse_mode="Markdown",
        reply_markup=create_trade_keyboard("okx")
    )


async def trade(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    """處理 /trade 命令"""
    exchange = "okx"  # 預設交易所
    
    if context.args:
        # 解析參數，例如 /trade BTC 或 /trade okx BTC
        args = [arg.upper() for arg in context.args]
        
        # 檢查第一個參數是否為交易所
        if args[0].lower() in EXCHANGES:
            exchange = args[0].lower()
            args = args[1:]
        
        if args:
            # 有指定幣種
            coin = args[0].replace("-USDT-SWAP", "").replace("-USDT", "")
            pair = f"{coin}-USDT-SWAP"
            
            await update.message.reply_text(
                f"📊 **{EXCHANGES[exchange]['name']} - {pair}**\n\n"
                f"點擊下方按鈕開啟交易介面：",
                parse_mode="Markdown",
                reply_markup=create_custom_pair_keyboard(exchange, pair)
            )
            return
    
    # 顯示選擇菜單
    await update.message.reply_text(
        f"📊 **{EXCHANGES[exchange]['name']} 永續合約**\n\n"
        f"選擇要交易的幣種：",
        parse_mode="Markdown",
        reply_markup=create_trade_keyboard(exchange)
    )


async def exchange_command(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    """處理交易所特定命令 (/okx, /binance, /bybit)"""
    # 從命令名稱取得交易所
    command = update.message.text.split()[0].replace("/", "").lower()
    exchange = command if command in EXCHANGES else "okx"
    
    if context.args:
        coin = context.args[0].upper().replace("-USDT-SWAP", "").replace("-USDT", "")
        pair = f"{coin}-USDT-SWAP"
        
        await update.message.reply_text(
            f"{EXCHANGES[exchange]['emoji']} **{EXCHANGES[exchange]['name']} - {pair}**\n\n"
            f"點擊下方按鈕開啟交易介面：",
            parse_mode="Markdown",
            reply_markup=create_custom_pair_keyboard(exchange, pair)
        )
    else:
        await update.message.reply_text(
            f"{EXCHANGES[exchange]['emoji']} **{EXCHANGES[exchange]['name']} 永續合約**\n\n"
            f"選擇要交易的幣種：",
            parse_mode="Markdown",
            reply_markup=create_trade_keyboard(exchange)
        )


async def callback_handler(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    """處理 Inline Keyboard 回調"""
    query = update.callback_query
    await query.answer()
    
    data = query.data
    
    if data.startswith("switch_"):
        # 切換交易所
        exchange = data.replace("switch_", "")
        await query.edit_message_text(
            f"{EXCHANGES[exchange]['emoji']} **{EXCHANGES[exchange]['name']} 永續合約**\n\n"
            f"選擇要交易的幣種：",
            parse_mode="Markdown",
            reply_markup=create_trade_keyboard(exchange)
        )
    
    elif data.startswith("menu_"):
        # 返回菜單
        exchange = data.replace("menu_", "")
        await query.edit_message_text(
            f"{EXCHANGES[exchange]['emoji']} **{EXCHANGES[exchange]['name']} 永續合約**\n\n"
            f"選擇要交易的幣種：",
            parse_mode="Markdown",
            reply_markup=create_trade_keyboard(exchange)
        )


async def help_command(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    """處理 /help 命令"""
    help_text = """
📖 **使用說明**

**基本命令：**
• `/start` - 開始使用
• `/trade` - 選擇交易對
• `/trade BTC` - 直接開啟 BTC 合約
• `/help` - 顯示此說明

**交易所專用命令：**
• `/okx [幣種]` - 使用 OKX
• `/binance [幣種]` - 使用 Binance  
• `/bybit [幣種]` - 使用 Bybit

**範例：**
• `/trade` → 顯示熱門幣種選單
• `/okx ETH` → 開啟 OKX 的 ETH 永續合約
• `/binance SOL` → 開啟 Binance 的 SOL 永續合約

**注意事項：**
1. 需要先安裝對應的交易所 App
2. iOS 用戶需手動點擊按鈕開啟
3. 若 App 未開啟，可選擇網頁版
"""
    await update.message.reply_text(help_text, parse_mode="Markdown")


# ============================================
# 主程式
# ============================================
def main() -> None:
    """啟動 Bot"""
    # 建立 Application
    application = Application.builder().token(BOT_TOKEN).build()
    
    # 註冊命令處理器
    application.add_handler(CommandHandler("start", start))
    application.add_handler(CommandHandler("trade", trade))
    application.add_handler(CommandHandler("help", help_command))
    
    # 交易所專用命令
    for exchange in EXCHANGES.keys():
        application.add_handler(CommandHandler(exchange, exchange_command))
    
    # 回調處理器
    application.add_handler(CallbackQueryHandler(callback_handler))
    
    # 啟動
    logger.info("Bot 啟動中...")
    application.run_polling(allowed_updates=Update.ALL_TYPES)


if __name__ == "__main__":
    main()
