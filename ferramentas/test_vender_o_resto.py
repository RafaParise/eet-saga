"""2430: a regra do lugar, e o componente com WeiDU de verdade num jogo de mentira (lojas, precos e travas), duas vezes igual."""
import collections
import json
import re
import shutil
import struct
import subprocess
from pathlib import Path

import pytest

import vender_o_resto as v
from lojas_itens import Leitor, ler_sto

COPIA = Path.home() / "Jogos/_prova-congelada-antes"


def test_unico_so_depois_do_ultimo_lugar():
    x = {"vende": "BG1", "classe": "UNICO", "tipo": "anel", "loja": "highhedg", "medido": True}
    vez = collections.Counter()
    assert v.lugar(x, {"BG1"}, vez)[0] == "SoD" and v.lugar(x, {"BG1", "SoD"}, vez)[0] == "BG2" and v.lugar(x, {"IWD1"}, vez)[0] == "SoD"
    assert v.lugar(x, {"BG2"}, vez)[0] == v.lugar(x, {"IWD2"}, vez)[0] == "ToB"
    for _ in range(6):  # o que ainda se acha em ToB nao fica em Saradush, que cai
        assert v.lugar(x, {"ToB"}, vez) == ("ToB", v.KARTHIS) and v.lugar({**x, "tipo": "espada"}, {"ToB"}, vez) == ("ToB", v.ZEFIRO)
    assert v.lugar(x, set(), vez) == v.lugar(x, {"?"}, vez) == ("BG1", "highhedg")
    assert v.lugar({**x, "vende": "BG2", "loja": "ribald"}, {"BG1"}, vez) == ("BG2", "ribald")  # a forca manda
    assert v.lugar({**x, "classe": "COMUM"}, {"BG2"}, vez) == ("BG1", "highhedg")


def test_todo_item_da_proposta_tem_destino():
    fora = json.loads((v.DOCS / "venda-fora.json").read_text(encoding="utf-8"))
    tudo = {x["arquivo"] for x in json.loads((v.DOCS / "venda-proposta.json").read_text(encoding="utf-8"))}
    doc = (v.DOCS / "ITENS-A-VENDA.md").read_text(encoding="utf-8")
    vende = set(re.findall(r"(?m)^\| \S+ \|[^|]*\|[^|]*\| (\S+) \| \d+ \|", doc))
    assert vende == tudo - set(fora) and all(len(m) > 30 for m in fora.values())
    assert all(f" | {i} | " in doc or f"| {i} | " in doc for i in tudo)


def test_municao_no_teto():
    """30/12: a leva 13 vendia 9 municoes acima do teto do P300"""
    f = lambda e, j="BG1", t="flecha": v.cabe({"arquivo": "x", "tipo": t, "vende": j}, e)  # noqa: E731
    assert [f(1), f(2), f(3), f(4), f(3, "ToB"), f(5, t="espada")] == ["BG1", "SoD", "BG2", "ToB", "ToB", "BG1"]
    with pytest.raises(SystemExit):
        f(5)


