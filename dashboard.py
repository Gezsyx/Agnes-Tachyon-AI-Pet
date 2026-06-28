from PyQt6.QtCore import Qt, QTimer
from PyQt6.QtWidgets import QWidget, QVBoxLayout, QHBoxLayout, QLabel, QLineEdit, QPushButton, QMessageBox, QProgressBar, QTextEdit 
import database
from ai_worker import LLMWorker

class DashboardWindow(QWidget):
    def __init__(self, pet_instance):
        super().__init__()
        self.pet_instance = pet_instance 
        
        self.setWindowTitle("Control Center - Screen Time Tachyon")
        self.resize(450, 680) 
        
        self.setStyleSheet("""
            QWidget {
                background-color: #ffffff;
                font-family: 'Segoe UI', Helvetica, Arial, sans-serif;
                color: #2c3e50;
            }
            QLabel { font-size: 13px; }
            QLineEdit {
                border: 2px solid #bdc3c7;
                border-radius: 6px;
                padding: 6px;
                background-color: #f8f9fa;
                font-size: 14px;
            }
            QLineEdit:focus { border: 2px solid #3498db; }
            QPushButton {
                background-color: #3498db;
                color: white;
                border: none;
                border-radius: 6px;
                padding: 8px 15px;
                font-weight: bold;
                font-size: 13px;
            }
            QPushButton:hover { background-color: #2980b9; }
            QPushButton:disabled { background-color: #95a5a6; color: #ecf0f1; }
            QProgressBar {
                border: none;
                background-color: #ecf0f1;
                border-radius: 8px;
                text-align: center;
                height: 25px;
                color: #2c3e50;
                font-weight: bold;
                font-size: 11px;
            }
            QTextEdit {
                border: 2px solid #e2e8f0;
                border-radius: 8px;
                padding: 10px;
                background-color: #f8f9fa;
                font-size: 12px;
                line-height: 150%;
            }
        """)
        
        layout = QVBoxLayout()
        layout.setContentsMargins(20, 20, 20, 20)
        layout.setSpacing(15)
        
        self.title_label = QLabel("📊 Distribusi Waktu Layar")
        self.title_label.setStyleSheet("font-size: 20px; font-weight: bold; color: #2c3e50;")
        layout.addWidget(self.title_label)
        
        self.state_label = QLabel("Status AI saat ini: NORMAL")
        self.state_label.setStyleSheet("font-size: 12px; font-weight: bold; color: #7f8c8d; background-color: #f1f2f6; padding: 5px; border-radius: 4px;")
        layout.addWidget(self.state_label)
        
        self.today_label = QLabel("Total Penggunaan: 0 Menit")
        self.today_label.setStyleSheet("font-size: 15px; font-weight: bold; color: #34495e;")
        layout.addWidget(self.today_label)
        
        layout.addWidget(QLabel("💼 **Aplikasi Produktif:**"))
        self.prod_bar = QProgressBar()
        self.prod_bar.setStyleSheet("QProgressBar::chunk { background-color: #2ecc71; border-radius: 8px; }")
        layout.addWidget(self.prod_bar)
        
        layout.addWidget(QLabel("🎮 **Aplikasi Hiburan / Sosmed:**"))
        self.unprod_bar = QProgressBar()
        self.unprod_bar.setStyleSheet("QProgressBar::chunk { background-color: #e74c3c; border-radius: 8px; }")
        layout.addWidget(self.unprod_bar)
        
        layout.addWidget(QLabel("\n📈 **Histori Total 7 Hari Terakhir:**"))
        self.stats_box = QLabel()
        self.stats_box.setStyleSheet("font-family: 'Courier New', monospace; background-color: #f8f9fa; padding: 12px; border: 1px solid #e2e8f0; border-radius: 6px; font-size: 12px;")
        layout.addWidget(self.stats_box)
        
        layout.addWidget(QLabel("⚙️ **Atur Batas Waktu Layar harian:**"))
        settings_layout = QHBoxLayout()
        settings_layout.addWidget(QLabel("Durasi (Menit):"))
        
        self.limit_input = QLineEdit()
        settings_layout.addWidget(self.limit_input)
        
        save_btn = QPushButton("Terapkan")
        save_btn.clicked.connect(self.save_settings)
        settings_layout.addWidget(save_btn)
        layout.addLayout(settings_layout)

        layout.addWidget(QLabel("\n🤖 **Rapor Analisis AI Mingguan:**"))
        self.report_button = QPushButton("📊 Minta Rapor Evaluasi AI Mingguan", self)
        self.report_button.setStyleSheet("background-color: #9b59b6; padding: 10px;") 
        self.report_button.clicked.connect(self.generate_weekly_report_with_ai)
        layout.addWidget(self.report_button) 

        self.report_display = QTextEdit(self)
        self.report_display.setReadOnly(True)
        self.report_display.setPlaceholderText("Hasil analisis mendalam kebiasaan menatap layarmu seminggu terakhir akan diproses di sini...")
        layout.addWidget(self.report_display)
        
        self.setLayout(layout)
        self.update_live_data()
        
        self.refresh_timer = QTimer(self)
        self.refresh_timer.timeout.connect(self.update_live_data)
        self.refresh_timer.start(1000)

    def update_live_data(self):
        prod_mins = self.pet_instance.productive_seconds // 60
        unprod_mins = self.pet_instance.unproductive_seconds // 60
        total_mins = self.pet_instance.today_seconds // 60
        total_seconds = self.pet_instance.today_seconds
        
        self.today_label.setText(f"Total Penggunaan Hari Ini: {total_mins} Menit")
        self.state_label.setText(f"Status Pikiran AI: {self.pet_instance.current_state}")
        
        if not self.limit_input.hasFocus():
            self.limit_input.setText(str(self.pet_instance.limit_seconds // 60))

        if total_seconds > 0:
            self.prod_bar.setMaximum(total_seconds)
            self.prod_bar.setValue(self.pet_instance.productive_seconds)
            self.prod_bar.setFormat(f"{prod_mins}m ({(self.pet_instance.productive_seconds / total_seconds) * 100:.1f}%) ")
            
            self.unprod_bar.setMaximum(total_seconds)
            self.unprod_bar.setValue(self.pet_instance.unproductive_seconds)
            self.unprod_bar.setFormat(f"{unprod_mins}m ({(self.pet_instance.unproductive_seconds / total_seconds) * 100:.1f}%) ")
        else:
            self.prod_bar.setMaximum(100); self.prod_bar.setValue(0)
            self.unprod_bar.setMaximum(100); self.unprod_bar.setValue(0)
            
        raw_data = database.get_weekly_stats()
        chart_text = ""
        has_data = False
        for date_str, prod_sec, unprod_sec in raw_data:
            has_data = True
            t_mins = (prod_sec + unprod_sec) // 60
            bars = "█" * max(1, (t_mins // 30))
            chart_text += f"{date_str[5:]} | {bars:<10} ({t_mins}m)\n"
        self.stats_box.setText(chart_text if has_data else "Belum ada rekaman histori.")

    def save_settings(self):
        try:
            new_mins = int(self.limit_input.text())
            if new_mins <= 0: raise ValueError
            database.update_limit_setting(new_mins)
            self.pet_instance.limit_seconds = new_mins * 60
            QMessageBox.information(self, "Berhasil", f"Batas waktu diperbarui menjadi {new_mins} menit!")
        except ValueError:
            QMessageBox.critical(self, "Gagal", "Silakan masukkan angka menit yang valid!")

    def generate_weekly_report_with_ai(self):
        self.report_button.setEnabled(False)
        self.report_display.setText("Tachyon sedang membaca laporan mingguan kamu Harap tunggu sebentar...")
        
        weekly_data_logs = database.get_weekly_summary_text()
        
        instruction_prompt = f"""
        Kamu adalah Konsultan Produktivitas Digital profesional. Analisis data riwayat screen-time pengguna berikut:
        {weekly_data_logs}
        
        Berikan evaluasi komprehensif berformat rapi dengan struktur bullet points:
        1. Ringkasan Performa Manajemen Waktu (Hari apa yang paling fokus, kapan yang paling hancur oleh distraksi).
        2. Dampak Kesehatan Pola Layar (Bahaya fisik/mental berdasarkan jam duduk mereka).
        3. 2 Solusi Rencana Taktis Konkret untuk perbaikan minggu depan.
        4. Beritahu pengguna tentang perasaanmu terhadap aktivitas pengguna.
        
        Gunakan gaya bahasa santai anak muda Indonesia, informatif, dan batasi panjang teks maksimal 3 paragraf.
        """
        
        self.report_worker = LLMWorker(instruction_prompt)
        self.report_worker.response_ready.connect(self.display_report_result)
        self.report_worker.start()

    def display_report_result(self, report_text):
        self.report_display.setText(report_text)
        self.report_button.setEnabled(True)