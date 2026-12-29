"""o componente 2190 (classes do livro): cada poder da lista tem ficha, e o WeiDU de verdade poe tudo no lugar, numa pasta com as tabelas do jogo"""
import shutil
import subprocess
import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parent))
import classes_do_livro as c  # noqa: E402
import poderes_do_livro as pl  # noqa: E402
from lojas_itens import Leitor  # noqa: E402

COPIA = Path.home() / "Jogos/_prova-final-r"
PRECISA = pytest.mark.skipif(not (COPIA / "chitin.key").exists(), reason="precisa do jogo")


def test_todo_poder_tem_ficha_e_o_mesmo_nivel():
    f = c.fichas()
    for p in pl.PODERES:
        x = next((q for q in f[p.kit]["poderes"] if q["nome"] == p.nome), None) or next(q for q in f["DIVINER"]["poderes"] if q["nome"] == p.nome)
        assert x["nivel"] == min(min(q.niveis) for q in pl.PODERES if (q.kit, q.nome) == (p.kit, p.nome)) or p.troca and p.troca[1], (p.kit, p.nome)
        assert c.regra(f, p.kit, p.nome) and "~" not in x["regra"] and "%" not in x["regra"].replace("% ", "").replace("%;", "").replace("%.", "").replace("%,", "")
    assert len({(p.kit, p.nome, p.titulo, p.jeito) for p in pl.PODERES}) == len(pl.PODERES)


def test_junta():
    a, b = pl.ef(278, 1), pl.ef(73, 1)
    assert c.junta([a, b, a, b]) == [pl.ef(278, 2), pl.ef(73, 2)] and len(c.junta(pl.imune(5, 24, 5))) == 3

    portas = [pl.ef(326, 211, 1, res=(a,)), pl.ef(326, 213, 1, res=(a,))]  # 29/12: 211 + 213 virava o estado 424, que nao existe
    assert c.junta(portas) == portas
    cores = {e.p1 for p in pl.PODERES if p.kit == "DRAGON_DISCIPLE" and p.jeito == "sempre" for efs in p.niveis.values() if not isinstance(efs, str) for e in c.junta(efs) if e.op == 326}
    assert cores == set(pl.ELEMENTOS)


@PRECISA
def test_montagem():
    l = Leitor(COPIA)
    m = c.montar(l)
    assert all(4 <= len(n) <= 8 and len(b) >= 0x9A for n, (b, _) in m.spl.items())
    assert all(any(li.values()) for v in m.linhas.values() for li in v)
    for n, (b, _) in m.spl.items():
        for efs in c.por_cabeca(b):
            meu = [k for k, e in enumerate(efs) if e[:2] == b"\xce\0" and e[20:28].rstrip(b"\0").decode("latin1").lower() == n]
            assert not meu or meu[0] == len(efs) - len(meu) or n in m.copias, n  # a copia segue a ordem da magia do jogo
    # guerreiro: +1/+1 no 5 e +4/+4 no 17, e so ele (326 com a classe 2)
    linha = next(li for li in m.linhas["FIGHTER"] if 5 in li and 4 not in li and li[5] != li[9])
    dentro = c.so_efeitos(m.spl[linha[17][3:].lower()][0])[0]
    assert int.from_bytes(dentro[4:8], "little") == 2 and int.from_bytes(dentro[:2], "little") == 326
    alvo = c.so_efeitos(m.spl[dentro[20:28].rstrip(b"\0").decode().lower()][0])
    assert [(x[0] | x[1] << 8, x[4]) for x in alvo][-2:] == [(278, 4), (73, 4)] and sum(x[0] | x[1] << 8 == 321 for x in alvo) == 4


@PRECISA
def test_montar_de_novo_da_no_mesmo():
    """duas montagens iguais, e as tres escolhas de feitico do paladino de Mystra abrem cada uma as suas janelas"""
    l = Leitor(COPIA)
    a, b = c.montar(l), c.montar(l)
    assert a.spl == b.spl and a.menus == b.menus
    abre = {n: [e[20:28].rstrip(b"\0").decode().lower() for s in a.menus[n + "_x"] for e in c.so_efeitos(a.spl[s][0])] for n in a.spl if n + "_x" in a.menus and n.startswith("uvpm")}
    assert len(abre) == 3 and all(len(v) == len(set(v)) == 16 and all(x.startswith(n) for x in v) for n, v in abre.items())


