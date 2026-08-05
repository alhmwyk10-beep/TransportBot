import sqlite3


DATABASE = "transport.db"



def connect():
    return sqlite3.connect(DATABASE)



# =========================
# إنشاء الجداول
# =========================

def create_tables():

    conn = connect()
    cursor = conn.cursor()


    cursor.execute("""
    CREATE TABLE IF NOT EXISTS users (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        name TEXT NOT NULL,
        pin TEXT UNIQUE NOT NULL,
        role TEXT NOT NULL
    )
    """)



    cursor.execute("""
    CREATE TABLE IF NOT EXISTS drivers (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        name TEXT NOT NULL,
        phone TEXT,
        pin TEXT UNIQUE NOT NULL
    )
    """)



    cursor.execute("""
    CREATE TABLE IF NOT EXISTS trucks (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        plate_number TEXT UNIQUE,
        model TEXT
    )
    """)



    cursor.execute("""
    CREATE TABLE IF NOT EXISTS trips (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        driver_id INTEGER,
        truck_id INTEGER,
        trip_number TEXT,
        trip_date TEXT,
        loading_location TEXT,
        unloading_location TEXT,
        cargo_price REAL DEFAULT 0,
        advance REAL DEFAULT 0,

        FOREIGN KEY(driver_id)
        REFERENCES drivers(id)
    )
    """)



    cursor.execute("""
    CREATE TABLE IF NOT EXISTS expenses (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        trip_id INTEGER,
        expense_type TEXT,
        amount REAL DEFAULT 0,
        reason TEXT,
        driver_paid INTEGER DEFAULT 0,

        FOREIGN KEY(trip_id)
        REFERENCES trips(id)
    )
    """)


    conn.commit()
    conn.close()





# =========================
# تسجيل دخول المستخدم
# =========================

def get_user_by_pin(pin):

    conn = connect()
    cursor = conn.cursor()


    cursor.execute("""
    SELECT id,name,role
    FROM users
    WHERE pin=?
    """,(pin,))


    user = cursor.fetchone()


    conn.close()

    return user





# إضافة مستخدم / مدير

def add_user(name,pin,role):

    conn = connect()
    cursor = conn.cursor()


    cursor.execute("""
    INSERT INTO users
    (name,pin,role)
    VALUES (?,?,?)
    """,
    (
        name,
        pin,
        role
    ))


    conn.commit()
    conn.close()





# =========================
# السائقين
# =========================


# إضافة سائق

def add_driver(name,phone,pin):

    conn = connect()
    cursor = conn.cursor()


    cursor.execute("""
    INSERT INTO drivers
    (name,phone,pin)
    VALUES (?,?,?)
    """,
    (
        name,
        phone,
        pin
    ))


    conn.commit()
    conn.close()





# جلب السائق بواسطة PIN

def get_driver_by_pin(pin):

    conn = connect()
    cursor = conn.cursor()


    cursor.execute("""
    SELECT id,name
    FROM drivers
    WHERE pin=?
    """,
    (pin,))


    driver = cursor.fetchone()


    conn.close()

    return driver





# جميع السائقين

def get_all_drivers():

    conn = connect()
    cursor = conn.cursor()


    cursor.execute("""
    SELECT id,name,phone,pin
    FROM drivers
    ORDER BY id DESC
    """)


    drivers = cursor.fetchall()


    conn.close()

    return drivers
    # =========================
# النقلات
# =========================


# إضافة نقلة

def add_trip(
    driver_id,
    truck_id,
    trip_number,
    trip_date,
    loading_location,
    unloading_location,
    cargo_price,
    advance
):

    conn = connect()
    cursor = conn.cursor()


    cursor.execute("""
    INSERT INTO trips
    (
        driver_id,
        truck_id,
        trip_number,
        trip_date,
        loading_location,
        unloading_location,
        cargo_price,
        advance
    )

    VALUES (?,?,?,?,?,?,?,?)
    """,
    (
        driver_id,
        truck_id,
        trip_number,
        trip_date,
        loading_location,
        unloading_location,
        cargo_price,
        advance
    ))


    conn.commit()
    conn.close()





# نقلات سائق

def get_driver_trips(driver_id):

    conn = connect()
    cursor = conn.cursor()


    cursor.execute("""
    SELECT id,trip_number
    FROM trips
    WHERE driver_id=?
    ORDER BY id DESC
    """,
    (driver_id,))


    trips = cursor.fetchall()


    conn.close()

    return trips





# تفاصيل نقلة

def get_trip_details(trip_id):

    conn = connect()
    cursor = conn.cursor()


    cursor.execute("""
    SELECT
    trip_number,
    trip_date,
    loading_location,
    unloading_location,
    cargo_price,
    advance

    FROM trips
    WHERE id=?
    """,
    (trip_id,))


    trip = cursor.fetchone()


    if not trip:

        conn.close()
        return None



    cursor.execute("""
    SELECT
    expense_type,
    amount,
    reason,
    driver_paid

    FROM expenses

    WHERE trip_id=?
    """,
    (trip_id,))


    expenses = cursor.fetchall()


    conn.close()


    return {

        "trip_number":trip[0],
        "trip_date":trip[1],
        "loading":trip[2],
        "unloading":trip[3],
        "cargo_price":trip[4],
        "advance":trip[5],
        "expenses":expenses

    }





# =========================
# المصاريف
# =========================


