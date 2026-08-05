import arabic_reshaper
from bidi.algorithm import get_display

from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import ParagraphStyle
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont

from telegram import Update, ReplyKeyboardMarkup
from telegram.ext import (
    Application,
    CommandHandler,
    MessageHandler,
    filters,
    ContextTypes
)

import database
import datetime


TOKEN = "8706619260:AAFgCHnakiy0p6A31BOUPFDclMbCNIRskX8"


driver_menu = [
    ["➕ إضافة نقلة"],
    ["➕ إضافة مصروف"],
    ["📋 عرض النقلات"],
    ["💰 المحاسبة"],
    ["📊 حسابي"],
    ["👤 بياناتي"]
]


admin_menu = [
    ["👥 إضافة سائق"],
    ["👥 قائمة السائقين"],
    ["✏️ تعديل سائق"],
    ["🗑️ حذف سائق"],
    ["🚛 جميع النقلات"],
    ["💰 محاسبة السائقين"],
    ["📄 كشف حساب PDF"],
    ["👤 بياناتي"]
]


# =========================
# PDF كشف الحساب
# =========================
def create_driver_pdf(data):

    from reportlab.platypus import (
        SimpleDocTemplate,
        Paragraph,
        Spacer,
        Table,
        TableStyle
    )

    from reportlab.lib import colors
    from reportlab.lib.styles import getSampleStyleSheet
    from reportlab.pdfbase import pdfmetrics
    from reportlab.pdfbase.ttfonts import TTFont
    from reportlab.lib.pagesizes import A4
    import arabic_reshaper
    from bidi.algorithm import get_display
    import datetime


    filename = "كشف_حساب_السائق.pdf"


    # خط عربي
    pdfmetrics.registerFont(
        TTFont(
            "Tajawal",
            "Tajawal-Regular.ttf"
        )
    )


    doc = SimpleDocTemplate(
        filename,
        pagesize=A4,
        rightMargin=40,
        leftMargin=40,
        topMargin=40,
        bottomMargin=40
    )


    def ar(text):

        return get_display(
            arabic_reshaper.reshape(
                str(text)
            )
        )


    style_title = getSampleStyleSheet()["Title"]

    style_title.fontName = "Tajawal"
    style_title.alignment = 1
    style_title.fontSize = 18


    style = getSampleStyleSheet()["Normal"]

    style.fontName = "Tajawal"
    style.fontSize = 12
    style.alignment = 2


    content = []


    # العنوان

    content.append(
        Paragraph(
            ar("🚛 شركة النقل والخدمات اللوجستية"),
            style_title
        )
    )


    content.append(
        Spacer(1,20)
    )


    content.append(
        Paragraph(
            ar("كشف حساب سائق"),
            style_title
        )
    )


    content.append(
        Spacer(1,20)
    )


    # معلومات السائق

    driver_info = [

        [
            ar("الاسم"),
            ar(data["name"])
        ],

        [
            ar("الهاتف"),
            ar(data["phone"])
        ],

        [
            ar("عدد النقلات"),
            ar(data["trip_count"])
        ],

        [
            ar("تاريخ الكشف"),
            ar(datetime.datetime.now().strftime("%Y-%m-%d"))
        ]

    ]


    table = Table(
        driver_info,
        colWidths=[120,250]
    )


    table.setStyle(
        TableStyle([

            ("GRID",(0,0),(-1,-1),0.5,colors.grey),

            ("BACKGROUND",(0,0),(0,-1),
             colors.lightblue),

            ("FONTNAME",(0,0),(-1,-1),
             "Tajawal"),

            ("ALIGN",(0,0),(-1,-1),
             "RIGHT")

        ])
    )


    content.append(table)

    content.append(
        Spacer(1,25)
    )


    # الملخص المالي

    financial = [

        [
            ar("البيان"),
            ar("المبلغ")
        ],

        [
            ar("أجور النقل"),
            ar(f"{data['cargo_total']} $")
        ],

        [
            ar("السلف"),
            ar(f"{data['advance_total']} $")
        ],

        [
            ar("المصاريف"),
            ar(f"{data['expenses']} $")
        ],

        [
            ar("الصافي النهائي"),
            ar(f"{data['total']} $")
        ]

    ]


    money_table = Table(
        financial,
        colWidths=[200,170]
    )


    money_table.setStyle(
        TableStyle([

            ("GRID",(0,0),(-1,-1),0.5,colors.grey),

            ("BACKGROUND",
             (0,0),
             (-1,0),
             colors.lightblue),

            ("BACKGROUND",
             (0,4),
             (-1,4),
             colors.lightgreen),

            ("FONTNAME",
             (0,0),
             (-1,-1),
             "Tajawal"),

            ("ALIGN",
             (0,0),
             (-1,-1),
             "RIGHT")

        ])
    )


    content.append(
        money_table
    )


    content.append(
        Spacer(1,25)
    )


    # النقلات

    content.append(
        Paragraph(
            ar("تفاصيل النقلات"),
            style_title
        )
    )


    content.append(
        Spacer(1,10)
    )


    trips = [
        [
            ar("رقم النقلة"),
            ar("التاريخ"),
            ar("التحميل"),
            ar("التفريغ"),
            ar("الأجرة")
        ]
    ]


    for trip in data.get("trips", []):

        trips.append(

            [
                ar(trip[0]),
                ar(trip[1]),
                ar(trip[2]),
                ar(trip[3]),
                ar(f"{trip[4]}$")
            ]

        )


    if len(trips) > 1:

        trip_table = Table(
            trips,
            repeatRows=1
        )


        trip_table.setStyle(
            TableStyle([

                ("GRID",
                 (0,0),
                 (-1,-1),
                 0.5,
                 colors.grey),

                ("BACKGROUND",
                 (0,0),
                 (-1,0),
                 colors.lightblue),

                ("FONTNAME",
                 (0,0),
                 (-1,-1),
                 "Tajawal"),

                ("ALIGN",
                 (0,0),
                 (-1,-1),
                 "RIGHT")

            ])
        )


        content.append(
            trip_table
        )


    content.append(
        Spacer(1,30)
    )


    content.append(
        Paragraph(
            ar("تم إصدار الكشف بواسطة نظام إدارة النقل"),
            style
        )
    )


    doc.build(content)


    return filename

