import ctypes
import sys

from PySide6.QtWidgets import QApplication

from desktop_app.core.assets import AssetServer
from desktop_app.mascot.animated_window import AnimatedMascotWindow


def main():
    if sys.platform == "win32":
        try:
            ctypes.windll.user32.SetProcessDpiAwarenessContext(
                ctypes.c_void_p(-4)
            )
        except Exception:
            pass

    app = QApplication(sys.argv)
    app.setApplicationName("NEMU Desktop Mascot")

    assets = AssetServer()
    assets.start()

    try:
        window = AnimatedMascotWindow(assets.url)
        window.show()
        window.raise_()

        return app.exec()
    finally:
        assets.stop()


if __name__ == "__main__":
    sys.exit(main())