@pytest.mark.skipif(not (COPIA / "chitin.key").exists(), reason="precisa do jogo")
def test_instala_duas_vezes_igual_e_o_conferidor_aprova(tmp_path):
    t, l = tmp_path, Leitor(COPIA)
    for d in ("override", "lang/pt_BR", "univo_eet/lib"):
        (t / d).mkdir(parents=True)
    k = bytearray((COPIA / "chitin.key").read_bytes()[:24])
    struct.pack_into("<IIII", k, 8, 0, 0, 24, 24)
    (t / "chitin.key").write_bytes(k)
    shutil.copy(COPIA / "lang/pt_BR/dialog.tlk", t / "lang/pt_BR/dialog.tlk")
    (t / "lang/en_US").symlink_to("pt_BR")
    fora = json.loads((v.DOCS / "venda-fora.json").read_text(encoding="utf-8"))
    venda = [x for x in json.loads((v.DOCS / "venda-proposta.json").read_text(encoding="utf-8")) if x["arquivo"] not in fora]
    for x in venda:
        (t / f"override/{x['arquivo']}.itm").write_bytes(l.ler(x["arquivo"], "itm"))
    lojas = {s for j in v.LOJAS.values() for g in j.values() for s in g} | set(v.TRONO) | {x["loja"] for x in venda if x["loja"]}
    for s in lojas:
        (t / f"override/{s}.sto").write_bytes(l.ler(s, "sto"))
    for n in ("trigger", "action", "object", "ea", "general", "race", "class", "specific", "gender", "align"):
        if b := l.ler(n, "ids"):
            (t / f"override/{n}.ids").write_bytes(b)
    (t / "override/baldur.bcs").write_bytes(b"SC\nSC\n")
    antes = {s: {a.lower() for a, *_ in ler_sto(l.ler(s, "sto"))[2]} for s in lojas}
    for x in ("vender_o_resto.tph", "vender_o_resto.baf"):
        shutil.copy(v.LIB / x, t / "univo_eet/lib")
    (t / "univo_eet/setup.tra").write_bytes((v.LIB.parent / "tra/pt_br/setup.tra").read_bytes())
    (t / "m.tp2").write_text("BACKUP ~univo_eet/backup~\nAUTHOR ~u~\nLANGUAGE ~p~ ~p~ ~univo_eet/setup.tra~\nBEGIN ~a~\nINCLUDE ~univo_eet/lib/vender_o_resto.tph~\n")
    (t / "WeiDU.log").touch()
    voltas = []
    for _ in range(2):  # reinstalar desfaz e refaz, como a leva
        r = subprocess.run(["weidu", "m.tp2", "--force-install", "0", "--game", ".", "--use-lang", "pt_BR", "--language", "0", "--no-exit-pause", "--noautoupdate", "--skip-at-view"],
                           cwd=t, capture_output=True, text=True, stdin=subprocess.DEVNULL, timeout=300)
        assert r.returncode == 0 and "ERROR" not in r.stdout, r.stdout[-2500:]
        voltas.append({p.name.lower(): p.read_bytes() for p in (t / "override").iterdir()})
    assert voltas[0] == voltas[1]
    novo = Leitor(t)
    assert v.conferir(novo, venda, fora) == []
    for s in lojas:  # nada do que ja se vendia saiu, e nada entrou duas vezes
        agora = [a.lower() for a, *_ in ler_sto(novo.ler(s, "sto"))[2]]
        assert antes[s] <= set(agora) and all(agora.count(x["arquivo"]) == 1 for x in venda if x["arquivo"] in agora and x["arquivo"] not in antes[s])


def test_unico_so_depois_do_ultimo_jogo_em_que_se_acha():
    """30/12, telemetria: 12 unicos estavam a venda antes do lugar onde se acham (a Alcione no BG1, com o morto da cripta no BG2); o '?' e as outras formas do mesmo objeto nao contavam"""
    import json
    import re
    import vender_o_resto as v
    doc = (v.DOCS / "ITENS-A-VENDA.md").read_text(encoding="utf-8")
    linhas = re.findall(r"(?m)^\| (\S+) \|[^|]*\|[^|]*\| (\S+) \| \d+ \| (único|comum) \| ([^|]+) \|$", doc)
    fora = json.loads((v.DOCS / "venda-fora.json").read_text(encoding="utf-8"))
    proposta = [x["arquivo"] for x in json.loads((v.DOCS / "venda-proposta.json").read_text(encoding="utf-8"))]
    assert {x[1] for x in linhas} == set(proposta) - set(fora) and not any(x[3] == "?" for x in linhas)
    jogo = {s: j for j, tipos in v.LOJAS.items() for ls in tipos.values() for s in ls} | dict.fromkeys(v.TRONO, "ToB")
    for sto, item, classe, onde in linhas:
        if classe == "único" and onde != "em lugar nenhum" and sto in jogo:
            assert v.ORDEM.index(jogo[sto]) > max(v.ORDEM.index(k) for k in onde.split(", ") if k != "?") or jogo[sto] == "ToB", (sto, item, onde)
    origem = json.loads((v.DOCS / "venda-origem.json").read_text(encoding="utf-8"))
    assert all(j is None or j in v.ORDEM for j in origem.values())
