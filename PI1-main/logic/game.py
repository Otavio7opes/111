"""
Lógica da partida — inicia sessão, processa respostas, finaliza.
"""
from database.queries.game_queries import (
    get_random_questions,
    create_session,
    save_answer,
    finish_session,
    save_hint_used,
)
from logic.scoring import calculate_points
from logic.auth import get_current_user


_session: dict | None = None
_last_difficulty: str = 'facil'


def start_game(difficulty: str) -> list[dict]:
    """Inicia uma nova partida. Retorna lista de 5 questões."""
    global _session, _last_difficulty

    user = get_current_user()
    if not user:
        raise RuntimeError('Nenhum usuário logado.')

    _last_difficulty = difficulty
    questions = get_random_questions(difficulty, n=5)
    session_id = create_session(user['id'], difficulty)

    _session = {
        'id':         session_id,
        'difficulty': difficulty,
        'questions':  questions,
        'score':      0,
        'correct':    0,
        'wrong':      0,
    }

    return questions


def submit_answer(
    question_id: int,
    chosen_option_id: int | None,
    time_taken: int,
    used_hint: bool,
    used_eliminate: bool,
) -> int:
    """
    Processa a resposta do aluno.
    chosen_option_id=None significa tempo esgotado.
    Retorna pontos ganhos (0 se errou ou tempo esgotado).
    """
    if not _session:
        raise RuntimeError('Nenhuma partida em andamento.')

    question = next(q for q in _session['questions'] if q['id'] == question_id)
    correct_option = next(o for o in question['options'] if o['is_correct'])
    is_correct = (chosen_option_id is not None) and (chosen_option_id == correct_option['id'])

    points = 0
    if is_correct:
        points = calculate_points(
            difficulty=_session['difficulty'],
            time_taken=time_taken,
            used_hint=used_hint,
            used_eliminate=used_eliminate,
        )
        _session['score']   += points
        _session['correct'] += 1
    else:
        _session['wrong'] += 1

    save_answer(
        session_id=_session['id'],
        question_id=question_id,
        chosen_option=chosen_option_id,
        is_correct=is_correct,
        time_taken=time_taken,
        points=points,
    )

    return points


def record_hint(question_id: int, hint_type: str) -> None:
    """Registra uso de ajuda ('eliminate' ou 'dica') no banco."""
    if not _session:
        return
    save_hint_used(_session['id'], question_id, hint_type)


def end_game() -> dict:
    """Finaliza a partida, persiste resultado e limpa a sessão em memória."""
    global _session
    if not _session:
        raise RuntimeError('Nenhuma partida em andamento.')

    finish_session(
        session_id=_session['id'],
        score=_session['score'],
        correct=_session['correct'],
        wrong=_session['wrong'],
    )

    result = {
        'score':      _session['score'],
        'correct':    _session['correct'],
        'wrong':      _session['wrong'],
        'difficulty': _session['difficulty'],
    }

    _session = None
    return result


def get_session() -> dict | None:
    return _session


def get_last_difficulty() -> str:
    return _last_difficulty
