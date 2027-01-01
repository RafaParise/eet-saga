"""nenhuma ferramenta define duas vezes o mesmo nome no topo do arquivo: a segunda apaga a primeira calada (classes_do_livro.py, DESENHO, 30/12/2026)"""
import ast
from collections import Counter
from pathlib import Path


def repetidos(texto, roteiro=False):
    """nomes de topo definidos mais de uma vez; X = f(X) e refinar o mesmo, nao conta. roteiro: so funcao e classe (variavel reusada linha a linha e o normal dele)"""
    nomes = Counter()
    for n in ast.parse(texto).body:
        if isinstance(n, (ast.FunctionDef, ast.ClassDef)):
            nomes[n.name] += 1
        elif isinstance(n, ast.Assign) and not roteiro:
            usa = {x.id for x in ast.walk(n.value) if isinstance(x, ast.Name)}
            nomes.update(a.id for a in n.targets if isinstance(a, ast.Name) and a.id != "_" and a.id not in usa)
    return sorted(k for k, v in nomes.items() if v > 1)


def test_repetidos():
    assert repetidos("A = 1\nA = 2\nB = 1\nB = f(B)\ndef c(): pass\ndef c(): pass\n_ = 1\n_ = 2\n") == ["A", "c"]
    assert repetidos("A = 1\nA = 2\ndef c(): pass\ndef c(): pass\n", roteiro=True) == ["c"]


def test_nenhuma_ferramenta_repete():
    # t_*.py = provas curtas que o univo-core escreve: roteiros, ninguem os importa
    ruins = {p.name: r for p in Path(__file__).parent.rglob("*.py") if (r := repetidos(p.read_text(encoding="utf-8"), p.name.startswith("t_")))}
    assert not ruins, ruins
