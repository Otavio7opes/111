"""
Lógica de cálculo de pontuação.
"""


def calculate_points(
    difficulty: str,
    time_taken: int,
    used_hint: bool,
    used_eliminate: bool
) -> int:
    """
    Calcula os pontos de uma resposta correta.
    Respostas erradas ou por tempo esgotado retornam 0 (tratado externamente).

    Args:
        difficulty:     'facil', 'medio' ou 'dificil'
        time_taken:     segundos gastos para responder
        used_hint:      se a dica foi usada nesta questão
        used_eliminate: se a eliminação foi usada nesta questão

    Returns:
        Pontuação calculada (mínimo 10)
    """
    base = {'facil': 100, 'medio': 150, 'dificil': 200}[difficulty]
    time_limit = {'facil': 25, 'medio': 20, 'dificil': 15}[difficulty]

    # Bônus de velocidade: até +50% se responder em menos da metade do tempo
    speed_ratio = max(0.0, 1.0 - time_taken / time_limit)
    speed_bonus = int(base * 0.5 * speed_ratio)

    # Penalidades por ajudas utilizadas nesta questão
    penalty = 0
    if used_hint:
        penalty += int(base * 0.20)   # -20%
    if used_eliminate:
        penalty += int(base * 0.15)   # -15%

    return max(10, base + speed_bonus - penalty)
