"""Janela principal — AppContainer (fundo) + QStackedWidget gerenciando todas as telas."""
import os
from PyQt6.QtWidgets import QMainWindow, QStackedWidget, QVBoxLayout, QMessageBox
from PyQt6.QtCore import Qt

import logic.game as game
from ui.widgets.background_widget import BackgroundWidget
from ui.screens.login_screen import LoginScreen
from ui.screens.home_screen import HomeScreen
from ui.screens.game_screen import GameScreen
from ui.screens.result_screen import ResultScreen
from ui.screens.teacher.teacher_panel import TeacherPanel


# ── Índices do QStackedWidget ────────────────────────────────────────────────
_LOGIN   = 0
_HOME    = 1
_GAME    = 2
_RESULT  = 3
_TEACHER = 4


class AppContainer(BackgroundWidget):
    """BackgroundWidget que contém o QStackedWidget com todas as telas."""

    def __init__(self, parent=None):
        super().__init__(parent)
        layout = QVBoxLayout(self)
        layout.setContentsMargins(0, 0, 0, 0)
        layout.setSpacing(0)

        self.stack = QStackedWidget(self)
        self.stack.setAutoFillBackground(False)
        layout.addWidget(self.stack)


class MainWindow(QMainWindow):
    def __init__(self):
        super().__init__()
        self.setWindowTitle('LabQuiz — Etec Júlio de Mesquita')
        self.setMinimumSize(1024, 680)
        self.resize(1280, 800)

        self._current_difficulty: str = 'facil'

        # Container + stack
        self._container = AppContainer(self)
        self.setCentralWidget(self._container)
        self._stack = self._container.stack

        # Load QSS
        self._apply_styles()

        # Build screens
        self._login   = LoginScreen(self)
        self._home    = HomeScreen(self)
        self._game    = GameScreen(self)
        self._result  = ResultScreen(self)
        self._teacher = TeacherPanel(self)

        self._stack.addWidget(self._login)    # 0
        self._stack.addWidget(self._home)     # 1
        self._stack.addWidget(self._game)     # 2
        self._stack.addWidget(self._result)   # 3
        self._stack.addWidget(self._teacher)  # 4

        self.show_login()

    # ------------------------------------------------------------------ #
    #  Navigation API (called by screens)                                  #
    # ------------------------------------------------------------------ #
    def show_login(self):
        self._stack.setCurrentIndex(_LOGIN)

    def show_home(self):
        self._home.refresh()
        self._stack.setCurrentIndex(_HOME)

    def start_game(self, difficulty: str):
        self._current_difficulty = difficulty
        try:
            questions = game.start_game(difficulty)
        except RuntimeError as e:
            QMessageBox.warning(self, 'Erro', str(e))
            return
        except Exception as e:
            QMessageBox.critical(self, 'Erro de conexão',
                                 f'Não foi possível carregar questões.\n{e}')
            return

        if not questions:
            QMessageBox.information(
                self, 'Sem questões',
                f'Não há questões disponíveis para o nível selecionado.\n'
                f'Peça à professora para adicionar questões no painel.'
            )
            return

        self._questions = questions
        self._stack.setCurrentIndex(_GAME)
        self._game.start_game(difficulty, questions)

    def next_question(self):
        """Avança para a próxima questão ou finaliza a partida."""
        session = game.get_session()
        if not session:
            self.show_home()
            return

        # Count answered so far: compare questions loaded vs answered
        questions = self._questions
        current_idx = getattr(self._game, '_q_index', 0)
        next_idx = current_idx + 1

        if next_idx < len(questions):
            self._game.load_question(questions[next_idx], next_idx)
        else:
            try:
                result = game.end_game()
            except Exception:
                result = {'score': 0, 'correct': 0, 'wrong': 0,
                          'difficulty': self._current_difficulty}
            self._result.show_result(result)
            self._stack.setCurrentIndex(_RESULT)

    def replay_game(self):
        self.start_game(self._current_difficulty)

    def show_teacher(self):
        self._teacher.refresh()
        self._stack.setCurrentIndex(_TEACHER)

    # ------------------------------------------------------------------ #
    #  Styles                                                              #
    # ------------------------------------------------------------------ #
    def _apply_styles(self):
        qss_parts = []
        qss_files = [
            os.path.join('ui', 'styles', 'qss', 'global.qss'),
            os.path.join('ui', 'styles', 'qss', 'buttons.qss'),
            os.path.join('ui', 'styles', 'qss', 'inputs.qss'),
            os.path.join('ui', 'styles', 'qss', 'tables.qss'),
        ]
        for path in qss_files:
            try:
                with open(path, 'r', encoding='utf-8') as f:
                    qss_parts.append(f.read())
            except FileNotFoundError:
                pass
        if qss_parts:
            self.setStyleSheet('\n'.join(qss_parts))
