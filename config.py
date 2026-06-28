# config.py
import random
import pyautogui
from datetime import date
import database

def init_pet_variables(pet):
    pet.current_date_track = date.today()

    # Variabel Sesi Kerja & Peregangan
    pet.current_session_seconds = 0       
    pet.continuous_sit_seconds = 0        
    pet.stretching_limit_seconds = 3600    
    
    # Variabel Debounce Gemini
    pet.app_stability_counter = 0
    pet.pending_app_category = "NEUTRAL"
    pet.pending_app_title = ""

    # Sinkronisasi Data Awal
    pet.productive_seconds, pet.unproductive_seconds = database.get_today_usage()
    pet.today_seconds = pet.productive_seconds + pet.unproductive_seconds
    pet.limit_seconds = database.get_limit_setting()
    
    pet.last_mouse_pos = pyautogui.position()
    pet.idle_counter = 0
    pet.max_idle_seconds = 120
    pet.current_state = "NORMAL"
    pet.current_app_category = "NEUTRAL"
    pet.last_window_title = ""    
    pet.msg_timer_50s = 0          
    
    pet.is_walking = True
    pet.pause_ticks = 0
    
    pet.dx = random.choice([-3, 3])
    pet.dy = random.choice([-3, -2, 2, 3])
    pet.drag_position = None
    pet.base_size_captured = False