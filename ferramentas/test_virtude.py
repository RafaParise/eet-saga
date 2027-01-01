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

MOD = Path(__file__).resolve().parent.parent / "mods/univo_eet"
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
    ids = [(f"{n}.ids", l.ler(n, "ids")) for n in l.nomes("ids")] + [("xplevel.2da", l.ler("xplevel", "2da"))]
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
        assert len(blocos) == 9 and all('!Global("UVVIRTD","GLOBAL",1)' in b for b in blocos) and 'SetGlobal("UVVIRTD"' not in s and "UVVIRTL" not in s, "a troca nasce ligada, e so a opcao da tela a desliga"
        for hood, k, lado in (("Paladin", 1, "LAWFUL_GOOD"), ("Ranger", 2, "MASK_GOOD")):
            cai = re.findall(r"IF ((?:(?!RESPONSE).)*) RESPONSE #100 ((?:(?!END).)*)", s)
            tira, volta = ([(c, r) for c, r in cai if f"{z}{hood}Hood()" in r] for z in ("Remove", "Regain"))
            assert len(tira) == len(volta) == 1, (n, hood)
            assert f"!Alignment(Player1,{lado})" in tira[0][0] and 'Global("UVVIRTQ","GLOBAL",1)' in tira[0][0] and f'ActionOverride(Player1,SetGlobal("UVVIRTP","GLOBAL",{k}))' in tira[0][1]
            assert ' Global("UVVIRTF","GLOBAL",1) ' in f" {tira[0][0]} ", "a queda so existe com a opcao dela ligada"
            paga = re.findall(r"OR\(2\) LevelLT\(Player1,(\d+)\) !XPLT\(Player1,(\d+)\)", volta[0][0])
            assert [int(a) for a, _ in paga] == list(range(2, 41)) and dict(paga)["9"] == "300000" and dict(paga)["18"] == "3000000", (n, hood, paga[:3])  # a tabela do titulo, nao a do guerreiro
            assert "UVVIRTF" not in volta[0][0] and 'SetGlobal("UVVIRTF"' not in s
            assert f'Global("UVVIRTP","GLOBAL",{k})' in volta[0][0] and f"!Alignment(Player1,{lado})" not in volta[0][0] and all(f'Global("Abyss{hood}Gone","GLOBAL",0)' in c for c, _ in tira + volta), "so volta o titulo que nos tiramos, e nunca o do Inferno"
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


def test_nome_que_o_jogo_le():
    """30/12/2026: m_uvtroca.lua tinha 9 letras; o jogo so le ate 8 e a opcao de desligar nao fazia nada, sem erro nenhum"""
    nomes = re.findall(r"~override/([^~/]+)\.\w+~", TPH.read_text(encoding="utf-8"))
    assert "m_uvtroc" in nomes and all(len(n) <= 8 for n in nomes if "%" not in n), nomes


def test_a_queda_do_titulo_nasce_ligada():
    """01/01/2027 (fala 94ae3ae0): o Rafael aceitou a queda, que e da regra; ela continua sendo opcao, para quem quiser desligar"""
    t = (MOD / "lib/virtude.tph").read_text(encoding="utf-8")
    assert re.findall(r"'Univo Fala', '([^']+)', ([01])\}", t) == [("Alinhamento Pelos Atos", "1"), ("Queda do Titulo", "1")]
    lua = (MOD / "lib/virtude_troca.lua").read_text(encoding="utf-8")
    assert "{ 'Alinhamento Pelos Atos', 1, 'UVVIRTD', 0 }, { 'Queda do Titulo', 1, 'UVVIRTF', 1 }" in lua


def test_quem_cai_segue_a_tabela_do_guerreiro():
    """P401, 01/01/2027: o que a virtude.so da a quem cai e so o que o livro da (tabela do guerreiro e fim das proibicoes do titulo), a caido de verdade, e nunca especializacao"""
    import provar_caido as c
    import auditar_progressao as au
    x = au.Auditoria(COPIA)
    assert c.esperado(x, "FIGHTER") > c.esperado(x, "PALADIN") == c.esperado(x, "RANGER")
    for k in ("paladino", "arqueiro"):
        caido, em_pe = c.CASOS[k], c.CASOS[k + "-em-pe"]
        assert caido[0] == em_pe[0] and caido[2] == em_pe[2] and caido[3] and not em_pe[3], "o controle so difere na marca e no alinhamento"
        n = c.esperado(x, caido[4])
        assert all(t for t, _ in c.julgar(k, (n, caido[3], {c.PLACAS} if caido[5] else set()), n))
        assert not all(t for t, _ in c.julgar(k, (n - 1, caido[3], {c.PLACAS}), n))
    assert c.julgar("paladino", None, 18)[0][0] is None