@PRECISA
def test_componente(tmp_path, monkeypatch):
    t = tmp_path
    for d in ("override", "lang", "univo_eet"):
        (t / d).mkdir()
    shutil.copy(COPIA / "chitin.key", t / "chitin.key")
    (t / "data").symlink_to(COPIA / "data")
    (t / "lang/pt_BR").mkdir()
    for x in (COPIA / "lang/pt_BR").iterdir():  # so o que o WeiDU escreve e copiado: a pasta inteira eram 364 MB em /tmp, que mora na memoria
        if x.suffix.lower() == ".tlk":
            shutil.copy(x, t / "lang/pt_BR" / x.name)
        else:
            (t / "lang/pt_BR" / x.name).symlink_to(x)
    (t / "lang/en_US").symlink_to("pt_BR")
    l = Leitor(COPIA)
    for ext in ("2da", "ids"):
        for n in l.nomes(ext):
            if n in ("kitlist", "clastext", "splprot", "projectl", "missile", "splstate", "haterace") or n.startswith(("clab", "oh")):
                (t / f"override/{n}.{ext}").write_bytes(l.ler(n, ext))
    for n in ("invis10", "abreath"):
        (t / f"override/{n}.pro").write_bytes(l.ler(n, "pro"))
    lidos = set()

    class Anota(Leitor):
        def ler(self, nome, ext):
            lidos.add((nome.lower(), ext))
            return super().ler(nome, ext)
    monkeypatch.setattr(c, "Leitor", Anota)
    c.gravar(COPIA, t / "univo_eet/classes")
    for n, ext in lidos - {(p.stem.lower(), p.suffix[1:]) for p in (t / "override").iterdir()}:  # o que o gerador leu e o que a pasta precisa ter
        b = l.ler(n, ext)
        if b or f"{n}.{ext}" in l.over:  # vazio na override esconde o do .bif
            (t / f"override/{n}.{ext}").write_bytes(b)
    (t / "univo_eet/univo_eet.tp2").write_text("BACKUP ~univo_eet/backup~\nAUTHOR ~u~\nBEGIN ~a~\nINCLUDE ~univo_eet/classes/poe.tph~\n")
    (t / "WeiDU.log").touch()
    r = subprocess.run(["weidu", "univo_eet/univo_eet.tp2", "--force-install", "0", "--game", ".", "--use-lang", "pt_BR", "--no-exit-pause", "--noautoupdate", "--skip-at-view"],
                       cwd=t, capture_output=True, text=True, stdin=subprocess.DEVNULL, timeout=100)
    assert r.returncode == 0 and "ERROR" not in r.stdout, r.stdout[-3000:]
    n = Leitor(t)
    assert c.conferir(n) == []
    assert (t / "override/uvavista.txt").read_text() == "12 0 17\n4 10 13\n"
    ids = c.Montagem(n).projetil
    for eu, pro in c.montar(n).areas:
        b = n.ler(eu, "spl")
        assert int.from_bytes(b[0x72 + 0x26:0x72 + 0x28], "little") == ids[pro], (eu, pro)
    print(n.txt(c.tabelas(n)["OLD_ORDER"][1]))


