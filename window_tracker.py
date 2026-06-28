import pygetwindow as gw

def check_active_window():
    """Memindai window aktif. Mengembalikan tuple: (KATEGORI, JUDUL_LENGKAP)"""
    try:
        active_window = gw.getActiveWindow()
        if active_window and active_window.title:
            title = active_window.title
            window_title_lower = title.lower()
            
            prod_kw = ["code", "word", "excel", "powerpoint", "github", "docs", "sheets", "studio", "notepad", "colab"]
            unprod_kw = ["youtube", "steam", "valorant", "tiktok", "instagram", "facebook", "netflix", "game"]

            if any(kw in window_title_lower for kw in unprod_kw):
                return "UNPRODUCTIVE", title
            elif any(kw in window_title_lower for kw in prod_kw):
                return "PRODUCTIVE", title
            return "NEUTRAL", title
    except Exception:
        pass
    return "NEUTRAL", ""