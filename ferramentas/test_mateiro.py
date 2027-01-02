"""A classe se chama mateiro no jogo inteiro (429 textos da montagem contra 16 com patrulheiro, medido em 01/01/2027): o que o mod escreve na tela usa o mesmo nome."""
import re
from pathlib import Path

MOD = Path(__file__).resolve().parent.parent / "mods/univo_eet"


def visivel(p):
    """as linhas que nao sao comentario, sem os nomes de variavel em maiuscula do duplatela.lua nem a procura pelo texto velho do por_cima.tph"""
    r = []
    for n, x in enumerate(p.read_text("utf-8").splitlines(), 1):
        if re.match(r"\s*(//|--)", x):
            continue
        x = re.sub(r"\bPATRULHEIRO\b", "", x).replace(r"\(Patrulheiro\|Mateiro\)", "")
        if re.search("patrulheir", x, re.I):
            r.append(f"{p.name}:{n}")
    return r


def test_o_mod_diz_mateiro():
    fontes = [p for p in (*(MOD / "lib").rglob("*"), MOD / "tra/pt_br/setup.tra") if p.suffix in (".tph", ".tpa", ".lua", ".menu", ".tra", ".d")]
    assert len(fontes) > 50
    assert not [x for p in fontes for x in visivel(p)]


def test_a_regua_pega_o_nome_velho(tmp_path):
    (tmp_path / "x.tph").write_text("// patrulheiro em comentario\nOUTER_SET a = RESOLVE_STR_REF(~O titulo de patrulheiro~)\nlocal PATRULHEIRO = 12\n", "utf-8")
    assert visivel(tmp_path / "x.tph") == ["x.tph:2"]
