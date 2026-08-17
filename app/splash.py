from __future__ import annotations

from PySide6.QtCore import Qt
from PySide6.QtGui import QIcon, QPixmap
from PySide6.QtWidgets import QApplication, QLabel, QVBoxLayout, QWidget

from .app_paths import resource_path


SLAZANGER_SMT_URL = "https://github.com/Slazanger/SMT"


class PearlSplash(QWidget):
    """Small paint-first startup surface shown while MainWindow is created."""

    def __init__(self, credit_html: str = "") -> None:
        super().__init__(None, Qt.WindowType.SplashScreen | Qt.WindowType.FramelessWindowHint)
        self.setAttribute(Qt.WidgetAttribute.WA_DeleteOnClose, True)
        self.setAttribute(Qt.WidgetAttribute.WA_TranslucentBackground, True)
        self.setWindowOpacity(1.0)
        self.setObjectName("pearlStartupSplash")
        self.setFixedSize(300, 250)
        self.setStyleSheet(
            "QWidget#pearlStartupSplash {"
            " background:transparent; border:0;"
            "}"
            "QLabel { color:#dbe8e0; background:transparent; }"
            "QLabel#splashCredit { color:#8fa197; font-size:9px; }"
            "QLabel#splashCredit a { color:#d8b65a; text-decoration:none; }"
        )

        layout = QVBoxLayout(self)
        layout.setContentsMargins(8, 8, 8, 8)
        layout.setSpacing(10)
        layout.addStretch(1)

        image = QLabel(self)
        image.setAlignment(Qt.AlignmentFlag.AlignCenter)
        splash_path = resource_path("resources", "pearl_splash.png")
        icon_path = resource_path("resources", "pearl.ico")
        if splash_path.exists():
            pixmap = QPixmap(str(splash_path)).scaled(
                180,
                180,
                Qt.AspectRatioMode.KeepAspectRatio,
                Qt.TransformationMode.SmoothTransformation,
            )
            image.setPixmap(pixmap)
        elif icon_path.exists():
            image.setPixmap(QIcon(str(icon_path)).pixmap(180, 180))
        layout.addWidget(image, 0, Qt.AlignmentFlag.AlignCenter)

        credit = QLabel(self)
        credit.setObjectName("splashCredit")
        credit.setAlignment(Qt.AlignmentFlag.AlignCenter)
        credit.setWordWrap(True)
        credit.setTextFormat(Qt.TextFormat.RichText)
        credit.setTextInteractionFlags(Qt.TextInteractionFlag.TextBrowserInteraction)
        credit.setOpenExternalLinks(True)
        credit.setText(
            credit_html
            or (
                '100% created with AI - credits to '
                f'<a href="{SLAZANGER_SMT_URL}">Slazanger</a>, creator of SMT, '
                'which inspired this application'
            )
        )
        layout.addWidget(credit)
        layout.addStretch(1)

    def show_centered(self, app: QApplication) -> None:
        screen = app.primaryScreen()
        if screen is not None:
            area = screen.availableGeometry()
            self.move(
                area.center().x() - self.width() // 2,
                area.center().y() - self.height() // 2,
            )
        self.show()
        self.raise_()
        app.processEvents()
