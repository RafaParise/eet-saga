"""o componente 2190 (classes do livro): cada poder da lista tem ficha, e o WeiDU de verdade poe tudo no lugar, numa pasta com as tabelas do jogo"""
import shutil
import subprocess
import struct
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
def test_poder_dado_de_novo_a_cada_nivel_nao_aparece_na_tela():
    """30/12: a tabela repete o AP_ em todo nivel, e a Evasao de seis classes levava a frase "Ganhou Habilidade Passiva" junto: 42 a 44 vezes por personagem"""
    m, ruins = c.montar(Leitor(COPIA)), []

    def aparece(n, vistos=frozenset()):
        if n in vistos or n not in m.spl:
            return set()
        efs = c.so_efeitos(m.spl[n][0])
        return {e[0] | e[1] << 8 for e in efs} & {50, 61, 139, 141, 174, 215, 330} | {o for e in efs if e[0] | e[1] << 8 in (146, 148, 326) for o in aparece(e[20:28].rstrip(b"\0").decode("latin1").lower(), vistos | {n})}
    repetidos = {(kit, x) for kit, linhas in m.linhas.items() for li in linhas for x in li.values() if x[:3] == "AP_" and list(li.values()).count(x) > 1 and x not in m.dao_uso}
    assert len(repetidos) > 50
    ruins = [(kit, x, o) for kit, x in sorted(repetidos) if (o := aparece(x[3:].lower()))]
    assert not ruins, ruins


def test_figura_que_o_jogo_nao_tem_vira_a_do_botao():  # 01/01/2027: 17 poderes citavam SPCL905C, SPCL908C e SPCL920C, que nem o jogo original tem
    l = type("L", (), {"ler": lambda s, n, t: b"BAM" if (n, t) == ("spwi101c", "bam") else b""})()
    f = lambda nome: c.Montagem.do_livro(type("M", (), {"l": l})(), nome.ljust(8, b"\0"), b"SPCL905B")  # noqa: E731
    assert f(b"SPCL905C") == b"SPCL905B" and f(b"SPWI101C") == b"SPWI101C" and f(b"") == b"\0" * 8


@PRECISA
def test_icone_da_acao_livre_so_onde_ela_acaba():
    m = c.montar(Leitor(COPIA))
    icones = {s: [(struct.unpack_from("<i", e, 8)[0], e[12], struct.unpack_from("<I", e, 14)[0]) for e in c.so_efeitos(m.spl[s][0]) if e[:2] == b"\x8e\0"] for s in ("uven03", "uvoo02a", "uvbh03a")}
    assert icones == {"uven03": [(19, 0, pl.HORA)], "uvoo02a": [], "uvbh03a": []}
    assert all(any(e[:2] == b"\x65\0" for e in c.so_efeitos(m.spl[s][0])) for s in icones)  # 101: a Acao Livre esta la


@PRECISA
def test_cor_escolhida_depois_do_nivel():
    """30/12, prova da guerra: o discipulo de nivel 15 que so entao escolheu a cor ficava sem sopro e sem garras, porque a tabela pergunta a cor uma vez, no nivel"""
    m = c.montar(Leitor(COPIA))
    nome = lambda e: e[20:28].rstrip(b"\0").decode("latin1").lower()  # noqa: E731
    opcoes = m.menus["uvds01_x"]
    assert len(opcoes) == len(pl.CORES)
    chama = set()
    for s in opcoes:
        efs = c.so_efeitos(m.spl[s][0])
        k, (passa,) = [e[0] | e[1] << 8 for e in efs], [e for e in efs if e[:2] == b"\x46\x01"]
        assert k.index(328) < k.index(326) and passa[12] == 4 and int.from_bytes(passa[14:18], "little") == 1  # depois de a cor estar na ficha
        chama.add(nome(passa))
    dentro = c.so_efeitos(m.spl[chama.pop()][0])
    assert not chama and all(e[:2] == b"\x46\x01" and nome(e) in m.spl for e in dentro)
    # os mesmos feiticos que a tabela entrega, cada um so para quem passou do nivel dele, e nada para quem escolhe no nivel 1
    tem = [(int.from_bytes(e[4:8], "little") + 1, nome(e)) for e in dentro]
    assert [n for n, _ in tem] == [3, 17, 20, 4, 8, 12, 15, 6, 7]
    da_tabela = {(n, x[3:].lower()) for li in m.linhas["DRAGON_DISCIPLE"] for n, x in li.items()}
    assert set(tem) <= da_tabela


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
                assert op in (318, 324, 326, 328), (n, op)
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
def test_recrutas_sem_feitico_repetido():
    """P389: o mesmo conteudo e um arquivo so (eram 1.152, dos quais 817 copias)"""
    m, vistos = c.montar(Leitor(COPIA)), {}
    for n, (b, base) in m.spl.items():
        if base == c.RECRUTAS:
            vistos.setdefault(b.replace(n.upper().encode().ljust(8, b"\0"), b"@" * 8), []).append(n)
    assert len(vistos) > 200 and not [v for v in vistos.values() if len(v) > 1]


