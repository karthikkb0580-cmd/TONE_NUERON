import sys

from PySide6.QtWidgets import QApplication

from desktop_app.mascot.window import MascotWindow

def main():
    app = QApplication(sys.argv)
    app.setApplicationName("NEMU Desktop Diagnostic")

    window = MascotWindow()
    window.show()

    return app.exec()

if __name__ == "__main__":
    sys.exit(main())
