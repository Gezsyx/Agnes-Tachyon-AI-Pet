# appearance.py
from PyQt6.QtCore import QSize, QVariantAnimation

def manage_pet_appearance(pet):
    if not pet.base_size_captured: return
    pet.movie.stop()

    if pet.current_state in ["PERINGATAN_RINGAN", "TEGAS", "MARAH"]:
        pet.target_w = pet.base_width * 2
        pet.target_h = pet.base_height * 2
    else:
        pet.target_w = pet.base_width
        pet.target_h = pet.base_height

    # Logika pemilihan GIF
    if pet.current_state == "SLEEP":
        pet.movie.setFileName("afk.gif") 
        pet.is_walking = False             
        pet.annoy_timer.stop()
    elif pet.current_state in ["TEGAS", "MARAH"]:
        pet.movie.setFileName("angry.gif")
        pet.is_walking = True
        if pet.current_state == "MARAH": pet.annoy_timer.start(2000)
        else: pet.annoy_timer.stop()
    else:
        pet.movie.setFileName("slow.gif")  
        pet.is_walking = True              
        pet.annoy_timer.stop()
        if pet.current_state == "NORMAL": pet.restore_system()

    pet.movie.start()

    current_size = pet.geometry().size()
    target_size = QSize(pet.target_w, pet.target_h)

    if current_size == target_size or current_size.width() <= 0:
        pet.movie.setScaledSize(target_size)
        pet.adjustSize()
        if hasattr(pet, 'handle_physical_movement'):
            pet.handle_physical_movement()
        return

    pet.scale_anim = QVariantAnimation(pet)
    pet.scale_anim.setDuration(300) 
    pet.scale_anim.setStartValue(current_size)
    pet.scale_anim.setEndValue(target_size)
    pet.scale_anim.valueChanged.connect(pet.animate_scale_step)
    pet.scale_anim.finished.connect(pet.finalize_scale)
    pet.scale_anim.start()