@PRECISA
def test_esculturas_oferecem_o_que_tem_o_que_mudar():
    """29/12: a lista da duracao lia o byte da resistencia no lugar do modo de tempo, e o Escudo ficava de fora"""
    m = c.montar(Leitor(COPIA))
    tem = {(int.from_bytes(e[8:12], "little"), e[20:28].split(b"\0")[0].decode()) for n, (b, _) in m.spl.items() if n.startswith("uvmg") for e in c.so_efeitos(b) if e[:2] == b"\x48\x01"}
    assert {(222, "SPWI112"), (222, "SPWI304"), (223, "SPWI114"), (223, "SPWI408")} <= tem
    assert (222, "SPWI114") not in tem and (223, "SPWI304") not in tem


@PRECISA
def test_o_dobro_da_duracao_nao_oferece_magia_que_so_tem_trava():
    """30/12, leva 11: a Muralha de Fogo so tem de duravel a trava de 6 s contra ferir duas vezes; dobrada, feriria metade. A Clarividencia entra antes mesmo de o 2290 a mudar"""
    l = Leitor(COPIA)

    def dobra(circulo):
        titulo = {t: f for t, f in pl.esculturas(circulo)(l)}["O dobro da duração"]
        return {o[0].strip("@") for o in next(x for x in titulo(1)[0] if isinstance(x, pl.Escolha))[0]}
    assert "SPWI301" in dobra(3)
    assert not {"SPWI435", "SPWI416"} & dobra(4) and "SPWI403" in dobra(4)


@PRECISA
def test_copia_nao_cita_a_original():
    """29/12, medido pelo nucleo: 47 poderes copiados protegiam os aliados da magia original, e nao da copia"""
    l = Leitor(COPIA)
    m = c.montar(l)
    cita = lambda b: {e[20:28].split(b"\0")[0].upper().decode() for e in c.so_efeitos(b) if int.from_bytes(e[:2], "little") in (206, 318, 324)}  # noqa: E731
    assert len(m.copias) > 100 and sum(n.upper() in cita(m.spl[n][0]) for n in m.copias) > 40
    assert not {n: mae for n, mae in m.copias.items() if mae in cita(m.spl[n][0])}


@PRECISA
def test_a_onda_nao_apaga_o_que_deu_a_quem_lanca():
    """29/12: a aura do totemico voltava no druida e o 321 dela tirava o 272 que ele tinha acabado de ganhar"""
    m = c.montar(Leitor(COPIA))
    for n, (b, _) in m.spl.items():
        h, q = int.from_bytes(b[0x64:0x68], "little"), int.from_bytes(b[0x68:0x6A], "little")
        for i, efs in enumerate(c.por_cabeca(b)):
            if int.from_bytes(b[h + 40 * i + 0x26:h + 40 * i + 0x28], "little") == 1 or i >= q:
                continue
            apaga = any(e[:2] == b"\x41\x01" and e[2] == 2 and e[20:28].rstrip(b"\0").decode("latin1").lower() == n for e in efs)
            assert not (apaga and any(e[2] == 1 and e[12] in (0, 9) for e in efs)) or n in m.copias, n


