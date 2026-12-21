"""GROUNDDIVE main window."""
from PySide6.QtCore import QObject, QThread, Signal, Qt
from PySide6.QtGui import QFont
from PySide6.QtWidgets import (
    QFrame,
    QHBoxLayout,
    QLabel,
    QLineEdit,
    QMainWindow,
    QMessageBox,
    QPushButton,
    QScrollArea,
    QSizePolicy,
    QVBoxLayout,
    QWidget,
)

from ai.gemini import GeminiClient


class GeminiWorker(QObject):
    finished = Signal(str)
    failed = Signal(str)

    def __init__(self, prompt: str) -> None:
        super().__init__()
        self.prompt = prompt

    def run(self) -> None:
        try:
            answer = GeminiClient().generate(self.prompt)
            self.finished.emit(answer)
        except Exception as exc:
            self.failed.emit(str(exc))


class MainWindow(QMainWindow):
    def __init__(self) -> None:
        super().__init__()
        self.setWindowTitle("GROUNDDIVE")
        self.resize(1120, 760)
        self.setMinimumSize(820, 600)
        self._thread: QThread | None = None
        self._build_ui()

    def _build_ui(self) -> None:
        self.setStyleSheet("""
            QMainWindow, QWidget#root { background: #101114; color: #f2f3f5; }
            QWidget { color: #f2f3f5; font-family: 'Segoe UI'; font-size: 14px; }
            QFrame#sidebar { background: #17191e; border-right: 1px solid #292c33; }
            QLabel#brand { font-size: 21px; font-weight: 700; letter-spacing: 1px; }
            QLabel#muted { color: #9297a2; }
            QLabel#title { font-size: 25px; font-weight: 650; }
            QLineEdit { background: #1b1e24; border: 1px solid #343842; border-radius: 12px; padding: 14px; selection-background-color: #5965d8; }
            QLineEdit:focus { border: 1px solid #7884ff; }
            QPushButton { background: #6674ee; color: white; border: 0; border-radius: 10px; padding: 11px 17px; font-weight: 600; }
            QPushButton:hover { background: #7884ff; }
            QPushButton:disabled { background: #343844; color: #858a96; }
            QPushButton#nav { background: transparent; color: #c3c6ce; text-align: left; padding: 12px; }
            QPushButton#nav:hover { background: #252832; }
            QScrollArea { border: 0; background: transparent; }
        """)

        root = QWidget()
        root.setObjectName("root")
        outer = QHBoxLayout(root)
        outer.setContentsMargins(0, 0, 0, 0)
        outer.setSpacing(0)

        sidebar = QFrame()
        sidebar.setObjectName("sidebar")
        sidebar.setFixedWidth(220)
        side = QVBoxLayout(sidebar)
        side.setContentsMargins(18, 24, 18, 18)
        side.setSpacing(12)

        brand = QLabel("GROUNDDIVE")
        brand.setObjectName("brand")
        side.addWidget(brand)
        side.addSpacing(24)

        for label in ("＋  새 작업", "◷  작업 기록", "⌘  자동화"):
            button = QPushButton(label)
            button.setObjectName("nav")
            side.addWidget(button)

        side.addStretch()
        settings = QPushButton("⚙  설정")
        settings.setObjectName("nav")
        side.addWidget(settings)
        side.addWidget(QLabel("Gemini 기반 AI 에이전트"))
        outer.addWidget(sidebar)

        content = QWidget()
        layout = QVBoxLayout(content)
        layout.setContentsMargins(34, 25, 34, 28)
        layout.setSpacing(18)

        top = QHBoxLayout()
        status = QLabel("●  준비됨")
        status.setObjectName("muted")
        top.addWidget(status)
        top.addStretch()
        model = QLabel("GEMINI")
        model.setObjectName("muted")
        top.addWidget(model)
        layout.addLayout(top)

        heading = QLabel("무엇을 도와드릴까요?")
        heading.setObjectName("title")
        layout.addWidget(heading)
        subtitle = QLabel("명령을 입력하면 Gemini가 이해하고 답변합니다.")
        subtitle.setObjectName("muted")
        layout.addWidget(subtitle)

        self.scroll = QScrollArea()
        self.scroll.setWidgetResizable(True)
        self.messages = QWidget()
        self.message_layout = QVBoxLayout(self.messages)
        self.message_layout.setContentsMargins(4, 8, 4, 8)
        self.message_layout.setSpacing(14)
        self.message_layout.addStretch()
        self.scroll.setWidget(self.messages)
        layout.addWidget(self.scroll, 1)

        composer = QHBoxLayout()
        self.input = QLineEdit()
        self.input.setPlaceholderText("GROUNDDIVE에 요청할 내용을 입력하세요...")
        self.input.returnPressed.connect(self._send)
        self.send_button = QPushButton("전송")
        self.send_button.clicked.connect(self._send)
        composer.addWidget(self.input, 1)
        composer.addWidget(self.send_button)
        layout.addLayout(composer)

        foot = QLabel("현재 버전은 텍스트 대화만 지원합니다. 컴퓨터 제어는 안전 기능 구현 후 추가됩니다.")
        foot.setObjectName("muted")
        foot.setWordWrap(True)
        layout.addWidget(foot)
        outer.addWidget(content, 1)
        self.setCentralWidget(root)

    def _add_message(self, speaker: str, text: str, user: bool = False) -> None:
        card = QFrame()
        card.setStyleSheet(
            "QFrame { background: %s; border: 1px solid #2b2f38; border-radius: 12px; }"
            % ("#202431" if user else "#191c22")
        )
        box = QVBoxLayout(card)
        box.setContentsMargins(15, 12, 15, 12)
        name = QLabel(speaker)
        name.setStyleSheet("font-weight: 700; color: %s;" % ("#aab3ff" if user else "#a5adba"))
        body = QLabel(text)
        body.setWordWrap(True)
        body.setTextInteractionFlags(Qt.TextInteractionFlag.TextSelectableByMouse)
        body.setSizePolicy(QSizePolicy.Policy.Expanding, QSizePolicy.Policy.Preferred)
        box.addWidget(name)
        box.addWidget(body)
        self.message_layout.insertWidget(self.message_layout.count() - 1, card)
        self.scroll.verticalScrollBar().setValue(self.scroll.verticalScrollBar().maximum())

    def _send(self) -> None:
        prompt = self.input.text().strip()
        if not prompt or self._thread is not None:
            return
        self.input.clear()
        self._add_message("나", prompt, user=True)
        self.send_button.setEnabled(False)
        self.send_button.setText("생각 중...")
        self._thread = QThread(self)
        self._worker = GeminiWorker(prompt)
        self._worker.moveToThread(self._thread)
        self._thread.started.connect(self._worker.run)
        self._worker.finished.connect(self._on_answer)
        self._worker.failed.connect(self._on_error)
        self._worker.finished.connect(self._thread.quit)
        self._worker.failed.connect(self._thread.quit)
        self._thread.finished.connect(self._thread.deleteLater)
        self._thread.finished.connect(self._cleanup_worker)
        self._thread.start()

    def _restore_send(self) -> None:
        self.send_button.setEnabled(True)
        self.send_button.setText("전송")

    def _on_answer(self, answer: str) -> None:
        self._add_message("GROUNDDIVE", answer)

    def _on_error(self, error: str) -> None:
        self._add_message("오류", error)

    def _cleanup_worker(self) -> None:
        self._worker.deleteLater()
        self._thread = None
        self._restore_send()
