
import os
import io
import logging
import PyPDF2
from telegram import Update
from telegram.ext import (
    ApplicationBuilder,
    CommandHandler,
    MessageHandler,
    ContextTypes,
    filters
)

logging.basicConfig(level=logging.INFO)

TOKEN = os.environ["BOT_TOKEN"]

async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text(
        "Merhaba! Ben PDF Asistanı.\n\n"
        "Bana bir PDF dosyası gönder. "
        "İçindeki metni senin için çıkarayım."
    )

async def pdf_handler(update: Update, context: ContextTypes.DEFAULT_TYPE):
    document = update.message.document

    if not document.file_name.lower().endswith(".pdf"):
        await update.message.reply_text("Lütfen PDF dosyası gönder.")
        return

    await update.message.reply_text("PDF inceleniyor...")

    try:
        file = await context.bot.get_file(document.file_id)
        pdf_bytes = await file.download_as_bytearray()

        reader = PyPDF2.PdfReader(io.BytesIO(pdf_bytes))
        text = "\n".join(
            page.extract_text() or "" for page in reader.pages
        )

        if not text.strip():
            await update.message.reply_text(
                "Bu PDF'den metin çıkaramadım. "
                "Dosya taranmış görüntülerden oluşuyor olabilir."
            )
            return

        for i in range(0, len(text), 3500):
            await update.message.reply_text(text[i:i+3500])

    except Exception:
        logging.exception("PDF işleme hatası")
        await update.message.reply_text("PDF işlenirken bir hata oluştu.")

async def main():
    app = ApplicationBuilder().token(TOKEN).build()
    app.add_handler(CommandHandler("start", start))
    app.add_handler(MessageHandler(filters.Document.ALL, pdf_handler))
    await app.run_polling()

if __name__ == "__main__":
    import asyncio
    asyncio.run(main())