@PRECISA
def test_dissipar_conta_o_nivel_de_verdade_do_inimigo():
    """no Legado de Bhaal o nivel sobe 12 (1250): todo efeito 58 nosso com nivel escrito tem o par com 12 a mais"""
    m = c.montar(Leitor(COPIA))
    op = lambda e: int.from_bytes(e[:2], "little")  # noqa: E731
    cita = lambda e: e[20:28].rstrip(b"\0").decode("latin1").lower()  # noqa: E731
    nivel = {n: int.from_bytes(e[4:8], "little") for n, (b, _) in m.spl.items() if n not in m.copias for e in c.so_efeitos(b) if op(e) == 58 and e[8] == 2}
    chamam = {n: {int.from_bytes(e[8:12], "little"): cita(e) for e in c.so_efeitos(b) if op(e) == 326 and cita(e) in nivel} for n, (b, _) in m.spl.items()}
    pares = [x for x in chamam.values() if x]
    assert pares and all(nivel[x[m.prot["UV_INCHADA"]]] == nivel[x[m.prot["UV_NAO_INCHADA"]]] + 12 for x in pares)
    assert {y for x in pares for y in x.values()} == set(nivel)


@PRECISA
def test_fontes_e_trocas_das_fichas():
    l = Leitor(COPIA)
    f, t = c.fontes(c.montar(l)), c.no_lugar(l)
    assert c.dono("GA_UVMO01").kit == "MONK" and c.dono("GA_SPCL811") is None and c.dono("GA_UVMO99") is None and c.dono("GA_UVKHE1") is None
    assert all(x["o_que"] and "http" in x["livro"] for x in f.values()) and len(f) > 300
    assert t["clabmo01"]["SPCL815"][1] == [7] and t["clabfi05"]["SPCL152"][1][:3] == [1, 5, 9]


@PRECISA
def test_a_protecao_de_quem_lanca_nao_barra_os_outros_efeitos():
    """29/12, em partida: a furia do berserker perdia os seis efeitos nossos, porque o 206 dela era de alvo 1 e eles de alvo 2"""
    m = c.montar(Leitor(COPIA))
    for n, (b, _) in m.spl.items():
        for efs in c.por_cabeca(b):
            barra = any(e[:2] in (b"\xce\0", b"\x3e\1", b"\x44\1") and e[2] == 1 and e[20:28].rstrip(b"\0").decode("latin1").lower() == n for e in efs)
            assert not (barra and any(e[2] == 2 and e[:2] != b"\x41\1" for e in efs)) or n in m.copias, n


@PRECISA
def test_feitico_sem_nome_nunca_barra_com_aviso():
    """29/12: o 324 num feitico sem nome derruba o jogo quando quem lancou nao e criatura (UVTD06V, aura do 272). O que tem nome guarda o aviso"""
    import barreira_muda as bm
    m = c.montar(Leitor(COPIA))
    mudos = {n for n, (b, _) in m.spl.items() if n not in m.nomes and b[8:12] == b"\xff" * 4}
    assert len(mudos) > 1000 and not [n for n in mudos if bm.barrados(m.spl[n][0])]
    assert any(bm.barrados(m.spl[n][0]) for n in m.nomes) and "SAY NAME1 ~~" not in c.tph(m, Leitor(COPIA), "x")


def test_a_copia_nao_troca_o_nome_do_arquivo_eff():
    """29/12, nucleo, em partida: o 248 do Golpe Estonteante copiado chamava UVMO06A.eff, que nao existe, e o jogo caia"""
    b = bytearray(0x72 + 40) + b"".join(int.to_bytes(op, 2, "little") + bytes(18) + b"SPCL811\0" + bytes(20) for op in (*sorted(c.COM_EFF), 324))
    b[0x64:0x72] = (0x72).to_bytes(4, "little") + b"\1\0" + (0x72 + 40).to_bytes(4, "little") + bytes(4)
    b[0x72 + 0x1E:0x72 + 0x22] = len(c.COM_EFF).__add__(1).to_bytes(2, "little") + b"\0\0"
    assert [e[20:27] for e in c.so_efeitos(c.com_o_proprio_nome(bytes(b), "SPCL811", "UVMO06A"))] == [b"SPCL811"] * len(c.COM_EFF) + [b"UVMO06A"]


@PRECISA
def test_todo_eff_que_o_2190_chama_existe():
    l = Leitor(COPIA)
    m = c.montar(l)
    nossos = {x.lower() for x in m.eff}
    r = lambda e: e[20:28].split(b"\0")[0].decode("latin-1").lower()  # noqa: E731
    pede = {(n, r(e)) for n, (b, _) in m.spl.items() for e in c.so_efeitos(b) if int.from_bytes(e[:2], "little") in c.COM_EFF}
    assert len(pede) > 100 and not [x for x in pede if x[1] not in nossos and not l.ler(x[1], "eff")]


