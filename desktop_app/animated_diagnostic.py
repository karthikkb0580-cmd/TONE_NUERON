import sys

from PySide6.QtWidgets import QApplication

from desktop_app.core.assets import AssetServer
from desktop_app.mascot.animated_window import AnimatedMascotWindow

def main():
    app = QApplication(sys.argv)
    app.setApplicationName("NEMU 3D Diagnostic")

    assets = AssetServer()
    assets.start()

    try:
        window = AnimatedMascotWindow(assets.url)
        window.show()

        return app.exec()
    finally:
        assets.stop()

if __name__ == "__main__":
    sys.exit(main())
