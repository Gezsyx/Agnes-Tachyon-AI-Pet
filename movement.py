import random
from PyQt6.QtWidgets import QApplication

def move_pet(pet):
    if not pet.base_size_captured:
        return
    
    screen_avail = QApplication.primaryScreen().availableGeometry()
    screen_full = QApplication.primaryScreen().geometry()
    
    pet_w = pet.width()
    pet_h = pet.height()
    cur_pos = pet.pos()
    
    # 🎯 Sempurnakan posisi Y tepat di atas garis tepi taskbar
    fixed_y = screen_avail.top() + screen_avail.height() - pet_h

    # 🚀 0. STATE SLEEP (Kondisi AFK Baru)
    if pet.current_state == "SLEEP":
        # Kunci posisi X saat ini (atau ke posisi target_x normal) dan Y wajib di atas taskbar
        # Kita cek jika dia belum berada di fixed_y, paksa turun ke lantai taskbar agar tidak tidur melayang
        if cur_pos.y() != fixed_y:
            pet.move(cur_pos.x(), fixed_y)
        return # Keluar dari fungsi agar pet tidak berjalan/bergerak sama sekali

    # 1. STATE NORMAL
    elif pet.current_state == "NORMAL":
        target_x = screen_avail.left() + screen_avail.width() - pet_w - 20
        if cur_pos.x() != target_x or cur_pos.y() != fixed_y:
            pet.move(target_x, fixed_y)

    # 2. STATE KHAWATIR
    elif pet.current_state == "KHAWATIR":
        if pet.is_walking:
            next_x = cur_pos.x() + pet.dx
            if next_x <= screen_avail.left() or next_x >= screen_avail.left() + screen_avail.width() - pet_w:
                pet.dx *= -1  
                next_x = cur_pos.x() + pet.dx
            pet.move(next_x, fixed_y)
            
            if random.random() < 0.008:
                pet.is_walking = False
                pet.pause_ticks = random.randint(30, 90)
        
        else:
            pet.pause_ticks -= 1
            if pet.pause_ticks <= 0:
                pet.is_walking = True
            
            # Paksa koordinat X tetap di tempat dan Y terkunci mati di atas taskbar saat idle cemas
            pet.move(cur_pos.x(), fixed_y)

    # 3. STATE PERINGATAN RINGAN
    elif pet.current_state == "PERINGATAN_RINGAN":
        next_x = cur_pos.x() + pet.dx
        next_y = cur_pos.y() + pet.dy

        if next_x <= 0 or next_x >= screen_full.width() - pet_w:
            pet.dx *= -1
            next_x = cur_pos.x() + pet.dx
        if next_y <= 0 or next_y >= screen_full.height() - pet_h:
            pet.dy *= -1
            next_y = cur_pos.y() + pet.dy
        pet.move(next_x, next_y)

    # 4. STATE TEGAS
    elif pet.current_state == "TEGAS":
        center_x = (screen_full.width() - pet_w) // 2
        center_y = (screen_full.height() - pet_h) // 2
        if not pet.drag_position:  
            pet.move(center_x, center_y)

    # 5. STATE MARAH
    elif pet.current_state == "MARAH":
        if random.random() < 0.04:
            tele_x = random.randint(0, screen_full.width() - pet_w)
            tele_y = random.randint(0, screen_full.height() - pet_h)
            pet.move(tele_x, tele_y)
            return

        speed_multiplier = 3
        next_x = cur_pos.x() + int(pet.dx * speed_multiplier)
        next_y = cur_pos.y() + int(pet.dy * speed_multiplier)

        if next_x <= 0 or next_x >= screen_full.width() - pet_w:
            pet.dx *= -1
            next_x = cur_pos.x() + int(pet.dx * speed_multiplier)
        if next_y <= 0 or next_y >= screen_full.height() - pet_h:
            pet.dy *= -1
            next_y = cur_pos.y() + int(pet.dy * speed_multiplier)
            
        pet.move(next_x, next_y)