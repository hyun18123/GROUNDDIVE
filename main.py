"""GROUNDDIVE desktop application entry point."""
import sys

from PySide6.QtWidgets import QApplication

from interface.main_window import MainWindow


def main() -> int:
    app = QApplication(sys.argv)
    app.setApplicationName("GROUNDDIVE")
    app.setOrganizationName("GROUNDDIVE")
    window = MainWindow()
    window.show()
    return app.exec()


if __name__ == "__main__":
    raise SystemExit(main())