# =========================
# start
# =========================

async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):

    context.user_data.clear()


    await update.message.reply_text(
        "🚛 نظام إدارة النقل\n\n"
        "🔐 أدخل الرقم السري PIN:"
    )



# =========================
# استقبال الرسائل
# =========================

async def message_handler(update: Update, context: ContextTypes.DEFAULT_TYPE):

    text = update.message.text


    # تسجيل الدخول

    if "role" not in context.user_data:


        user = database.get_user_by_pin(text)


        if user:

            context.user_data["user_id"] = user[0]
            context.user_data["user_name"] = user[1]
            context.user_data["role"] = user[2]


            keyboard = (
                admin_menu
                if user[2] == "admin"
                else driver_menu
            )


            await update.message.reply_text(
                f"✅ تم تسجيل الدخول\n\n"
                f"مرحباً {user[1]}",
                reply_markup=ReplyKeyboardMarkup(
                    keyboard,
                    resize_keyboard=True
                )
            )

            return



        driver = database.get_driver_by_pin(text)


        if driver:

            context.user_data["driver_id"] = driver[0]
            context.user_data["user_name"] = driver[1]
            context.user_data["role"] = "driver"


            await update.message.reply_text(
                f"✅ مرحباً {driver[1]}",
                reply_markup=ReplyKeyboardMarkup(
                    driver_menu,
                    resize_keyboard=True
                )
            )

            return



        await update.message.reply_text(
            "❌ الرقم السري غير صحيح"
        )

        return



    role = context.user_data.get("role")

    step = context.user_data.get("step")

    # =========================
    # قسم المدير
    # =========================

    if role == "admin":


        # بياناتي

        if text == "👤 بياناتي":

            await update.message.reply_text(
                f"👑 المدير: {context.user_data['user_name']}"
            )

            return



        # إضافة سائق

        if text == "👥 إضافة سائق":

            context.user_data["step"] = "add_driver_name"

            await update.message.reply_text(
                "اكتب اسم السائق:"
            )

            return



        if step == "add_driver_name":

            context.user_data["new_driver_name"] = text

            context.user_data["step"] = "add_driver_phone"

            await update.message.reply_text(
                "أدخل رقم هاتف السائق:"
            )

            return



        if step == "add_driver_phone":

            context.user_data["new_driver_phone"] = text

            context.user_data["step"] = "add_driver_pin"

            await update.message.reply_text(
                "أدخل PIN للسائق:"
            )

            return



        if step == "add_driver_pin":

            database.add_driver(
                context.user_data["new_driver_name"],
                context.user_data["new_driver_phone"],
                text
            )


            context.user_data.pop("step")


            await update.message.reply_text(
                "✅ تم إضافة السائق"
            )

            return



        # قائمة السائقين

        if text == "👥 قائمة السائقين":

            drivers = database.get_all_drivers()


            if not drivers:

                await update.message.reply_text(
                    "❌ لا يوجد سائقين"
                )

                return


            message = "👥 قائمة السائقين:\n\n"


            for driver in drivers:

                message += (
                    f"🆔 {driver[0]}\n"
                    f"👤 {driver[1]}\n"
                    f"📞 {driver[2]}\n"
                    "----------------\n"
                )


            await update.message.reply_text(
                message
            )

            return




        # جميع النقلات

        if text == "🚛 جميع النقلات":

            trips = database.get_all_trips()


            if not trips:

                await update.message.reply_text(
                    "❌ لا توجد نقلات"
                )

                return


            message = "🚛 جميع النقلات:\n\n"


            for trip in trips:

                message += (
                    f"🆔 النقلة: {trip[0]}\n"
                    f"👤 السائق: {trip[1]}\n"
                    f"💰 الأجرة: {trip[3]}$\n"
                    "----------------\n"
                )


            await update.message.reply_text(
                message
            )

            return



        # محاسبة السائقين

        if text == "💰 محاسبة السائقين":

            drivers = database.get_all_drivers()


            message = "اختر رقم السائق:\n\n"


            for driver in drivers:

                message += (
                    f"{driver[0]} - {driver[1]}\n"
                )


            context.user_data["step"] = "account_driver"


            await update.message.reply_text(
                message
            )

            return



        if step == "account_driver":

            result = database.get_driver_full_report(
                int(text)
            )


            if not result:

                await update.message.reply_text(
                    "❌ لا توجد بيانات"
                )

                return



            message = (
                "💰 كشف حساب السائق\n\n"
                f"👤 الاسم: {result['name']}\n"
                f"📞 الهاتف: {result['phone']}\n\n"
                f"🚛 النقلات: {result['trip_count']}\n"
                f"📦 الأجور: {result['cargo_total']}$\n"
                f"💵 السلف: {result['advance_total']}$\n"
                f"🧾 المصاريف: {result['expenses']}$\n"
                "----------------\n"
                f"✅ الصافي: {result['total']}$"
            )


            context.user_data.pop("step")


            await update.message.reply_text(
                message
            )

            return



        # كشف PDF

        if text == "📄 كشف حساب PDF":

            drivers = database.get_all_drivers()


            message = "اختر رقم السائق:\n\n"


            for driver in drivers:

                message += (
                    f"{driver[0]} - {driver[1]}\n"
                )


            context.user_data["step"] = "pdf_driver"


            await update.message.reply_text(
                message
            )

            return



        if step == "pdf_driver":

            result = database.get_driver_full_report(
                int(text)
            )


            if not result:

                await update.message.reply_text(
                    "❌ لا توجد بيانات"
                )

                return



            filename = create_driver_pdf(result)


            await update.message.reply_document(
                document=open(filename,"rb"),
                caption="📄 كشف حساب السائق"
            )


            context.user_data.pop("step")

            return
        # =========================
        # تعديل سائق
        # =========================

        if text == "✏️ تعديل سائق":

            drivers = database.get_all_drivers()

            message = "اختر رقم السائق:\n\n"

            for driver in drivers:
                message += f"{driver[0]} - {driver[1]}\n"


            context.user_data["step"] = "edit_select"


            await update.message.reply_text(
                message
            )

            return



        if step == "edit_select":

            driver = database.get_driver(
                int(text)
            )


            if not driver:

                await update.message.reply_text(
                    "❌ السائق غير موجود"
                )

                return


            context.user_data["edit_id"] = driver[0]
            context.user_data["step"] = "edit_name"


            await update.message.reply_text(
                "أدخل الاسم الجديد:"
            )

            return



        if step == "edit_name":

            context.user_data["edit_name"] = text
            context.user_data["step"] = "edit_phone"


            await update.message.reply_text(
                "أدخل الهاتف الجديد:"
            )

            return



        if step == "edit_phone":

            context.user_data["edit_phone"] = text
            context.user_data["step"] = "edit_pin"


            await update.message.reply_text(
                "أدخل PIN الجديد:"
            )

            return



        if step == "edit_pin":

            database.update_driver(
                context.user_data["edit_id"],
                context.user_data["edit_name"],
                context.user_data["edit_phone"],
                text
            )


            context.user_data.pop("step")


            await update.message.reply_text(
                "✅ تم تعديل بيانات السائق"
            )

            return




        # =========================
        # حذف سائق
        # =========================

        if text == "🗑️ حذف سائق":

            drivers = database.get_all_drivers()

            message = "اختر رقم السائق للحذف:\n\n"


            for driver in drivers:

                message += (
                    f"{driver[0]} - {driver[1]}\n"
                )


            context.user_data["step"] = "delete_select"


            await update.message.reply_text(
                message
            )

            return



        if step == "delete_select":

            context.user_data["delete_id"] = int(text)

            context.user_data["step"] = "delete_confirm"


            await update.message.reply_text(
                "⚠️ هل تريد الحذف؟\nاكتب نعم أو لا"
            )

            return



        if step == "delete_confirm":

            if text == "نعم":

                database.delete_driver(
                    context.user_data["delete_id"]
                )

                await update.message.reply_text(
                    "✅ تم حذف السائق"
                )

            else:

                await update.message.reply_text(
                    "❌ تم الإلغاء"
                )


            context.user_data.pop("step")

            return



    # =========================
    # قسم السائق
    # =========================

    if role == "driver":


        if text == "👤 بياناتي":

            await update.message.reply_text(
                f"👤 السائق: {context.user_data['user_name']}"
            )

            return




        if text == "📋 عرض النقلات":

            trips = database.get_driver_trips(
                context.user_data["driver_id"]
            )


            if not trips:

                await update.message.reply_text(
                    "❌ لا توجد نقلات"
                )

                return


            message = "📋 النقلات:\n\n"


            for trip in trips:

                message += (
                    f"رقم النقلة: {trip[1]}\n"
                )


            await update.message.reply_text(
                message
            )

            return




        if text == "📊 حسابي":

            result = database.get_driver_accounting(
                context.user_data["driver_id"]
            )


            await update.message.reply_text(

                "📊 حسابي\n\n"

                f"📦 الأجور: {result['cargo_total']}$\n"
                f"💵 السلف: {result['advance_total']}$\n"
                f"🧾 المصاريف: {result['expense_total']}$\n"
                "----------------\n"
                f"💰 الصافي: {result['final_total']}$"

            )

            return



# =========================
# تشغيل البوت
# =========================

def main():

    database.create_tables()


    app = Application.builder().token(TOKEN).build()


    app.add_handler(
        CommandHandler(
            "start",
            start
        )
    )


    app.add_handler(
        MessageHandler(
            filters.TEXT & ~filters.COMMAND,
            message_handler
        )
    )


    print(
        "🚛 Transport Bot Running..."
    )


    app.run_polling()



if __name__ == "__main__":

    main()