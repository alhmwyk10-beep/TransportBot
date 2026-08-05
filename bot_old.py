from telegram import Update, ReplyKeyboardMarkup
from telegram.ext import (
    Application,
    CommandHandler,
    MessageHandler,
    filters,
    ContextTypes
)

import database


TOKEN = "8706619260:AAFgCHnakiy0p6A31BOUPFDclMbCNIRskX8"


menu = [
    ["➕ إضافة نقلة جديدة"],
    ["📋 عرض النقلات"],
    ["💰 المحاسبة"]
]


async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):

    await update.message.reply_text(
        "🚛 نظام إدارة النقل\n\n"
        "أدخل اسم السائق:"
    )


async def handle_message(update: Update, context: ContextTypes.DEFAULT_TYPE):

    text = update.message.text

    # إذا لم يتم تسجيل السائق
    if "driver_id" not in context.user_data:

        database.add_driver(text)

        driver_id = database.get_driver(text)

        context.user_data["driver_id"] = driver_id

        keyboard = ReplyKeyboardMarkup(
            menu,
            resize_keyboard=True
        )

        await update.message.reply_text(
            f"مرحباً {text} ✅\nاختر العملية:",
            reply_markup=keyboard
        )

        return

    if text == "📋 عرض النقلات":

        driver_id = context.user_data.get("driver_id")

        trips = database.get_trips(driver_id)

        if not trips:
            await update.message.reply_text(
                "لا توجد نقلات مسجلة."
            )
            return

        message = "📋 النقلات المسجلة:\n\n"

        for trip in trips:

            message += (
                f"🚛 نقلة رقم: {trip[0]}\n"
                f"💵 السلفة: {trip[1]}$\n"
                f"📦 أجرة البضاعة: {trip[2]}$\n"
                f"🧾 مصاريف البضاعة: {trip[3]}$\n"
                f"⛽ الوقود: {trip[4]}$\n"
                f"💰 أجرة السائق: {trip[6]}$\n"
                "-------------------\n"
            )

        await update.message.reply_text(message)

        return
    # اختيار إضافة نقلة
    if text == "➕ إضافة نقلة جديدة":

        context.user_data["step"] = "advance"

        await update.message.reply_text(
            "أدخل مبلغ السلفة:"
        )

        return
    if text == "💰 المحاسبة":

        driver_id = context.user_data.get("driver_id")

        result = database.calculate_accounting(driver_id)

        message = (
            "💰 تقرير المحاسبة\n\n"
            f"📦 مجموع أجور البضاعة: {result['cargo']}$\n"
            f"💵 مجموع السلف: {result['advance']}$\n"
            f"📋 مجموع المستحق: {result['income']}$\n\n"
            f"🧾 مصاريف البضاعة: {result['expenses']}$\n"
            f"⛽ الوقود المحسوب: {result['fuel']}$\n"
            f"👤 أجرة السائق: {result['salary']}$\n\n"
            "--------------------\n"
            f"✅ الصافي النهائي: {result['net']}$"
        )

        await update.message.reply_text(message)

        return

    # مراحل إدخال النقلة

    step = context.user_data.get("step")


    if step == "advance":

        context.user_data["advance"] = float(text)

        context.user_data["step"] = "cargo_price"

        await update.message.reply_text(
            "أدخل أجرة البضاعة:"
        )


    elif step == "cargo_price":

        context.user_data["cargo_price"] = float(text)

        context.user_data["step"] = "cargo_expenses"

        await update.message.reply_text(
            "أدخل مصاريف البضاعة:"
        )


    elif step == "cargo_expenses":

        context.user_data["cargo_expenses"] = float(text)

        context.user_data["step"] = "fuel"

        await update.message.reply_text(
            "أدخل مصاريف الوقود:"
        )


    elif step == "fuel":

        context.user_data["fuel"] = float(text)

        context.user_data["step"] = "fuel_paid"

        await update.message.reply_text(
            "هل دفع السائق الوقود؟\nاكتب نعم أو لا"
        )


    elif step == "fuel_paid":

        context.user_data["fuel_paid"] = 1 if text == "نعم" else 0

        context.user_data["step"] = "driver_salary"

        await update.message.reply_text(
            "أدخل أجرة السائق:"
        )


    elif step == "driver_salary":

        context.user_data["driver_salary"] = float(text)


        database.add_trip(
            context.user_data["driver_id"],
            context.user_data["advance"],
            context.user_data["cargo_price"],
            context.user_data["cargo_expenses"],
            context.user_data["fuel"],
            context.user_data["fuel_paid"],
            context.user_data["driver_salary"]
        )


        context.user_data.pop("step")


        await update.message.reply_text(
            "✅ تم حفظ النقلة بنجاح\n\n"
            "يمكنك إضافة نقلة أخرى من القائمة."
        )


def main():

    database.create_tables()

    app = Application.builder().token(TOKEN).build()


    app.add_handler(
        CommandHandler("start", start)
    )


    app.add_handler(
        MessageHandler(
            filters.TEXT & ~filters.COMMAND,
            handle_message
        )
    )


    print("Bot is running...")

    app.run_polling()


if __name__ == "__main__":
    main()