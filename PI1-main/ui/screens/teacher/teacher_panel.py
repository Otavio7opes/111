"""Painel do professor: sidebar teal + área principal com QStackedWidget."""
from PyQt6.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QLabel,
    QPushButton, QFrame, QStackedWidget, QScrollArea,
)
from PyQt6.QtCore import Qt

from ui.screens.teacher.performance_view import PerformanceView
from ui.screens.teacher.add_question import AddQuestion
from ui.screens.teacher.manage_questions import ManageQuestions

_PAGES = [
    ('Desempenho da Turma', 0),
    ('Adicionar Questão',   1),
    ('Gerenciar Questões',  2),
]
_GROUPS = {
    0: 'Relatórios',
    1: 'Gestão',
}


class TeacherPanel(QWidget):
    def __init__(self, main_window):
        super().__init__(main_window)
        self.main_window = main_window
        self.setAutoFillBackground(False)
        self._sidebar_btns: list[QPushButton] = []
        self._setup_ui()

    # ------------------------------------------------------------------ #
    #  UI                                                                  #
    # ------------------------------------------------------------------ #
    def _setup_ui(self):
        root = QVBoxLayout(self)
        root.setContentsMargins(0, 0, 0, 0)
        root.setSpacing(0)

        root.addWidget(self._build_topbar())

        body = QHBoxLayout()
        body.setContentsMargins(0, 0, 0, 0)
        body.setSpacing(0)
        body.addWidget(self._build_sidebar())
        body.addWidget(self._build_main(), 1)
        root.addLayout(body, 1)

    def _build_topbar(self) -> QFrame:
        bar = QFrame()
        bar.setFixedHeight(56)
        bar.setStyleSheet(
            'QFrame{background:rgba(253,250,246,230);'
            'border-bottom:1px solid #E8E2D8;border-radius:0;}'
        )
        row = QHBoxLayout(bar)
        row.setContentsMargins(24, 0, 24, 0)

        mark = QFrame()
        mark.setFixedSize(34, 34)
        mark.setStyleSheet('QFrame{background:#C8001E;border-radius:9px;border:none;}')
        ml = QLabel('⚗')
        ml.setAlignment(Qt.AlignmentFlag.AlignCenter)
        ml.setStyleSheet('color:white;font-size:16px;background:transparent;')
        QVBoxLayout(mark).addWidget(ml)

        wm = QLabel()
        wm.setText('<span style="color:#1C1917;font-weight:700;">Lab</span>'
                   '<span style="color:#C8001E;font-style:italic;font-weight:700;">Quiz</span>'
                   '<span style="color:#A8A29E;font-size:12px;"> · Painel do Professor</span>')
        wm.setTextFormat(Qt.TextFormat.RichText)
        wm.setStyleSheet(
            "background:transparent;"
            "font-family:'Playfair Display','Georgia',serif;font-size:15px;"
        )

        back_btn = QPushButton('← Voltar')
        back_btn.setObjectName('btnIcon')
        back_btn.setCursor(Qt.CursorShape.PointingHandCursor)
        back_btn.clicked.connect(self.main_window.show_home)

        row.addWidget(mark)
        row.addSpacing(10)
        row.addWidget(wm)
        row.addStretch()
        row.addWidget(back_btn)
        return bar

    def _build_sidebar(self) -> QFrame:
        sidebar = QFrame()
        sidebar.setFixedWidth(216)
        sidebar.setStyleSheet('QFrame{background:#243438;border:none;border-radius:0;}')

        col = QVBoxLayout(sidebar)
        col.setContentsMargins(0, 16, 0, 16)
        col.setSpacing(0)

        # Groups + items
        items = [
            ('Relatórios', 'Desempenho da Turma', 0),
            (None,         'Adicionar Questão',   1),
            ('Gestão',     'Gerenciar Questões',  2),
        ]
        # We emit a group header before first item with new group
        # Build manually:
        self._add_group_header(col, 'Relatórios')
        self._add_sidebar_btn(col, 'Desempenho da Turma', 0)
        self._add_group_header(col, 'Gestão')
        self._add_sidebar_btn(col, 'Adicionar Questão', 1)
        self._add_sidebar_btn(col, 'Gerenciar Questões', 2)
        col.addStretch()
        return sidebar

    def _add_group_header(self, layout: QVBoxLayout, text: str):
        lbl = QLabel(text.upper())
        lbl.setContentsMargins(18, 8, 18, 2)
        lbl.setStyleSheet(
            'background:transparent;color:rgba(255,255,255,76);'
            'font-size:9px;font-weight:700;letter-spacing:1.2px;'
        )
        layout.addWidget(lbl)

    def _add_sidebar_btn(self, layout: QVBoxLayout, label: str, page_idx: int):
        btn = QPushButton(label)
        btn.setObjectName('sidebarItem')
        btn.setProperty('active', 'false')
        btn.setFixedHeight(40)
        btn.setCursor(Qt.CursorShape.PointingHandCursor)
        btn.clicked.connect(lambda _, i=page_idx: self._switch_page(i))
        self._sidebar_btns.append(btn)
        layout.addWidget(btn)

    def _build_main(self) -> QScrollArea:
        scroll = QScrollArea()
        scroll.setWidgetResizable(True)
        scroll.setFrameShape(QFrame.Shape.NoFrame)
        scroll.setStyleSheet('background:transparent;')

        wrap = QWidget()
        wrap.setStyleSheet('background:transparent;')
        lay = QVBoxLayout(wrap)
        lay.setContentsMargins(24, 20, 24, 24)
        lay.setSpacing(0)

        self._content_stack = QStackedWidget()
        self._content_stack.setStyleSheet('background:transparent;')

        self._perf_view   = PerformanceView()
        self._add_q       = AddQuestion()
        self._manage_q    = ManageQuestions()

        self._content_stack.addWidget(self._perf_view)    # 0
        self._content_stack.addWidget(self._add_q)        # 1
        self._content_stack.addWidget(self._manage_q)     # 2

        lay.addWidget(self._content_stack)
        scroll.setWidget(wrap)
        return scroll

    # ------------------------------------------------------------------ #
    #  Navigation                                                          #
    # ------------------------------------------------------------------ #
    def _switch_page(self, idx: int):
        self._content_stack.setCurrentIndex(idx)
        for i, btn in enumerate(self._sidebar_btns):
            active = 'true' if i == idx else 'false'
            btn.setProperty('active', active)
            # Force style refresh
            btn.style().unpolish(btn)
            btn.style().polish(btn)
        # Refresh data on switch
        if idx == 0:
            self._perf_view.refresh()
        elif idx == 2:
            self._manage_q.refresh()

    def refresh(self):
        """Chamado pelo MainWindow ao entrar no painel."""
        self._switch_page(0)
