"""Tela de login com alternância entre papel aluno e professor."""
from PyQt6.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QLabel,
    QLineEdit, QPushButton, QFrame, QMessageBox,
)
from PyQt6.QtCore import Qt
from PyQt6.QtWidgets import QGraphicsDropShadowEffect
from PyQt6.QtGui import QColor

import logic.auth as auth


# SVG do frasco de laboratório como texto Unicode simplificado
_FLASK_GLYPH = '⚗'


class LoginScreen(QWidget):
    def __init__(self, main_window):
        super().__init__(main_window)
        self.main_window = main_window
        self._role = 'aluno'
        self.setAutoFillBackground(False)
        self._setup_ui()

    # ------------------------------------------------------------------ #
    #  UI                                                                  #
    # ------------------------------------------------------------------ #
    def _setup_ui(self):
        root = QVBoxLayout(self)
        root.setContentsMargins(0, 0, 0, 0)
        root.setAlignment(Qt.AlignmentFlag.AlignCenter)

        outer = QWidget()
        outer.setFixedWidth(400)
        outer.setStyleSheet('background:transparent;')
        root.addWidget(outer, alignment=Qt.AlignmentFlag.AlignCenter)

        col = QVBoxLayout(outer)
        col.setContentsMargins(0, 0, 0, 0)
        col.setSpacing(0)

        col.addWidget(self._build_hero())
        col.addSpacing(16)
        col.addWidget(self._build_card())
        col.addSpacing(12)

        note = QLabel('Centro Paula Souza · Escola Técnica Estadual')
        note.setAlignment(Qt.AlignmentFlag.AlignCenter)
        note.setStyleSheet('background:transparent;color:#A8A29E;font-size:10px;')
        col.addWidget(note)

    def _build_hero(self) -> QWidget:
        wrap = QWidget()
        wrap.setStyleSheet('background:transparent;')
        col = QVBoxLayout(wrap)
        col.setContentsMargins(0, 0, 0, 0)
        col.setAlignment(Qt.AlignmentFlag.AlignHCenter)
        col.setSpacing(8)

        logo = QFrame()
        logo.setFixedSize(68, 68)
        logo.setStyleSheet(
            'QFrame { background:#C8001E; border-radius:18px; border:none; }'
        )
        glyph = QLabel(_FLASK_GLYPH)
        glyph.setAlignment(Qt.AlignmentFlag.AlignCenter)
        glyph.setStyleSheet('color:white;font-size:28px;background:transparent;')
        QVBoxLayout(logo).addWidget(glyph)
        shadow = QGraphicsDropShadowEffect(logo)
        shadow.setBlurRadius(28)
        shadow.setOffset(0, 8)
        shadow.setColor(QColor(200, 0, 30, 71))
        logo.setGraphicsEffect(shadow)

        title = QLabel()
        title.setText('<span style="color:#1C1917;">Lab</span>'
                      '<span style="color:#C8001E;font-style:italic;">Quiz</span>')
        title.setTextFormat(Qt.TextFormat.RichText)
        title.setAlignment(Qt.AlignmentFlag.AlignCenter)
        title.setStyleSheet(
            "background:transparent;"
            "font-family:'Playfair Display','Georgia',serif;"
            "font-size:42px;font-weight:900;letter-spacing:-1.5px;"
        )

        badge = QLabel('⬤  Etec Júlio de Mesquita · Química')
        badge.setAlignment(Qt.AlignmentFlag.AlignCenter)
        badge.setStyleSheet(
            'background:white;color:#A8A29E;border-radius:99px;'
            'padding:4px 14px;font-size:10px;font-weight:500;'
            'border:1px solid #E8E2D8;'
        )

        col.addWidget(logo, alignment=Qt.AlignmentFlag.AlignHCenter)
        col.addWidget(title)
        col.addWidget(badge, alignment=Qt.AlignmentFlag.AlignHCenter)
        return wrap

    def _build_card(self) -> QFrame:
        card = QFrame()
        card.setStyleSheet(
            'QFrame { background:white; border-radius:20px;'
            ' border:1px solid #E8E2D8; }'
        )
        shadow = QGraphicsDropShadowEffect(card)
        shadow.setBlurRadius(32)
        shadow.setOffset(0, 8)
        shadow.setColor(QColor(28, 25, 23, 26))
        card.setGraphicsEffect(shadow)

        col = QVBoxLayout(card)
        col.setContentsMargins(24, 24, 24, 24)
        col.setSpacing(14)

        # Role tabs
        col.addWidget(self._build_role_tabs())

        # Username field
        col.addWidget(self._field('USUÁRIO'))
        self._username = QLineEdit()
        self._username.setPlaceholderText('Ex: joao.silva')
        self._username.setMinimumHeight(40)
        col.addWidget(self._username)

        # Password field
        col.addWidget(self._field('SENHA'))
        self._password = QLineEdit()
        self._password.setEchoMode(QLineEdit.EchoMode.Password)
        self._password.setPlaceholderText('••••••••')
        self._password.setMinimumHeight(40)
        self._password.returnPressed.connect(self._do_login)
        col.addWidget(self._password)

        # Login button
        btn = QPushButton('Entrar  →')
        btn.setObjectName('btnRed')
        btn.setMinimumHeight(44)
        btn.setCursor(Qt.CursorShape.PointingHandCursor)
        btn.clicked.connect(self._do_login)
        col.addWidget(btn)

        return card

    def _field(self, text: str) -> QLabel:
        lbl = QLabel(text)
        lbl.setStyleSheet(
            'background:transparent;color:#A8A29E;'
            'font-size:10px;font-weight:700;letter-spacing:0.4px;'
        )
        return lbl

    def _build_role_tabs(self) -> QFrame:
        wrap = QFrame()
        wrap.setStyleSheet(
            'QFrame { background:#F5F1EB; border-radius:10px; border:none; }'
        )
        row = QHBoxLayout(wrap)
        row.setContentsMargins(4, 4, 4, 4)
        row.setSpacing(4)

        self._tab_aluno = self._role_btn('Aluno', 'aluno')
        self._tab_prof  = self._role_btn('Professor', 'professor')
        self._tab_aluno.setProperty('active', True)
        self._tab_aluno.style().unpolish(self._tab_aluno)
        self._tab_aluno.style().polish(self._tab_aluno)

        row.addWidget(self._tab_aluno)
        row.addWidget(self._tab_prof)
        return wrap

    def _role_btn(self, label: str, role: str) -> QPushButton:
        btn = QPushButton(label)
        btn.setCheckable(True)
        btn.setChecked(role == 'aluno')
        btn.setCursor(Qt.CursorShape.PointingHandCursor)
        btn.setMinimumHeight(34)
        btn.setStyleSheet(self._tab_style(role == 'aluno'))
        btn.clicked.connect(lambda: self._select_role(role))
        return btn

    @staticmethod
    def _tab_style(active: bool) -> str:
        if active:
            return (
                'QPushButton { background:white; border-radius:7px; border:none;'
                ' color:#1C1917; font-weight:600; font-size:12px; }'
            )
        return (
            'QPushButton { background:transparent; border:none;'
            ' color:#A8A29E; font-weight:500; font-size:12px; }'
            ' QPushButton:hover { color:#44403C; }'
        )

    def _select_role(self, role: str):
        self._role = role
        self._tab_aluno.setStyleSheet(self._tab_style(role == 'aluno'))
        self._tab_prof.setStyleSheet(self._tab_style(role == 'professor'))

    # ------------------------------------------------------------------ #
    #  Logic                                                               #
    # ------------------------------------------------------------------ #
    def _do_login(self):
        username = self._username.text().strip()
        password = self._password.text()

        if not username or not password:
            QMessageBox.warning(self, 'Atenção', 'Preencha usuário e senha.')
            return

        try:
            user = auth.login(username, password)
        except ValueError as e:
            QMessageBox.warning(self, 'Falha no login', str(e))
            return
        except Exception as e:
            QMessageBox.critical(self, 'Erro de conexão',
                                 f'Não foi possível conectar ao banco de dados.\n\n{e}')
            return

        # Verifica se o papel bate com o selecionado
        if user['role'] != self._role:
            QMessageBox.warning(
                self, 'Papel incorreto',
                f'Este usuário é "{user["role"]}", mas a aba "{self._role}" foi selecionada.'
            )
            auth.logout()
            return

        self._password.clear()
        self.main_window.show_home()
