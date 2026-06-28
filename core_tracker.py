# core_tracker.py
from datetime import date
import pyautogui
from ai_classifier import classify_app_with_ai
import database
from window_tracker import check_active_window

def handle_system_tracking(pet):
    # 🚀 LOGIKA AUTO-RESET PERGANTIAN HARI
    today_now = date.today()
    if today_now != pet.current_date_track:
        pet.current_date_track = today_now
        pet.productive_seconds = 0
        pet.unproductive_seconds = 0
        pet.today_seconds = 0
        pet.current_session_seconds = 0
        pet.continuous_sit_seconds = 0
        pet.app_stability_counter = 0
        
        database.save_today_usage(0, 0)
        pet.show_ai_message("Eh... udah ganti hari aja. Jangan begadang mulu, gih tidur!")
        return 
        
    new_cat, current_title = check_active_window()
    
    # 1. LOGIKA DEBOUNCE (15 Detik Penahan Api Gemini)
    # 1. LOGIKA DEBOUNCE (15 Detik Penahan Api Gemini)
    if current_title and current_title != pet.last_window_title:
        if current_title != pet.pending_app_title:
            pet.pending_app_title = current_title
            # 🚀 AI belum dipanggil di sini untuk menghemat kuota saat user gonta-ganti jendela cepat
            pet.pending_app_category = "NEUTRAL" 
            pet.app_stability_counter = 0

    if current_title == pet.pending_app_title:
        pet.app_stability_counter += 1
        if pet.app_stability_counter == 10:
            
            # 🚀 DI SINI AI BEKERJA: Panggil AI untuk menentukan kategori asli setelah user menetap 15 detik
            ai_category = classify_app_with_ai(current_title)
            pet.pending_app_category = ai_category
            
            if pet.current_app_category == "PRODUCTIVE" and pet.current_session_seconds >= 900:
                minutes_focused = pet.current_session_seconds // 60
                pet.generate_ai_context_message("summarize_session", f"{pet.last_window_title} selama {minutes_focused} menit")
            
            pet.last_window_title = pet.pending_app_title
            pet.current_app_category = pet.pending_app_category
            
            if pet.current_app_category == "PRODUCTIVE":
                pet.current_session_seconds = 15
            else:
                pet.current_session_seconds = 0
                
            pet.msg_timer_50s = 0
            
            # Memicu dialog pet berdasarkan keputusan AI
            if pet.pending_app_category == "UNPRODUCTIVE":
                pet.generate_ai_context_message("game_detected", current_title)
            elif pet.pending_app_category == "PRODUCTIVE":
                pet.generate_ai_context_message("work_detected", current_title)
            else:
                pet.generate_ai_context_message("neutral_app", current_title)

    # 2. LOGIKA MONITORING REAL-TIME
    pet.msg_timer_50s += 1
    cur_mouse = pyautogui.position()
    
    # Langkah A: Manajemen Status Idle / AFK
    if cur_mouse == pet.last_mouse_pos:
        pet.idle_counter += 1
        if pet.idle_counter == pet.max_idle_seconds: 
            pet.current_state = "SLEEP" 
            pet.update_pet_appearance()
            pet.generate_ai_context_message("idle")
            pet.continuous_sit_seconds = 0 
            pet.current_session_seconds = 0 
    else:
        if pet.current_state == "SLEEP":
            pet.current_state = "NORMAL"
            pet.update_pet_appearance()
            pet.show_ai_message("Hoammm... udahan ya afk-nya? Yuk lanjut!")
            
        pet.idle_counter = 0
        pet.last_mouse_pos = cur_mouse
        
    # Langkah B: Hitung Detik Real-time jika tidak AFK
    if pet.idle_counter < pet.max_idle_seconds:
        pet.continuous_sit_seconds += 1
        
        if pet.pending_app_category == "PRODUCTIVE":
            pet.productive_seconds += 1
        elif pet.pending_app_category == "UNPRODUCTIVE":
            pet.unproductive_seconds += 1
        
        if pet.current_app_category == "PRODUCTIVE" and pet.pending_app_title == pet.last_window_title:
            pet.current_session_seconds += 1
        
        pet.today_seconds = pet.productive_seconds + pet.unproductive_seconds
        database.save_today_usage(pet.productive_seconds, pet.unproductive_seconds)

    if pet.continuous_sit_seconds >= pet.stretching_limit_seconds:
        pet.continuous_sit_seconds = 0 
        pet.generate_ai_context_message("stretching_guide", current_title)
        return 

    if pet.msg_timer_50s >= 120:
        pet.msg_timer_50s = 0
        if pet.current_state in ["NORMAL", "KHAWATIR"]:
            pet.generate_ai_context_message("pencair_suasana", current_title)
        else:
            pet.generate_ai_context_message(f"state_{pet.current_state.lower()}", current_title)

    pet.update_pet_state()


def handle_state_calculation(pet):
    if pet.current_state == "SLEEP":
        return

    old_state = pet.current_state
    if pet.unproductive_seconds >= pet.limit_seconds:
        excess = pet.unproductive_seconds - pet.limit_seconds
        if excess > 600: pet.current_state = "MARAH"
        elif excess > 300: pet.current_state = "TEGAS"
        else: pet.current_state = "PERINGATAN_RINGAN"
    elif pet.unproductive_seconds >= (pet.limit_seconds * 0.6):
        pet.current_state = "KHAWATIR"
    elif pet.productive_seconds >= (pet.limit_seconds * 0.6):
        pet.current_state = "KHAWATIR"
    else:
        pet.current_state = "NORMAL"

    if pet.current_state != old_state:
        pet.update_pet_appearance()