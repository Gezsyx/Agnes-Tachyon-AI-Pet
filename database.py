import sqlite3
from datetime import datetime, timedelta, date

DB_NAME = "screentime_pet.db"

def init_db():
    conn = sqlite3.connect(DB_NAME)
    cursor = conn.cursor()
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS daily_usage (
            date TEXT PRIMARY KEY, 
            productive_seconds INTEGER DEFAULT 0, 
            unproductive_seconds INTEGER DEFAULT 0
        )
    """)
    cursor.execute("CREATE TABLE IF NOT EXISTS settings (key TEXT PRIMARY KEY, value TEXT)")
    cursor.execute("INSERT OR IGNORE INTO settings (key, value) VALUES ('limit_seconds', '600')") # Default 10 Menit
    conn.commit()
    conn.close()

# Jalankan inisialisasi otomatis agar tabel siap digunakan sejak startup
init_db()

def get_today_usage():
    today_str = str(date.today())
    conn = sqlite3.connect(DB_NAME)
    cursor = conn.cursor()
    cursor.execute("SELECT productive_seconds, unproductive_seconds FROM daily_usage WHERE date = ?", (today_str,))
    row = cursor.fetchone()
    conn.close()
    return (row[0], row[1]) if row else (0, 0)

def save_today_usage(productive, unproductive):
    today_str = str(date.today())
    conn = sqlite3.connect(DB_NAME)
    cursor = conn.cursor()
    cursor.execute("""
        INSERT INTO daily_usage (date, productive_seconds, unproductive_seconds) 
        VALUES (?, ?, ?) 
        ON CONFLICT(date) DO UPDATE SET 
            productive_seconds = ?, 
            unproductive_seconds = ?
    """, (today_str, productive, unproductive, productive, unproductive))
    conn.commit()
    conn.close()

def get_limit_setting():
    conn = sqlite3.connect(DB_NAME)
    cursor = conn.cursor()
    cursor.execute("SELECT value FROM settings WHERE key = 'limit_seconds'")
    row = cursor.fetchone()
    conn.close()
    return int(row[0]) if row else 600

def update_limit_setting(new_minutes):
    new_seconds = int(new_minutes) * 60
    conn = sqlite3.connect(DB_NAME)
    cursor = conn.cursor()
    cursor.execute("UPDATE settings SET value = ? WHERE key = 'limit_seconds'", (str(new_seconds),))
    conn.commit()
    conn.close()

def get_weekly_stats():
    conn = sqlite3.connect(DB_NAME)
    cursor = conn.cursor()
    cursor.execute("SELECT date, productive_seconds, unproductive_seconds FROM daily_usage ORDER BY date DESC LIMIT 7")
    rows = cursor.fetchall()
    conn.close()
    return list(reversed(rows))

def get_weekly_summary_text():
    """Mengambil data produktif vs hiburan dari 7 hari terakhir untuk dianalisis oleh Gemini"""
    conn = sqlite3.connect(DB_NAME)
    cursor = conn.cursor()
    seven_days_ago = (datetime.now() - timedelta(days=7)).strftime('%Y-%m-%d')
    
    try:
        cursor.execute("""
            SELECT date, productive_seconds, unproductive_seconds 
            FROM daily_usage 
            WHERE date >= ? 
            ORDER BY date ASC
        """, (seven_days_ago,))
        rows = cursor.fetchall()
    except sqlite3.OperationalError:
        return "Data mingguan belum mencukupi."
    finally:
        conn.close()
        
    if not rows:
        return "Belum ada histori data yang tersimpan selama seminggu ini."
        
    summary_data = "Histori Penggunaan Komputer User 7 Hari Terakhir:\n"
    for row in rows:
        prod_min = row[1] // 60
        unprod_min = row[2] // 60
        summary_data += f"- Tanggal {row[0]}: Produktif = {prod_min} menit, Hiburan/Distraksi = {unprod_min} menit.\n"
        
    return summary_data

def create_cache_table():
    conn = sqlite3.connect("screentime_pet.db") # Sesuaikan dengan nama file DB kamu
    cursor = conn.cursor()
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS app_cache (
            window_title TEXT PRIMARY KEY,
            category TEXT NOT NULL
        )
    """)
    conn.commit()
    conn.close()

def check_app_cache(window_title):
    """Mengambil kategori dari DB jika sudah pernah diklasifikasikan"""
    conn = sqlite3.connect("screentime_pet.db")
    cursor = conn.cursor()
    cursor.execute("SELECT category FROM app_cache WHERE window_title = ?", (window_title,))
    row = cursor.fetchone()
    conn.close()
    return row[0] if row else None

def save_app_to_cache(window_title, category):
    """Menyimpan hasil klasifikasi AI baru ke database"""
    conn = sqlite3.connect("screentime_pet.db")
    cursor = conn.cursor()
    try:
        cursor.execute("INSERT OR REPLACE INTO app_cache (window_title, category) VALUES (?, ?)", 
                       (window_title, category))
        conn.commit()
    except sqlite3.Error as e:
        print(f"Gagal menyimpan cache ke SQLite: {e}")
    finally:
        conn.close()