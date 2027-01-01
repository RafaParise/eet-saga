"""Nome de variavel montado com outra (~%uv_l%uv_t%%~): se alguem do mod usa a parte do comeco (uv_l) como variavel, o WeiDU troca essa e o resto vira lixo no texto.
Foi assim que "uvsper2 sper04uv_t%%" entrou em 10 descricoes de classe, da leva 18 a 21 (01/01/2027). Use (AT ~%n%~), $vetor(~%n%~) ou um comeco que ninguem usa."""
import re
from pathlib import Path

MODS = Path(__file__).resolve().parent.parent / "mods"
COMPOSTO = re.compile(r"%([A-Za-z]\w*)%(\w+)%%")
POSTA = r"(?:SPRINT|SET|FOR_EACH|=>|READ_\w+ \S+|ACTION_GET_STRREF \S+|COUNT_\w+|\bFOR \()\s*~?%s\b"


def compostos(texto):
    return {m[1] for x in texto.splitlines() for m in COMPOSTO.finditer(x.split("//")[0]) if not m[0].startswith(("%WNL", "%MNL", "%LNL", "%TAB")) and m[2] not in ("WNL", "MNL", "LNL", "TAB")}


def test_ninguem_usa_o_comeco_do_nome_composto():
    textos = {p: p.read_text(encoding="utf-8", errors="replace") for e in ("*.tp2", "*.tpa", "*.tph") for p in MODS.rglob(e)}
    tudo = "\n".join(textos.values())
    # %a%%b% (dois valores colados) tambem casa com %a%...; so interessa o que a frase escreve grudado: %a%b%%
    ruins = {(p.name, v) for p, t in textos.items() for v in compostos(t) if re.search(POSTA.replace("%s", re.escape(v)), tudo)}
    assert not ruins, ruins


def test_acha_o_caso_de_01_01():
    assert compostos("  OUTER_SPRINT uv_linha EVAL ~%uv_l%uv_t%%~") == {"uv_l"}
    assert compostos("  OUTER_SPRINT x ~%comeco%%novo%~ ~%a%%b%%c%~ // ~%uv_l%uv_t%%~") == set()
