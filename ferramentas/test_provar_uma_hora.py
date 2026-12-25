import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import provar_uma_hora as p  # noqa: E402


def test_dificuldade():
    def linha(k, v):
        return f"SetPrivateProfileString('Game Options','{k}','{v}')\n"
    assert p.pior(linha("Difficulty Level", 5) + linha("Suppress Extra Difficulty Damage", 0))
    assert not p.pior(linha("Difficulty Level", 3))
    assert not p.pior(linha("Difficulty Level", 5) + linha("Suppress Extra Difficulty Damage", 1))


def test_uma_hora_passa_por_todos_os_jogos():
    fs = p.fases(60)
    assert sum(ms for ms, _ in fs) >= 60 * 60000
    texto = " ".join(x for _, x in fs)
    assert all(a in texto for a in p.AREAS)
    assert texto.count("uvLog('luta ") == p.voltas(60) == 72
