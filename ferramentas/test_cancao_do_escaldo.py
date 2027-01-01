"""P391: a Cancao do Escaldo (uvbars, componente 1100) abre a cancao cujos numeros saem do Canto de guerra (componente 2190). Mudou o canto, o texto da habilidade tem de mudar junto (01/01/2027)."""
import re
from pathlib import Path

RAIZ = Path(__file__).resolve().parents[1]


def faltam(texto, fonte):
    """os numeros do canto que o texto da habilidade nao diz"""
    canto = next(x for x in fonte.splitlines() if x.startswith('canto("SKALD", "Canto de guerra"'))
    degraus = [(int(a), int(b)) for a, b in re.findall(r"\((\d+), (\d+)\)", canto.split("faixa(n, ")[1].split(")), 0")[0] + ")")]
    assert len(degraus) >= 2
    quer = [f"+{degraus[0][1]} para atingir"] + [f"+{v} a partir do {n}º" for n, v in degraus[1:]] + [f"de CA a partir do {re.search(r'if n >= ([0-9]+)', canto)[1]}º"]
    return [q for q in quer if q not in texto]


FONTE = (RAIZ / "ferramentas/poderes_do_livro.py").read_text(encoding="utf-8")


def test_o_texto_diz_os_numeros_do_canto():
    texto = re.search(r"@935\s*=\s*~([^~]*)~", (RAIZ / "mods/univo_eet/tra/pt_br/setup.tra").read_text(encoding="utf-8"))[1]
    assert faltam(texto, FONTE) == []


def test_o_texto_velho_reprova():
    assert len(faltam("os aliados a 9 metros ganham +2 para atingir, dano e CA; a partir do 15º nível, +4 e imunidade ao medo", FONTE)) == 4
