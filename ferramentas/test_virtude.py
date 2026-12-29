"""test_virtude.py - componente 2200 com o WeiDU de verdade, em pasta temporaria: so entra a conta; condicao, texto, destino e as acoes de antes ficam; rodar de novo nao muda nada"""
import json
import re
import subprocess
import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parent))
import portas_do_mau as portas  # noqa: E402
import virtude as v  # noqa: E402
from lojas_itens import Leitor  # noqa: E402
from test_gerar_arremesso import COPIA  # noqa: E402
from test_moradores_do_vale import brinquedo, instalar  # noqa: E402
from texto_do_jogo import linhas_dlg  # noqa: E402

TPH = v.ATOS.with_name("virtude.tph")
CONTA = re.compile(r'\s*(?:IncrementGlobal\("UVVIRT","GLOBAL",(-?\d+)\)|IncrementGlobalOnceEx\("GLOBALUV[^"]*","GLOBALUVVIRT",(-?\d+)\))')
VER = json.loads(v.VEREDITOS.read_text(encoding="utf-8"))


def grafo(n, b):
    return portas.ler(linhas_dlg(n, b, lambda s: str(s)))


def limpa(x):
    return re.sub(r"\s+", "", CONTA.sub("", x))


@pytest.fixture(scope="module")
def pronto(tmp_path_factory):
    t, l = tmp_path_factory.mktemp("virtude"), Leitor(COPIA)
    dlg = {n: l.ler(n, "dlg") for n in l.nomes("dlg")}
    dlg = {n: b for n, b in dlg.items() if re.search(rb'ReputationInc\(|"GLOBALGood"', b, re.I) or any(k.startswith(n.lower() + " ") and x[0] for k, x in VER.items())}
    dlg["bddebug"] = l.ler("bddebug", "dlg")
    antes = {f"{n.lower()}.dlg": b for n, b in dlg.items()}
    antes |= {f"{n}.bcs": l.ler(n, "bcs") for n in ("baldur", "baldur25", "bdbaldur", "ar2900", "ar2008", "murder1", "id1006")}
    ids = [(f"{n}.ids", l.ler(n, "ids")) for n in l.nomes("ids")]
    brinquedo(t, [TPH], antes.items(), ids)
    (t / "m/lib/virtude_atos.tph").write_bytes(v.ATOS.read_bytes())
    return t, antes, *instalar(t, 0, 1)


def test_rodar_de_novo_nao_muda(pronto):
    _, _, um, dois = pronto
    assert {n for n in um if um[n] != dois[n]} == set()
    assert "uvvirtud.2da" in um


def test_nas_conversas_so_entra_a_conta(pronto):
    _, antes, um, _ = pronto
    vistos = 0
    for arq, b in antes.items():
        n = arq[:-4]
        if arq.endswith(".bcs"):
            continue
        a, d = grafo(n, b), grafo(n, um[arq])
        assert a.keys() == d.keys(), n
        for k in a:
            assert a[k][:2] == d[k][:2] and len(a[k][2]) == len(d[k][2]), k
            for i, (x, y) in enumerate(zip(a[k][2], d[k][2]), 1):
                onde = f"{n} f{k[1]} r{i}"
                assert (x[0], x[1], x[3]) == (y[0], y[1], y[3]) and limpa(x[2]) == limpa(y[2]), onde
                soma = sorted(int(p or q) for p, q in CONTA.findall(y[2]))
                quer = [] if n == "bddebug" else [int(q) for q in re.findall(r"ReputationInc\((-?\d+)\)", x[2], re.I)] + [int(q) for q in re.findall(r'"GLOBALGood",(-?\d+)', x[2])]
                quer += [VER[onde][0]] if VER.get(onde, [0])[0] else []
                assert soma == sorted(quer), (onde, soma, quer)
                vistos += bool(quer)
    assert vistos > 400


def baf(t, n):
    r = subprocess.run(["weidu", "--game", ".", f"override/{n}.bcs", "--out", ".", "--noautoupdate", "--no-exit-pause"], cwd=t, capture_output=True, text=True, stdin=subprocess.DEVNULL, timeout=60)
    assert r.returncode == 0, r.stdout[-800:]
    return (t / f"{n}.baf").read_text(errors="replace")


def test_regua_e_inferno(pronto):
    t, antes, um, _ = pronto
    for n in ("baldur", "baldur25", "bdbaldur"):
        s = re.sub(r"\s+", " ", baf(t, n))
        for m, k in (("GOOD", 14), ("GENEUTRAL", 11), ("EVIL", 7)):
            assert f'Global("UVVIRT0","GLOBAL",0) Alignment(Player1,MASK_{m}) THEN RESPONSE #100 SetGlobal("UVVIRT0","GLOBAL",1) IncrementGlobal("UVVIRT","GLOBAL",{k})' in s, (n, m)
        assert len(re.findall(r"ChangeAlignment\(Player1,(\w+)\)", s)) == len(set(re.findall(r"ChangeAlignment\(Player1,(\w+)\)", s))) == 9, n
        assert s.count("ReputationInc(") == s.count('ReputationInc(') and re.findall(r"ReputationInc\((-?\d+)\)", s) == re.findall(r'ReputationInc\(-?\d+\) IncrementGlobal\("UVVIRT","GLOBAL",(-?\d+)\)', s), n
        blocos = re.findall(r"IF ((?:(?!RESPONSE).)*) RESPONSE #100 ChangeAlignment\(Player1", s)
        assert len(blocos) == 9 and all('Global("UVVIRTL","GLOBAL",1)' in b for b in blocos) and 'SetGlobal("UVVIRTL"' not in s, "a troca nasce desligada"
    s = re.sub(r"\s+", " ", baf(t, "ar2900"))
    assert len(re.findall(r'ChangeAlignment\(Player1,\w*EVIL\) SetGlobal\("UVVIRT","GLOBAL",7\)', s)) == s.count("ChangeAlignment(Player1,") == 3
    assert um["id1006.bcs"] == antes["id1006.bcs"]


def test_enderecos_da_biblioteca(tmp_path):
    exe = (COPIA / "BaldursGateII").read_bytes()
    assert v.enderecos(exe) == []
    p = v.no_arquivo(exe, 0x3060B0)
    assert v.enderecos(exe[:p] + b"\x90" + exe[p + 1:]) == ["MUDA: os bytes de 0x3060b0 sao outros"]
    so = v.compilar(tmp_path / "v.so")
    assert so is None or so.stat().st_size > 1000


def test_os_atos_sao_os_dos_vereditos():
    assert v.ATOS.read_text(encoding="utf-8") == v.montar(VER), "rode virtude.py montar"
    assert v.ATOS.read_text(encoding="utf-8").count("ADD_TRANS_ACTION") == sum(bool(x[0]) for x in VER.values()) == 339


def test_a_chantagem_em_tres_arquivos_desconta_uma_vez():
    t = v.montar({k: x for k, x in VER.items() if k.split()[0] in ("bdmaxwel", "bdtherto", "bdaraya")})
    assert t.count("ADD_TRANS_ACTION") > 20 and set(re.findall(r'"GLOBAL(UVA_\w+)"', t)) == {"UVA_M_bdmaxwel"}
