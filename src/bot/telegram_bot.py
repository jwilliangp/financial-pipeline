from loguru import logger
from telegram import Update
from telegram.ext import ApplicationBuilder, CommandHandler, ContextTypes

from src.config import TELEGRAM_TOKEN, get_engine
from src.database.watchlist import get_watchlist_with_names, add_ticker, remove_ticker
from src.reporting.telegram_report import format_summary

engine = get_engine()


async def cmd_start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text(
        "📊 Financial Pipeline Bot\n\n"
        "Comandos:\n"
        "  /list — ver ativos monitorados\n"
        "  /add PETR4 — adicionar ativo\n"
        "  /remove PETR4 — remover ativo\n"
        "  /report — gerar relatório agora\n"
        "  /help — ver comandos"
    )


async def cmd_list(update: Update, context: ContextTypes.DEFAULT_TYPE):
    watchlist = get_watchlist_with_names(engine)
    if not watchlist:
        await update.message.reply_text("Watchlist vazia. Use /add TICKER pra adicionar.")
        return

    msg = f"📋 Watchlist ({len(watchlist)} ativos)\n\n"
    for item in watchlist:
        msg += f"  • {item['ticker']} — {item['nome']}\n"
    msg += "\nUse /add TICKER ou /remove TICKER"
    await update.message.reply_text(msg)


async def cmd_add(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if not context.args:
        await update.message.reply_text("Uso: /add PETR4")
        return

    ticker = context.args[0]
    await update.message.reply_text(f"🔍 Validando {ticker.upper()}...")

    if add_ticker(engine, ticker):
        await update.message.reply_text(f"✅ {ticker.upper()} adicionado!")
    else:
        await update.message.reply_text(f"❌ {ticker.upper()} não encontrado na B3.")


async def cmd_remove(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if not context.args:
        await update.message.reply_text("Uso: /remove PETR4")
        return

    ticker = context.args[0]
    if remove_ticker(engine, ticker):
        await update.message.reply_text(f"✅ {ticker.upper()} removido da watchlist.")
    else:
        await update.message.reply_text(f"❌ {ticker.upper()} não estava na watchlist.")


async def cmd_report(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text("⏳ Gerando relatório...")
    try:
        summary = format_summary(engine)
        await update.message.reply_text(f"📊 Relatório atual\n\n{summary}")
    except Exception as e:
        await update.message.reply_text(f"❌ Erro: {e}")


async def cmd_help(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await cmd_start(update, context)


def main():
    if not TELEGRAM_TOKEN:
        logger.error("TELEGRAM_TOKEN não configurado")
        return

    app = ApplicationBuilder().token(TELEGRAM_TOKEN).build()
    app.add_handler(CommandHandler("start", cmd_start))
    app.add_handler(CommandHandler("list", cmd_list))
    app.add_handler(CommandHandler("add", cmd_add))
    app.add_handler(CommandHandler("remove", cmd_remove))
    app.add_handler(CommandHandler("report", cmd_report))
    app.add_handler(CommandHandler("help", cmd_help))

    logger.info("Bot iniciado!")
    app.run_polling()


if __name__ == "__main__":
    main()
