"""
LabQuiz — Ponto de entrada da aplicação.
ETEC Júlio de Mesquita · Química Geral e Experimental
"""
import sys
from PyQt6.QtWidgets import QApplication
from PyQt6.QtGui import QFontDatabase
from ui.main_window import MainWindow


def load_fonts():
    """Carrega as fontes customizadas da pasta assets/fonts/."""
    fonts = [
        'assets/fonts/PlayfairDisplay-Bold.ttf',
        'assets/fonts/PlayfairDisplay-Black.ttf',
        'assets/fonts/PlayfairDisplay-BoldItalic.ttf',
        'assets/fonts/Inter-Regular.ttf',
        'assets/fonts/Inter-Medium.ttf',
        'assets/fonts/Inter-SemiBold.ttf',
    ]
    for font_path in fonts:
        result = QFontDatabase.addApplicationFont(font_path)
        if result == -1:
            print(f'[AVISO] Fonte não encontrada: {font_path}')


def main():
    app = QApplication(sys.argv)
    app.setApplicationName('LabQuiz')
    app.setOrganizationName('ETEC Júlio de Mesquita')

    load_fonts()

    window = MainWindow()
    window.show()

    sys.exit(app.exec())


if __name__ == '__main__':
    main()
