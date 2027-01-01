"""Toda medida citada no docs/CRITERIOS-VERSAO-1.md esta em alguma bateria da final (01/01/2027: 11 nao estavam, e a final podia sair 0 com elas em 1)"""
import re
from pathlib import Path

AQUI = Path(__file__).resolve().parent
CORE = Path.home() / "Projetos/univo-core/entregas-eet"
FORA = {"magias_livro": "o Rafael mandou nao igualar as magias ao livro (26/12/2026)"}


def citadas(md):
    """as medidas da coluna do comando: `nome.py ...` ou `provar_x.py`"""
    linhas = [x.split("|") for x in md.splitlines() if re.match(r"\| P\d", x)]
    return {n for x in linhas for n in re.findall(r"`(\w+)\.py", x[3])}


def faltam(md, baterias):
    """chamada de verdade: linha de comentario nao conta. Bateria em Python chama a prova pelo nome sem provar_"""
    t = "\n".join(x for x in baterias.splitlines() if not x.lstrip().startswith("#"))
    return {n for n in citadas(md) - FORA.keys() if not re.search(rf"(?<!\w){n}\.py", t) and not re.search(rf"""["']{n.removeprefix("provar_")}["']""", t)}


def test_citada_em_bateria():
    md = (AQUI.parent / "docs/CRITERIOS-VERSAO-1.md").read_text(encoding="utf-8")
    nomes = [AQUI / "provar_final.sh", AQUI / "provas_das_regras.py"] + [CORE / f"{n}.py" for n in ("provas_da_final", "provas_da_telemetria", "provas_de_fora")]
    assert len(citadas(md)) > 20
    assert faltam(md, "\n".join(p.read_text(encoding="utf-8") for p in nomes)) == set()


def test_reprova_a_que_ficou_de_fora():
    md = "| Pedido | x | `cabecalho.py` |\n| P1 | sim | `conta.py JOGO`; `provar_luta.py` | 0 `outra.py` |"
    assert citadas(md) == {"conta", "provar_luta"}
    assert faltam(md, "r conta python3 $F/conta.py") == {"provar_luta"}
    assert faltam(md, "# r conta python3 $F/conta.py\nr x python3 $F/conferir_conta.py\n'luta'") == {"conta"}
