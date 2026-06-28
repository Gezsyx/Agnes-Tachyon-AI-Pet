import sys
from PyQt6.QtWidgets import QApplication
import database
from pet import DesktopPet

def main():
    database.init_db()
    app = QApplication(sys.argv)
    
    # Mencegah penutupan program utama saat window dashboard ditutup
    app.setQuitOnLastWindowClosed(False)
    
    pet = DesktopPet()
    pet.show()
    sys.exit(app.exec())

if __name__ == "__main__":
    main()