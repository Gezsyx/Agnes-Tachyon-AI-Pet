# ai_classifier.py
import google.genai as genai  # Menggunakan modul pustaka baru
import database

def classify_app_with_ai(window_title):
    if not window_title or window_title.strip() == "":
        return "NEUTRAL"
        
    window_title = window_title.strip()

    # 1. CEK DATABASE TERLEBIH DAHULU
    cached_category = database.check_app_cache(window_title)
    if cached_category:
        print(f"[CACHE HIT] Jendela ditemukan di DB: {window_title} -> {cached_category}")
        return cached_category

    # 2. JIKA TIDAK ADA, TANYA GEMINI VIA SDK BARU
    print(f"[CACHE MISS] Menanyakan ke Gemini API untuk: {window_title}")
    
    prompt = f"""
    Klasifikasikan jendela sistem operasi berikut ke dalam salah satu kategori ini: "PRODUCTIVE", "UNPRODUCTIVE", atau "NEUTRAL".
    
    Panduan:
    - PRODUCTIVE: Alat kerja, coding (VS Code, IDE), dokumen (Word, Excel), belajar, atau urusan kantor/kuliah.
    - UNPRODUCTIVE: Game, media sosial (Instagram, TikTok, Twitter), hiburan video (YouTube jika bukan tutorial, Netflix, Twitch).
    - NEUTRAL: File Explorer, Pengaturan Sistem, Desktop, browser kosong, atau aplikasi umum yang membingungkan.

    Judul Jendela: "{window_title}"
    
    Berikan respons HANYA dalam satu kata berupa salah satu dari tiga pilihan di atas tanpa tanda baca atau penjelasan tambahan.
    """
    
    try:
        # 🚀 Cara panggil di SDK google-genai terbaru:
        # Pustaka ini otomatis membaca os.environ["GEMINI_API_KEY"] jika tidak diisi langsung
        client = genai.Client() 
        
        response = client.models.generate_content(
            model='gemini-3.1-flash-lite',
            contents=prompt,
        )
        
        ai_result = response.text.strip().upper()
        
        if ai_result in ["PRODUCTIVE", "UNPRODUCTIVE", "NEUTRAL"]:
            # 3. SIMPAN HASIL AI BARU KE DATABASE
            database.save_app_to_cache(window_title, ai_result)
            return ai_result
            
        return "NEUTRAL"
    except Exception as e:
        print(f"Gagal mengklasifikasikan via AI: {e}")
        return "NEUTRAL"