@PRECISA
def test_a_marca_de_dificuldade_acompanha_o_nivel_do_bicho():
    import struct
    import gerar_dificuldade as gd
    l = Leitor(COPIA)
    m = c.montar(l)
    est = [int(w[0], 0) for x in gd.MARCA for w in map(str.split, l.ler("splstate", "ids").decode("latin1").splitlines()) if len(w) > 1 and w[1].upper() == x]
    fichas = {n: b for n, (b, _) in m.outros.items() if n.endswith(".cre")}
    faixas = {n: (min(b[0x234] // gd.SOBE, gd.FAIXAS - 1), [x for x in gd.marcas(b) if x in est]) for n, b in fichas.items()}
    assert len(est) == 4 and [n for n, (f, tem) in faixas.items() if tem and tem != [est[f]]] == []
    assert sum(f == 1 and bool(tem) for f, tem in faixas.values()) > 50  # ha bicho que mudou de faixa
    # a Duplicata perde os efeitos do molde, menos a marca: "if tem" sozinho deixava passar a ficha sem nenhuma (29/12)
    parada = [n for n in fichas if m.outros[n][1] == "Duplicata"]
    assert parada and all(faixas[n][1] == [est[faixas[n][0]]] for n in parada), parada


def vale(m, linha, p1, quem):
    """a condicao de um 326 ou 324 nosso, lida da splprot (jogo mais as linhas novas)"""
    stat, valor, rel = linha
    valor = p1 if int(valor, 0) == -1 else int(valor, 0)
    if int(stat, 0) == 0x112:
        return (valor in quem["estados"]) == (int(rel) == 1)
    v = quem["area"] if int(stat, 0) == 0x106 else quem["nivel"]
    return {"1": v == valor, "3": v > valor, "8": bool(v & valor), "9": not v & valor}[rel]


def lancar(m, linhas, nome, quem, ativos):
    """so o que a aura do terreno usa: 321 tira o que o feitico deixou, 326 lanca se a condicao vale; o resto fica em ativos[nome]"""
    for e in c.so_efeitos(m.spl[nome][0]):
        op, p1, p2 = int.from_bytes(e[:2], "little"), int.from_bytes(e[4:8], "little", signed=True), int.from_bytes(e[8:12], "little", signed=True)
        res = e[20:28].split(b"\0")[0].decode().lower()
        if op == 321:
            ativos.pop(res, None)
        elif op == 326:
            if vale(m, linhas[p2], p1, quem):
                lancar(m, linhas, res, quem, ativos)
        else:
            ativos.setdefault(nome, []).append((op, p1, p2))


@PRECISA
def test_furtividade_pela_metade_fora_da_mata_e_o_terreno_predileto():
    l = Leitor(COPIA)
    m = c.montar(l)
    linhas = [x.split()[1:4] for x in l.ler("splprot", "2da").decode("latin1").splitlines()[3:] if x.split()] + [list(x[1:4]) for x in m.novas]
    RUA, CASA, MASMORRA, FLORESTA, CAMPO = 1 | 8, 0, 32, 1 | 16, 1
    for kit, do_kit in (("RANGER", 0), ("FERALAN", 0), ("STALKER", 20), ("BEASTMASTER", 15)):
        k = c.CODIGO[kit].lower()
        aura = next(n for n, (b, base) in m.spl.items() if base[2:4] == k and [int.from_bytes(e[8:12], "little") for e in c.so_efeitos(b) if e[:2] == b"\x46\1"] == [m.prot[x] for x in ("OUTDOOR", "UVCIDADE", "NOTOUTDOOR", "UVMASMORRA")])

        def conta(area, nivel, *estados):
            ativos = {}
            for a in (MASMORRA, FLORESTA, RUA, area, area):  # quem vem de outro lugar nao traz nada, e a volta nao soma
                lancar(m, linhas, aura, {"area": a, "nivel": nivel, "estados": estados}, ativos)
            todos = [e for v in ativos.values() for e in v]
            for op in (275, 59):
                assert sum(e[:3] == (op, 50, 2) for e in todos) <= 1
            base = 40 if (275, 50, 2) in todos else 80
            return base + do_kit + sum(p1 for op, p1, p2 in todos if op == 275 and p2 == 0), sum(p1 for op, p1, _ in todos if op == 190)
        cheio, meio = 80 + do_kit, 40 + do_kit - do_kit // 2
        for area in (RUA, CASA, MASMORRA):
            assert conta(area, 1) == (meio, 0), (kit, area)
        for area in (FLORESTA, CAMPO):
            assert conta(area, 1) == (cheio, 0), (kit, area)
            assert conta(area, 5, 233) == (cheio + 10, 1)
        assert [conta(a, 1, 231) for a in (RUA, CASA, MASMORRA, FLORESTA)] == [(cheio + 10, 1), (cheio + 10, 1), (meio, 0), (cheio, 0)]
        assert [conta(a, 17, 232) for a in (RUA, CASA, MASMORRA, FLORESTA)] == [(meio, 0), (meio, 0), (cheio + 10, 1), (cheio, 0)]
        assert [conta(a, 18, 231, 232, 233) for a in (RUA, CASA, MASMORRA, FLORESTA)] == [(cheio + 20, 2)] * 4


@PRECISA
def test_a_perda_e_o_ganho_do_terreno_se_tiram():
    """nucleo, em partida, 29/12: o ganho entrava depois da limpeza da aura e o +10 da cidade ficava na masmorra"""
    m = c.montar(Leitor(COPIA))
    assert not any(b"\x01" + b"%07d" % i in b for b, _ in m.spl.values() for i in range(len(m.tardios)))  # nenhuma marca por trocar
    for kit in ("RANGER", "FERALAN", "STALKER", "BEASTMASTER"):
        k = c.CODIGO[kit].lower()
        efs = {n: [(int.from_bytes(e[:2], "little"), int.from_bytes(e[4:8], "little", signed=True), int.from_bytes(e[8:12], "little"), e[20:28].rstrip(b"\0").decode().lower()) for e in c.so_efeitos(b)] for n, (b, base) in m.spl.items() if base[2:4] == k}
        perda, = (n for n, es in efs.items() if (275, 50, 2, "") in es)
        bonus = {n for n, es in efs.items() if (275, 10, 0, "") in es}
        ganho, = (n for n in bonus if any(x[0] == 326 for x in efs[n]))
        assert len(bonus) == 2 and {x[3] for x in efs[perda] if x[0] == 321} == {perda, *bonus}
        assert {x[3] for x in efs[ganho] if x[0] == 321} == {ganho, perda}
        for n, tira in ((perda, bonus), (ganho, {perda})):  # o que sobrou da volta sai, venha na ordem que vier
            onde = [i for i, x in enumerate(efs[n]) if x[0] == 321 and x[3] in tira]
            assert max(onde) < min(i for i, x in enumerate(efs[n]) if x[0] != 321)


@PRECISA
def test_ilmater_cobra_e_paga():
    """sem armadura (2), escudo (12) e expulsar (botao 6) em todo nivel; a armadura natural pela tabela do voto; o raio com tres salvaguardas e nada que passe dano a quem lanca"""
    m = c.montar(Leitor(COPIA))
    linha = next(li for li in m.linhas["OHILMATER"] if 18 in li and len(set(li.values())) == 9)
    for nivel, base, soma in ((1, 6, 0), (2, 6, 0), (3, 5, 0), (6, 4, 1), (8, 4, 2), (9, 3, 2), (12, 2, 3), (15, 1, 3), (16, 1, 4), (18, 0, 5), (30, 0, 5)):
        efs = [(int.from_bytes(e[:2], "little"), int.from_bytes(e[4:8], "little"), int.from_bytes(e[8:12], "little")) for e in c.so_efeitos(m.spl[linha[nivel][3:].lower()][0])]
        assert {(181, 2, 0), (181, 12, 0), (144, 0, 6)} <= set(efs)
        assert [e for e in efs if e[0] == 0] == [(0, base, 16), *([(0, soma, 0)] if soma else [])], nivel

    def salvas(efs):
        out = []
        for e in efs:
            if e.op == 326 and isinstance(e.res, list):
                out += [e.salva[1]] * bool(e.salva[0]) + salvas(e.res)
        return out
    assert salvas(pl.raio_de_dor(9)) == [-5, -4, -3]
    assert all(e.alvo == 2 for e in pl.raio_de_dor(9))


@PRECISA
def test_nada_vem_depois_de_um_gatilho():
    """29/12, Frenesi em partida: o que vem depois de um 232 com o mesmo alvo nao entra na ficha"""
    m = c.montar(Leitor(COPIA))
    ruim = set()
    for n, (b, _) in m.spl.items():
        for efs in c.por_cabeca(b):
            alvos = set()
            for e in efs:
                ruim |= {n} if e[2] in alvos else set()
                alvos |= {e[2]} if e[:2] == b"\xe8\0" else set()
    assert not ruim


def test_p341_postura_furias_e_o_que_paladino_patrulheiro_e_ladrao_ganham():
    """os numeros que tiraram a classe guerreiro e o Anao defensor de obrigatorios (equipe_de_seis.py, 30/12/2026)"""
    de = lambda kit, titulo: next(p for p in pl.PODERES if p.kit == kit and p.titulo == titulo)  # noqa: E731
    soma = lambda efs, op: sum(x.p1 for x in efs if x.op == op)  # noqa: E731
    postura = de("DWARVEN_DEFENDER", "Postura Defensiva").forma
    assert [soma(postura(n), 0) for n in (1, 7, 8, 30)] == [2, 2, 2, 2] and {86, 87, 88, 89} <= set(postura(1)[0].p1) and 176 in postura(15)[0].p1
    couro = de("DWARVEN_DEFENDER", "Couro de pedra")
    assert couro.troca == ("SPDWD01", None) and {n: {x.op: x.p1 for x in efs if x.op != 321} for n, efs in couro.niveis.items()} == {n: dict.fromkeys((86, 87, 88, 89), v) for n, v in ((12, 3), (14, 9), (17, 15))}
    assert [efs[0].res for efs in couro.niveis.values()] == ["", "-", "-"]  # o degrau troca o anterior, nao soma
    furia = de("BARBARIAN", "Fúria Bárbara").forma
    assert [soma(furia(n), 44) for n in (1, 11, 20)] == [2, 3, 4] == [soma(furia(n), 10) for n in (1, 11, 20)]
    louco = de("BERSERKER", "Enfurecer").forma
    assert (soma(louco(1), 278), soma(louco(1), 73), soma(louco(1), 18)) == (1, 3, 5) and (soma(louco(20), 278), soma(louco(20), 73)) == (3, 6)
    for kit in ("PALADIN", "CAVALIER", "INQUISITOR", "UNDEAD_HUNTER", "BLACKGUARD", "PL_HELM", "PL_ILMATER", "PL_MYSTRA"):
        p = de(kit, "Destruição Divina")
        assert [sum(x <= n for x in p.niveis) for n in (1, 2, 5, 9, 19)] == [0, 2, 6, 9, 15]
        assert [p.forma(n)[1].res.efs[0].dado for n in (2, 9, 17)] == [(2, 8), (3, 8), (4, 8)] and p.forma(2)[1].res.uma
    for kit in ("RANGER", "FERALAN", "STALKER", "BEASTMASTER"):
        p = de(kit, "Marca do Caçador")
        assert [sum(x <= n for x in p.niveis) for n in (1, 5, 9, 13, 17)] == [2, 3, 4, 5, 6]
        assert [p.forma(n)[1].dur for n in (1, 2)] == [pl.TURNO, pl.HORA] and {x.op for x in p.forma(2)} == {321, 248, 249}
    for kit in ("THIEF", "ASSASIN", "BOUNTY_HUNTER", "SWASHBUCKLER", "SHADOWDANCER"):
        assert {x.op: x.p1 for x in de(kit, "Esquiva instintiva").niveis[5]} == {86: 15, 87: 15, 88: 15, 89: 15}


def test_nao_numera_com_a_aparencia_por_baixo(tmp_path, monkeypatch, capsys):
    """31/12, leva 18c: a reserva da aparencia por baixo empurrou as linhas do 2190 de 235 para 247"""
    tabela = "2DA V1.0\n*\n STAT VALUE RELATION\n" + "".join(f"{i}_UV_VAGA 0 0 0\n" for i in range(5))
    monkeypatch.setattr(c, "Leitor", lambda _: type("L", (), {"ler": lambda s, *_: tabela.encode()})())
    monkeypatch.setattr(c, "gravar", lambda *_: pytest.fail("gerou com a tabela inchada"))
    assert c.main(["montar", str(tmp_path), str(tmp_path / "x")]) == 1 and "--so-tirar" in capsys.readouterr().out


def test_a_loba_da_aparencia_nao_conta_e_o_resto_conta():
    def item(*ops):
        cab = bytearray(0x72 + 56)
        cab[:4] = b"ITM "
        equipa = len(ops) - 1  # o ultimo efeito e do golpe
        struct.pack_into("<IHIHH", cab, 0x64, 0x72, 1, 0x72 + 56, 0, equipa)
        struct.pack_into("<HH", cab, 0x72 + 0x1E, 1, equipa)
        return bytes(cab) + b"".join(struct.pack("<H18s8s20x", op, b"", rec) for op, rec in ops)
    com = item((135, b"WEREWODR"), (177, b"uvloba1"), (18, b""), (12, b""))
    assert c.sem_a_loba(com) == item((135, b"WEREWODR"), (18, b""), (12, b""))
    assert c.sem_a_loba(item((177, b"OUTRO"), (12, b""))) == item((177, b"OUTRO"), (12, b""))
    assert c.sem_a_loba(b"SPL " + com[4:]) == b"SPL " + com[4:]


def _magia(*efs):
    """um .spl minimo: so efeitos globais"""
    b = bytearray(0x72)
    b[:8] = b"SPL V1  "
    struct.pack_into("<IHIHH", b, 0x64, 0x72, 0, 0x72, 0, len(efs))
    return bytes(b) + b"".join(struct.pack("<H2xii", op, 0, 0) + bytes(8) + r.encode().ljust(8, b"\0") + bytes(20) for op, r in efs)


def _posto(t, n, pasta, troca, apaga, **mais):
    import json
    (t / f"univo_eet/{pasta}").mkdir(parents=True, exist_ok=True)
    (t / f"univo_eet/{pasta}/enxuga.json").write_text(json.dumps({"troca": troca, "apaga": apaga, **mais}))
    with (t / "WeiDU.log").open("a") as f:
        f.write(f"~UNIVO_EET/UNIVO_EET.TP2~ #0 #{n} // x: v0.1\n")


def test_o_que_o_enxuga_juntou_nao_e_falta(tmp_path):
    nada = c.DepoisDoEnxuga(tmp_path)
    assert nada.celula("GA_UVBM10") == "GA_UVBM10" and nada.arquivo(_magia((146, "UVBM10")), "spl") == _magia((146, "UVBM10"))
    _posto(tmp_path, 2750, "enxuga", {"uvbm10": "uvrn15"}, ["uvbm10", "uvsolto"])
    _posto(tmp_path, 2770, "enxuga_itens", {"uvss01a": "cdbrbrp"}, ["uvss01a"])
    e = c.DepoisDoEnxuga(tmp_path)
    assert e.celula("GA_UVBM10") == "GA_UVRN15" and e.celula("AP_UVXX01") == "AP_UVXX01" and e.celula("****") == "****"
    assert e.arquivo(_magia((146, "UVBM10"), (111, "UVSS01A"), (321, "UVSOLTO")), "spl") == _magia((146, "UVRN15"), (111, "CDBRBRP"))
    assert e.arquivo(_magia((146, "UVXX01")), "spl") != e.arquivo(_magia((146, "UVBM10")), "spl")  # feitico errado continua errado


def test_eff_sem_dono_que_o_2870_tirou_nao_e_falta(tmp_path):
    """01/01/2027: os 84 uvrn04 a uvrn06 sairam com os feiticos deles, e a leitura os cobrava. O que foi TROCADO por outro continua cobrado"""
    _posto(tmp_path, 2780, "enxuga_efeitos", {}, ["agmyrlo1"])
    assert c.DepoisDoEnxuga(tmp_path).eff_fora == {"agmyrlo1"}
    _posto(tmp_path, 2870, "enxuga_pacotes", {"uvjunto.eff": "uvfica"}, ["uvrn04b1.eff", "uvjunto.eff", "uvrn04.spl"], vagas={})
    assert c.DepoisDoEnxuga(tmp_path).eff_fora == {"agmyrlo1", "uvrn04b1"}


def test_a_conta_e_a_do_jogo_da_instalacao(tmp_path):
    from types import SimpleNamespace
    (tmp_path / "override").mkdir()
    for n, corpo in (("spwi531.spl", "novo"), ("spwi101.spl", "mudado"), ("antigo.spl", "antigo")):
        (tmp_path / "override" / n).write_text(corpo)
    (tmp_path / "WeiDU.log").write_text("".join(f"~UNIVO_EET/UNIVO_EET.TP2~ #0 #{n} // x: v0.1\n" for n in (2180, 2190, 2745)))
    b = tmp_path / "univo_eet/backup/2745"
    b.mkdir(parents=True)
    (b / "UNINSTALL.2745").write_text("override/spwi531.spl\noverride/SPWI101.spl\nlang/pt_br/x.tra\n")
    (b / "spwi101.spl").write_text("de antes")
    l = SimpleNamespace(over={p.name.lower(): p for p in (tmp_path / "override").iterdir()})
    antes = c.como_era(l, tmp_path)
    assert {n: p.read_text() for n, p in antes.over.items()} == {"spwi101.spl": "de antes", "antigo.spl": "antigo"} and len(l.over) == 3
    assert c.como_era(l, tmp_path, 9999) is l


@PRECISA
def test_lancado_no_chao_age_em_quem_lanca():
    """31/12, em partida: sem projetil de area nem alvo escolhido, o efeito de alvo 2 nunca age, e a invocacao nao trazia ninguem"""
    m, ruim, vistos = c.montar(Leitor(COPIA)), set(), 0
    de_area = {eu for eu, pro in m.areas if pro not in m.projetil}  # o projetil deles entra na instalacao: aqui o numero ainda e 1
    for n, (b, _) in m.spl.items():
        if n in de_area:
            continue
        for h in range(0x72, 0x72 + 40 * struct.unpack_from("<H", b, 0x68)[0], 40):
            q, j = struct.unpack_from("<HH", b, h + 0x1E)
            if b[h + 0xC] == 4 and struct.unpack_from("<H", b, h + 0x26)[0] == 1:
                o, vistos = struct.unpack_from("<I", b, 0x6A)[0], vistos + 1
                ruim |= {n for z in range(o + 48 * j, o + 48 * (j + q), 48) if b[z + 2] == 2}
    assert not ruim and vistos > 100


def test_a_morte_do_orc_posta_pelo_2460_nao_conta():
    """31/12, leva 19: 161 feiticos que matam levam embaixo o 326 do UVRPORM, e so ele se desconta"""
    mata, orc, outro = ((op, r) for op, r in ((55, ""), (326, "UVRPORM"), (326, "UVOUTRO")))
    le = lambda *e: c.sem_o_posto_depois(c.so_efeitos(_magia(*e)), {c.DO_ORC})  # noqa: E731
    assert le(mata, orc) == le(mata) != le(mata, outro)


def test_vaga_com_porta_vale_o_menu_tirado_pelo_nome():
    """P390: o 2870 trocou "tira o menu da vaga 06" por "chama as portas"; a conferencia cobrava 1.074 arquivos certos"""
    import types

    import classes_do_livro as c
    e = lambda op, rec: bytes([op & 255, op >> 8]) + bytes(18) + rec.ljust(8, b"\0") + bytes(20)  # noqa: E731
    faz = lambda vagas, *efs: c.DepoisDoEnxuga.sem_porta(types.SimpleNamespace(vagas=vagas), list(efs))  # noqa: E731
    v, imune = {"uvpm04": "uvporta1", "uvpm06": "uvporta2"}, e(206, b"SPPR502")
    assert faz(v, e(172, b"UVPM06"), imune) == faz(v, e(146, b"UVPORTAS"), imune) == [b"porta", imune]
    assert faz(v, e(321, b"UVPM04"), e(206, b"UVPORTA2"), e(214, b"X")) == [e(214, b"X")]
    assert faz(v, imune) != faz(v, e(172, b"UVPM06"), imune), "quem nao tira menu nenhum continua diferente"
    assert faz({}, e(172, b"UVPM06")) == [e(172, b"UVPM06")]
