import random
import pyautogui
from PyQt6.QtWidgets import QApplication

def trigger_disturbance(pet):
    """Mengeksekusi paksa gangguan fisik sistem PC saat berada di puncak emosional MARAH."""
    if pet.current_state != "MARAH":
        return
    
    actions = ["jerk_mouse", "minimize_all", "duplicate_self", "hide_mouse_trick"]
    chosen = random.choice(actions)

    if chosen == "jerk_mouse":
        cx, cy = pyautogui.position()
        pyautogui.moveTo(cx + random.randint(-200, 200), cy + random.randint(-200, 200), duration=0.1)
        
    elif chosen == "minimize_all" and pet.current_app_category == "UNPRODUCTIVE":
        pyautogui.hotkey('win', 'm')
        
    elif chosen == "duplicate_self" and not pet.is_clone and len(pet.clones) < 10:
        from pet import DesktopPet
        clone = DesktopPet(is_clone=True)
        
        # 👑 FIX UTAMA: Wariskan state MARAH ke klon sebelum dirender (.show)
        clone.current_state = pet.current_state 
        
        # Berikan variasi arah acak agar pecah kongsi dan berpencar saat muncul
        clone.dx = random.choice([-4, -3, 3, 4])
        clone.dy = random.choice([-4, -3, 3, 4])
        
        clone.show()
        pet.clones.append(clone)
        
    elif chosen == "hide_mouse_trick":
        screen = QApplication.primaryScreen().geometry()
        pyautogui.moveTo(screen.width() - 2, screen.height() - 2)