"""Tela principal com hero strip, cards de dificuldade e acesso ao painel do professor."""
from PyQt6.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QLabel,
    QPushButton, QFrame, QScrollArea, QMessageBox,
)
from PyQt6.QtCore import Qt

import logic.auth as auth
from database.queries.report_queries import get_student_stats
from ui.widgets.hero_strip import HeroStrip
from ui.widgets.diff_card import DiffCard


class HomeScreen(QWidget):
    def __init__(self, main_window):
        super().__init__(main_window)
        self.main_window = main_window
        self.setAutoFillBackground(False)
        self._setup_ui()

    # ------------------------------------------------------------------ #
    #  UI                                                                  #
    # ------------------------------------------------------------------ #
    def _setup_ui(self):
        root = QVBoxLayout(self)
        root.setContentsMargins(0, 0, 0, 0)
        root.setSpacing(0)

        root.addWidget(self._build_topbar())

        scroll = QScrollArea()
        scroll.setWidgetResizable(True)
        scroll.setFrameShape(QFrame.Shape.NoFrame)
        scroll.setStyleSheet('background:transparent;')

        content = QWidget()
        content.setStyleSheet('background:transparent;')
        scroll.setWidget(content)

        body = QVBoxLayout(content)
        body.setContentsMargins(32, 24, 32, 32)
        body.setSpacing(0)

        # Hero strip
        self._hero = HeroStrip()
        body.addWidget(self._hero)
        body.addSpacing(24)

        # Section header
        sec_row = QHBoxLayout()
        sec_title = QLabel('Escolher nível')
        sec_title.setStyleSheet(
            "background:transparent;color:#1C1917;"
            "font-family:'Playfair Display','Georgia',serif;"
            "font-size:20px;font-weight:700;letter-spacing:-0.3px;"
        )
        sec_meta = QLabel('5 questões por partida')
        sec_meta.setStyleSheet('background:transparent;color:#A8A29E;font-size:11px;')
        sec_row.addWidget(sec_title)
        sec_row.addStretch()
        sec_row.addWidget(sec_meta)
        body.addLayout(sec_row)
        body.addSpacing(12)

        # Difficulty cards grid
        cards_row = QHBoxLayout()
        cards_row.setSpacing(12)
        for key in ('facil', 'medio', 'dificil'):
            card = DiffCard(key)
            card.clicked.connect(self._start_game)
            cards_row.addWidget(card)
        body.addLayout(cards_row)

        # Teacher panel button (hidden unless professor)
        body.addSpacing(28)
        self._teacher_wrap = QWidget()
        self._teacher_wrap.setStyleSheet('background:transparent;')
        self._teacher_wrap.hide()
        t_layout = QVBoxLayout(self._teacher_wrap)
        t_layout.setContentsMargins(0, 0, 0, 0)
        t_layout.setSpacing(8)

        t_title = QLabel('Painel do Professor')
        t_title.setStyleSheet(
            "background:transparent;color:#1C1917;"
            "font-family:'Playfair Display','Georgia',serif;"
            "font-size:20px;font-weight:700;"
        )
        t_btn = QPushButton('Abrir painel  →')
        t_btn.setObjectName('btnTeal')
        t_btn.setFixedHeight(42)
        t_btn.setFixedWidth(180)
        t_btn.setCursor(Qt.CursorShape.PointingHandCursor)
        t_btn.clicked.connect(self.main_window.show_teacher)
        t_layout.addWidget(t_title)
        t_layout.addWidget(t_btn)
        body.addWidget(self._teacher_wrap)

        body.addStretch()
        root.addWidget(scroll, 1)

    def _build_topbar(self) -> QFrame:
        bar = QFrame()
        bar.setFixedHeight(56)
        bar.setStyleSheet(
            'QFrame { background:rgba(253,250,246,230);'
            ' border-bottom:1px solid #E8E2D8; border-radius:0; }'
        )
        row = QHBoxLayout(bar)
        row.setContentsMargins(24, 0, 24, 0)

        # Brand
        brand_mark = QFrame()
        brand_mark.setFixedSize(34, 34)
        brand_mark.setStyleSheet(
            'QFrame { background:#C8001E; border-radius:9px; border:none; }'
        )
        bm_lbl = QLabel('⚗')
        bm_lbl.setAlignment(Qt.AlignmentFlag.AlignCenter)
        bm_lbl.setStyleSheet('color:white;font-size:16px;background:transparent;')
        QVBoxLayout(brand_mark).addWidget(bm_lbl)

        brand_text = QVBoxLayout()
        brand_text.setSpacing(0)
        wordmark = QLabel()
        wordmark.setText('<span style="color:#1C1917;font-weight:700;">Lab</span>'
                         '<span style="color:#C8001E;font-style:italic;font-weight:700;">Quiz</span>')
        wordmark.setTextFormat(Qt.TextFormat.RichText)
        wordmark.setStyleSheet(
            "background:transparent;"
            "font-family:'Playfair Display','Georgia',serif;font-size:15px;"
        )
        school = QLabel('Etec Júlio de Mesquita')
        school.setStyleSheet('background:transparent;color:#A8A29E;font-size:9px;')
        brand_text.addWidget(wordmark)
        brand_text.addWidget(school)

        brand_row = QHBoxLayout()
        brand_row.setSpacing(10)
        brand_row.addWidget(brand_mark)
        brand_row.addLayout(brand_text)

        # User tag
        self._user_tag = QLabel('Aluno')
        self._user_tag.setStyleSheet(
            'background:#F5F1EB;color:#44403C;border-radius:99px;'
            'padding:4px 12px;font-size:11px;font-weight:500;'
        )

        # Logout button
        logout_btn = QPushButton('Sair')
        logout_btn.setObjectName('btnIcon')
        logout_btn.setFixedHeight(32)
        logout_btn.setCursor(Qt.CursorShape.PointingHandCursor)
        logout_btn.clicked.connect(self._logout)

        row.addLayout(brand_row)
        row.addStretch()
        row.addWidget(self._user_tag)
        row.addSpacing(8)
        row.addWidget(logout_btn)
        return bar

    # ------------------------------------------------------------------ #
    #  Logic                                                               #
    # ------------------------------------------------------------------ #
    def refresh(self):
        """Atualiza os dados da tela com o usuário logado atual."""
        user = auth.get_current_user()
        if not user:
            return

        name = user.get('full_name') or user.get('username', 'Aluno')
        self._user_tag.setText(name)

        # Stats do herói
        try:
            stats = get_student_stats(user['id'])
            self._hero.refresh(
                name=name,
                total_score=int(stats.get('total_score') or 0),
                avg_accuracy=int(stats.get('avg_accuracy') or 0),
                games=int(stats.get('games') or 0),
            )
        except Exception:
            self._hero.refresh(name=name, total_score=0, avg_accuracy=0, games=0)

        # Mostrar botão do professor apenas para professores
        if user.get('role') == 'professor':
            self._teacher_wrap.show()
        else:
            self._teacher_wrap.hide()

    def _start_game(self, db_key: str):
        self.main_window.start_game(db_key)

    def _logout(self):
        auth.logout()
        self.main_window.show_login()
