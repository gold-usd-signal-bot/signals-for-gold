import datetime
from telegram import Update, ParseMode
from telegram.ext import Updater, CommandHandler, CallbackContext
from config import TELEGRAM_TOKEN, YOUR_CHAT_ID
from data_fetcher import fetch_gold_data
from strategy import generate_signal

def start(update: Update, context: CallbackContext):
    update.message.reply_text(
        "🏆 Gold Trading Bot Activated\n\n"
        "/signal - Get today's trade signal\n"
        "/analysis - Detailed technical report (coming soon)"
    )

def send_daily_signal(context: CallbackContext):
    data = fetch_gold_data()
    signal = generate_signal(data)

    if signal['signal'] == "HOLD":
        message = "🟨 No Trade Today: Market conditions not optimal"
    else:
        trend_text = 'Bullish 🟢' if data['MA50'] > data['MA200'] else 'Bearish 🔴'
        rsi_trend = '(Bullish)' if data['RSI'] > 50 else '(Bearish)'
        macd_trend = 'Bullish Crossover' if data['MACD'] > data['Signal'] else 'Bearish Crossover'

        message = (
            f"⚡️ *GOLD/USD SIGNAL* ⚡️\n\n"
            f"*Action*: {signal['signal']} LIMIT\n"
            f"*Entry*: ${signal['entry']:.2f}\n"
            f"*Stop Loss*: ${signal['stop_loss']:.2f}\n"
            f"*Take Profit*: ${signal['take_profit']:.2f}\n"
            f"*Risk/Reward*: 1:2\n\n"
            f"📊 *Market Conditions*\n"
            f"- Trend: {trend_text}\n"
            f"- RSI(14): {data['RSI']:.2f} {rsi_trend}\n"
            f"- MACD: {macd_trend}\n"
            f"- Volatility (ATR): {data['ATR']:.2f}"
        )

    context.bot.send_message(chat_id=context.job.context, text=message, parse_mode=ParseMode.MARKDOWN)

def signal_command(update: Update, context: CallbackContext):
    data = fetch_gold_data()
    signal = generate_signal(data)

    if signal['signal'] == "HOLD":
        update.message.reply_text("🟨 No Trade Today: Market conditions not optimal")
    else:
        trend_text = 'Bullish 🟢' if data['MA50'] > data['MA200'] else 'Bearish 🔴'
        rsi_trend = '(Bullish)' if data['RSI'] > 50 else '(Bearish)'
        macd_trend = 'Bullish Crossover' if data['MACD'] > data['Signal'] else 'Bearish Crossover'

        message = (
            f"⚡️ *GOLD/USD SIGNAL* ⚡️\n\n"
            f"*Action*: {signal['signal']} LIMIT\n"
            f"*Entry*: ${signal['entry']:.2f}\n"
            f"*Stop Loss*: ${signal['stop_loss']:.2f}\n"
            f"*Take Profit*: ${signal['take_profit']:.2f}\n"
            f"*Risk/Reward*: 1:2\n\n"
            f"📊 *Market Conditions*\n"
            f"- Trend: {trend_text}\n"
            f"- RSI(14): {data['RSI']:.2f} {rsi_trend}\n"
            f"- MACD: {macd_trend}\n"
            f"- Volatility (ATR): {data['ATR']:.2f}"
        )
        update.message.reply_text(message, parse_mode=ParseMode.MARKDOWN)

def main():
    updater = Updater(TELEGRAM_TOKEN)
    dp = updater.dispatcher

    dp.add_handler(CommandHandler("start", start))
    dp.add_handler(CommandHandler("signal", signal_command))

    job_queue = updater.job_queue
    job_queue.run_daily(
        send_daily_signal,
        time=datetime.time(8, 0, 0),
        days=(0, 1, 2, 3, 4, 5, 6),
        context=YOUR_CHAT_ID
    )

    updater.start_polling()
    updater.idle()

if __name__ == "__main__":
    main()