def add_expense(
    trip_id,
    expense_type,
    amount,
    reason,
    driver_paid
):

    conn = connect()
    cursor = conn.cursor()


    cursor.execute("""
    INSERT INTO expenses
    (
        trip_id,
        expense_type,
        amount,
        reason,
        driver_paid
    )

    VALUES (?,?,?,?,?)
    """,
    (
        trip_id,
        expense_type,
        amount,
        reason,
        driver_paid
    ))


    conn.commit()
    conn.close()





# =========================
# محاسبة نقلة
# =========================


def get_trip_accounting(trip_id):

    conn = connect()
    cursor = conn.cursor()


    cursor.execute("""
    SELECT cargo_price,advance
    FROM trips
    WHERE id=?
    """,
    (trip_id,))


    trip = cursor.fetchone()


    if not trip:

        conn.close()
        return None



    cursor.execute("""
    SELECT SUM(amount)

    FROM expenses

    WHERE trip_id=?
    AND driver_paid=1

    """,
    (trip_id,))


    expenses = cursor.fetchone()[0] or 0


    conn.close()


    return {

        "cargo_price":trip[0],
        "advance":trip[1],
        "expenses":expenses,

        "total":
        trip[0] + trip[1] - expenses

    }





# =========================
# محاسبة السائق
# =========================


def get_driver_accounting(driver_id):

    conn = connect()
    cursor = conn.cursor()


    cursor.execute("""
    SELECT
    SUM(cargo_price),
    SUM(advance)

    FROM trips

    WHERE driver_id=?

    """,
    (driver_id,))


    data = cursor.fetchone()


    cargo = data[0] or 0
    advance = data[1] or 0



    cursor.execute("""
    SELECT SUM(e.amount)

    FROM expenses e

    JOIN trips t

    ON e.trip_id=t.id

    WHERE t.driver_id=?

    AND e.driver_paid=1

    """,
    (driver_id,))


    expenses = cursor.fetchone()[0] or 0


    conn.close()


    return {

        "cargo_total":cargo,
        "advance_total":advance,
        "expense_total":expenses,

        "final_total":
        cargo + advance - expenses

    }

    # =========================
# بيانات سائق واحد
# =========================

def get_driver(driver_id):

    conn = connect()
    cursor = conn.cursor()


    cursor.execute("""
    SELECT id,name,phone,pin
    FROM drivers
    WHERE id=?
    """,
    (driver_id,))


    driver = cursor.fetchone()


    conn.close()

    return driver





# =========================
# تعديل بيانات سائق
# =========================

def update_driver(driver_id, name, phone, pin):

    conn = connect()
    cursor = conn.cursor()


    cursor.execute("""
    UPDATE drivers

    SET
        name=?,
        phone=?,
        pin=?

    WHERE id=?

    """,
    (
        name,
        phone,
        pin,
        driver_id
    ))


    conn.commit()
    conn.close()





# =========================
# حذف سائق
# =========================

def delete_driver(driver_id):

    conn = connect()
    cursor = conn.cursor()


    # حذف مصاريف النقلات أولاً

    cursor.execute("""
    DELETE FROM expenses

    WHERE trip_id IN (

        SELECT id
        FROM trips
        WHERE driver_id=?

    )

    """,
    (driver_id,))



    # حذف النقلات

    cursor.execute("""
    DELETE FROM trips

    WHERE driver_id=?

    """,
    (driver_id,))



    # حذف السائق

    cursor.execute("""
    DELETE FROM drivers

    WHERE id=?

    """,
    (driver_id,))



    conn.commit()
    conn.close()





# =========================
# تفاصيل نقلات السائق
# =========================

def get_driver_trips_details(driver_id):

    conn = connect()
    cursor = conn.cursor()


    cursor.execute("""
    SELECT

    trip_number,
    trip_date,
    loading_location,
    unloading_location,
    cargo_price,
    advance


    FROM trips

    WHERE driver_id=?

    ORDER BY id DESC

    """,
    (driver_id,))


    trips = cursor.fetchall()


    conn.close()

    return trips





# =========================
# تقرير السائق الكامل
# =========================

def get_driver_full_report(driver_id):

    conn = connect()
    cursor = conn.cursor()



    cursor.execute("""
    SELECT name,phone

    FROM drivers

    WHERE id=?

    """,
    (driver_id,))


    driver = cursor.fetchone()



    if not driver:

        conn.close()
        return None





    cursor.execute("""
    SELECT

    COUNT(id),
    SUM(cargo_price),
    SUM(advance)


    FROM trips

    WHERE driver_id=?

    """,
    (driver_id,))


    trips = cursor.fetchone()



    trip_count = trips[0] or 0

    cargo_total = trips[1] or 0

    advance_total = trips[2] or 0





    cursor.execute("""
    SELECT SUM(e.amount)

    FROM expenses e

    JOIN trips t

    ON e.trip_id=t.id


    WHERE t.driver_id=?

    AND e.driver_paid=1

    """,
    (driver_id,))


    expenses = cursor.fetchone()[0] or 0



    trips_details = get_driver_trips_details(driver_id)



    conn.close()



    return {

        "name":driver[0],

        "phone":driver[1],

        "trip_count":trip_count,

        "cargo_total":cargo_total,

        "advance_total":advance_total,

        "expenses":expenses,

        "total":
        cargo_total + advance_total - expenses,

        "trips":trips_details

    }