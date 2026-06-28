# pet.py
from PyQt6.QtWidgets import QApplication, QLabel, QMainWindow, QWidget, QVBoxLayout
from PyQt6.QtGui import QMovie
from PyQt6.QtCore import Qt, QTimer, QSize

# Import modul pecahan baru
import config
import core_tracker
import appearance

import database

from ai_worker import LLMWorker
from movement import move_pet
from actions import trigger_disturbance

class DesktopPet(QMainWindow):
    def __init__(self, is_clone=False):
        super().__init__()
        self.is_clone = is_clone
        
        database.create_cache_table()

        # Panggil inisialisasi variabel dari config.py
        config.init_pet_variables(self)

        # Logika Set Window GUI
        self.setWindowFlags(Qt.WindowType.FramelessWindowHint | Qt.WindowType.WindowStaysOnTopHint | Qt.WindowType.SubWindow)
        self.setAttribute(Qt.WidgetAttribute.WA_TranslucentBackground)

        self.central_widget = QWidget(self)
        self.setCentralWidget(self.central_widget)
        self.main_layout = QVBoxLayout(self.central_widget)
        self.main_layout.setContentsMargins(0, 0, 0, 0)
        self.main_layout.setSpacing(4)

        self.dialog_label = QLabel(self)
        self.dialog_label.setStyleSheet("background-color: #2c3e50; color: white; border: 2px solid #ffffff; border-radius: 8px; padding: 6px; font-size: 11px; font-weight: bold;")
        self.dialog_label.setWordWrap(True)
        self.dialog_label.setFixedWidth(250)
        self.dialog_label.hide()
        self.main_layout.addWidget(self.dialog_label, alignment=Qt.AlignmentFlag.AlignHCenter)

        self.pet_label = QLabel(self)
        self.main_layout.addWidget(self.pet_label, alignment=Qt.AlignmentFlag.AlignHCenter)

        self.movie = QMovie("slow.gif")
        self.pet_label.setMovie(self.movie)
        self.movie.start()
        self.movie.frameChanged.connect(self.capture_base_size)

        # Pengaturan Timers
        if not self.is_clone:
            self.tracker_timer = QTimer(self)
            self.tracker_timer.timeout.connect(self.track_system_activity)
            self.tracker_timer.start(1000) 
            self.clones = []

        self.move_timer = QTimer(self)
        self.move_timer.timeout.connect(self.handle_physical_movement)
        self.move_timer.start(50)

        self.annoy_timer = QTimer(self)
        self.annoy_timer.timeout.connect(self.goose_disturbance_action)

        self.dialog_hide_timer = QTimer(self)
        self.dialog_hide_timer.timeout.connect(self.hide_dialog)

    def capture_base_size(self):
        if not self.base_size_captured:
            self.base_width = self.movie.currentPixmap().width()
            self.base_height = self.movie.currentPixmap().height()
            self.base_size_captured = True
            self.update_pet_appearance()

    def show_ai_message(self, text, duration=10000):
        old_bottom = self.geometry().bottom()
        self.dialog_label.setText(text)
        self.dialog_label.show()
        self.adjustSize()
        
        new_geo = self.geometry()
        new_geo.moveBottom(old_bottom)
        self.setGeometry(new_geo)
        self.dialog_hide_timer.start(duration)

    def hide_dialog(self):
        old_bottom = self.geometry().bottom()
        self.dialog_label.hide()
        self.adjustSize()
        QApplication.processEvents()
        
        new_geo = self.geometry()
        new_geo.moveBottom(old_bottom)
        self.setGeometry(new_geo)

    def generate_ai_context_message(self, trigger_type, app_title=""):
        context_map = {
            "game_detected": f"User membuka hiburan tidak produktif: '{app_title}'. Sindir isi atau judul aplikasinya dengan gaya sarkas meledek!",
            "work_detected": f"User sedang produktif fokus membuka: '{app_title}'. Berikan apresiasi santai atau komentar gaul anak muda.",
            "neutral_app": f"User beralih ke jendela umum: '{app_title}'. Berikan komentar santai tipis.",
            "state_khawatir": f"Kamu cemas melihat total durasi main game user yang menumpuk, saat ini dia malah membuka '{app_title}'.",
            "state_ringan": f"Kamu panik karena batas waktu layar harian hampir habis! Sekarang user membuka '{app_title}'.",
            "state_tegas": f"Batas waktu habis total! Tegur keras dan suruh tutup jendela '{app_title}' saat ini juga.",
            "state_marah": f"User keras kepala masih asyik membuka '{app_title}' padahal waktu habis! Lemparkan amukan emosional.",
            "idle": "Komputer ditinggal kosong oleh pemiliknya. Ucapkan kelegaan karena ditinggal beristirahat.",
            "pencair_suasana": f"Saat ini user membuka '{app_title}'. Berikan salah satu hiburan: lelucon terkait aplikasi, lelucon bapak-bapak receh, pelesetan, berita kontroversi terkini.",
            "summarize_session": f"User menyelesaikan sesi fokus mendalam di aplikasi produktif {app_title}. Berikan pujian hangat, sebutkan durasinya, dan beri kalimat penyemangat.",
            "stretching_guide": f"User sudah duduk bekerja nonstop selama 1 jam. Ingatkan dia melakukan aturan 20-20-20 atau regangkan otot leher."
        }
        
        self.llm_thread = LLMWorker(context_map.get(trigger_type, "Berikan sapaan santai."))
        self.llm_thread.response_ready.connect(lambda text: self.show_ai_message(text))
        self.llm_thread.start()

    # Jembatan Fungsi ke core_tracker.py
    def track_system_activity(self):
        core_tracker.handle_system_tracking(self)

    def update_pet_state(self):
        core_tracker.handle_state_calculation(self)

    # Jembatan Fungsi ke appearance.py
    def update_pet_appearance(self):
        appearance.manage_pet_appearance(self)

    def animate_scale_step(self, size):
        old_bottom = self.geometry().bottom()
        self.resize(size)
        new_geo = self.geometry()
        new_geo.moveBottom(old_bottom)
        self.setGeometry(new_geo)

    def finalize_scale(self):
        old_bottom = self.geometry().bottom()
        self.movie.setScaledSize(QSize(self.target_w, self.target_h))
        self.adjustSize()
        new_geo = self.geometry()
        new_geo.moveBottom(old_bottom)
        self.setGeometry(new_geo)

    def handle_physical_movement(self):
        move_pet(self)

    def goose_disturbance_action(self):
        trigger_disturbance(self)

    def restore_system(self):
        if not self.is_clone and hasattr(self, 'clones'):
            for c in self.clones: c.close()
            self.clones.clear()

    # Event Handlers GUI (Mouse click, drag, close)
    def mousePressEvent(self, event):
        if event.button() == Qt.MouseButton.LeftButton:
            self.drag_position = event.globalPosition().toPoint() - self.frameGeometry().topLeft()
            event.accept()

    def mouseMoveEvent(self, event):
        if event.buttons() == Qt.MouseButton.LeftButton and self.drag_position:
            self.move(event.globalPosition().toPoint() - self.drag_position)
            event.accept()

    def mouseDoubleClickEvent(self, event):
        if event.button() == Qt.MouseButton.LeftButton and not self.is_clone:
            from dashboard import DashboardWindow
            if not hasattr(self, 'dashboard_window') or self.dashboard_window is None:
                self.dashboard_window = DashboardWindow(self)
            self.dashboard_window.show()
            self.dashboard_window.raise_()
            event.accept()

    def closeEvent(self, event):
        if hasattr(self, 'llm_thread') and self.llm_thread is not None:
            self.llm_thread.quit()
            self.llm_thread.wait()
        event.accept()