def recebe(m, l, kit, classe, niveis):
    """o que o feitico das recrutas da a uma pessoa, lido dos bytes: ({poder nato: usos}, [feiticos que valem sempre, na ordem], [tirados])"""
    import collections
    import struct
    nomes = {i: n for n, i in m.prot.items()}
    vale = {"CLASS=n": lambda v: v == classe, "STAT(KIT)=n": lambda v: v & 0xFFFFFFFF == kit, "UVNIVEL>n": lambda v: niveis[0] > v, "UVNIVEL2>n": lambda v: niveis[1] > v, "UVNIVEL3>n": lambda v: niveis[2] > v}
    nato, sempre, fora = collections.Counter(), [], set()

    def anda(n):
        for e in c.so_efeitos(m.spl[n][0]):
            op, v, q = struct.unpack_from("<Hxxii", e)
            r = e[20:28].rstrip(b"\0").decode().lower()
            if op == 171:
                nato[r.upper()] += 1
            elif op == 326 and (nomes[q] in vale and vale[nomes[q]](v) or q == 0):
                xs = c.so_efeitos(m.spl[r][0])
                if r.startswith(c.RECRUTAS[:4]) or any(x[:2] == b"\xab\0" for x in xs) or r in m.portas:  # a porta de classe, ou a de um poder nato
                    anda(r)
                else:
                    sempre.append(r)
            elif op in (172, 321):
                fora.add(r)
            else:
                assert op in (324, 326, 328), (n, op)
    anda(c.RECRUTAS)
    return nato, sempre, fora


@PRECISA
def test_quem_entra_no_nivel_recebe_o_que_a_tabela_daria():
    import provar_classes_do_livro as pc
    l = Leitor(COPIA)
    m = c.montar(l)
    kits = {w[1]: 0x4000 | int(w[0]) if 0x4000 < int(w[9], 0) < 0x8000 else int(w[9], 0) for w in (x.split() for x in l.ler("kitlist", "2da").decode("latin1").splitlines()[3:]) if len(w) > 9 and w[9].startswith("0x")}
    for kit, classe, _ in pc.quem(l):
        for nivel in (1, 7, 15, 30):
            nato, sempre, fora = recebe(m, l, kits.get(kit, 0x4000), classe, (nivel, 0, 0))
            quer_nato, quer_sempre = pc.esperado(m, kit, nivel)
            assert {k: v for k, v in nato.items() if k.lower() in m.spl} == {k: v for k, v in quer_nato.items() if k.lower() in m.spl}, (kit, nivel)
            assert {k.lower() for k in quer_sempre} <= set(sempre), (kit, nivel, sempre)
            assert fora >= {p.troca[0].lower() for p in pl.PODERES if p.kit == kit and p.troca and p.jeito != "canto"}, kit
    # guerreiro/mago nao recebe os do guerreiro puro; o clerigo/ilusionista recebe os do ilusionista pelo segundo nivel
    assert recebe(m, l, 0x4000, 7, (9, 9, 0))[:2] == ({}, [])
    assert sum(recebe(m, l, 0x400, 14, (1, 8, 0))[0].values()) > sum(recebe(m, l, 0x400, 14, (8, 1, 0))[0].values()) > 0


@PRECISA
def test_esculturas_oferecem_o_que_tem_o_que_mudar():
    """29/12: a lista da duracao lia o byte da resistencia no lugar do modo de tempo, e o Escudo ficava de fora"""
    m = c.montar(Leitor(COPIA))
    tem = {(int.from_bytes(e[8:12], "little"), e[20:28].split(b"\0")[0].decode()) for n, (b, _) in m.spl.items() if n.startswith("uvmg") for e in c.so_efeitos(b) if e[:2] == b"\x48\x01"}
    assert {(222, "SPWI112"), (222, "SPWI304"), (223, "SPWI114"), (223, "SPWI408")} <= tem
    assert (222, "SPWI114") not in tem and (223, "SPWI304") not in tem


@PRECISA
def test_copia_nao_cita_a_original():
    """29/12, medido pelo nucleo: 47 poderes copiados protegiam os aliados da magia original, e nao da copia"""
    l = Leitor(COPIA)
    m = c.montar(l)
    cita = lambda b: {e[20:28].split(b"\0")[0].upper().decode() for e in c.so_efeitos(b) if int.from_bytes(e[:2], "little") in (206, 318, 324)}  # noqa: E731
    assert len(m.copias) > 100 and sum(n.upper() in cita(m.spl[n][0]) for n in m.copias) > 40
    assert not {n: mae for n, mae in m.copias.items() if mae in cita(m.spl[n][0])}
