"""enxuga_pacotes.py e soma_pacotes.py, com casos inventados: a porta das vagas, o traco separado, a ficha corrigida e o pacote que outro arquivo tira pelo nome."""
import json
import struct

import pytest

import enxuga_pacotes as m
import habilidades_originais as h
import soma_pacotes as s

CAB = bytearray(0x72 + 0x28)
CAB[:8] = b"SPL V1  "
struct.pack_into("<IHI", CAB, 0x64, 0x72, 1, 0x72 + 0x28)


def spl(*efs):
    return m.feitico(CAB, list(efs))


def ops(d):
    return [m.op_rec(e) for e in m.corpo(d)[1]]


class Jogo:
    """leitor de mentira: {arquivo: bytes}"""
    def __init__(self, fs):
        self.fs, self.over = fs, {}

    def ler(self, n, e):
        return self.fs.get(f"{n}.{e}", b"")

    def nomes(self, e):
        return [f.rsplit(".", 1)[0] for f in self.fs if f.endswith("." + e)]


class Racas:
    def __init__(self, fs, nao_e_traco=(142, 72, 328, 321)):
        self.fs, self.nao = fs, nao_e_traco

    def spl(self, n):
        return self.fs[n], None

    def tracos(self, efs, _):
        return [e for e in efs if e["op"] not in self.nao]


def menu(*nomes):
    return ("2DA V1.0\n****\n ResRef Type\n" + "".join(f"{i} {n} 3\n" for i, n in enumerate(nomes))).encode()


def test_a_porta_da_vaga_aberta_e_a_unica_que_passa():
    vagas = ["vagaa", "vagab", "vagac"]
    portas = m.porta_de(vagas)
    abre = lambda t: m.efeito(214, rec=t)  # noqa: E731
    tira = lambda v: m.efeito(172, rec=v)  # noqa: E731
    imune = m.efeito(206, 2, tempo=9, rec="spwi112")
    antes = {f"{v}.spl": spl(abre(f"tab{v[-1]}")) for v in vagas} | {f"tab{v[-1]}.2da": menu(f"folha{v[-1]}") for v in vagas} | {f"folha{v[-1]}.spl": spl(tira(v), imune) for v in vagas}
    depois = {f"{v}.spl": spl(*m.abre_vaga([abre(f"tab{v[-1]}")], v, portas)) for v in vagas} | {f"tab{v[-1]}.2da": menu("folhaa") for v in vagas}
    depois |= {"folhaa.spl": spl(*m.folha([tira("vagaa"), imune], set(vagas))), "uvportas.spl": spl(*(m.efeito(146, p1=1, p2=1, rec=p) for p in portas.values()))}
    depois |= {f"{p}.spl": spl(m.efeito(321, rec=v), tira(v)) for v, p in portas.items()}
    a, b = s.Lado(Jogo(antes)), s.Lado(Jogo(depois))
    for v in vagas:
        (x,), (y,) = a.escolhas(v).values(), b.escolhas(v).values()
        assert x == y and y[1] == [v], "a mesma imunidade, e so some o menu da vaga aberta"
    del depois["uvporta2.spl"]
    assert list(s.Lado(Jogo(depois)).escolhas("vagab").values())[0][1] == [], "sem a porta, o menu ficaria: a soma tem de ver"


def test_um_pacote_por_traco_com_a_condicao_junto():
    icone, forca, magia, guarda, carisma = m.efeito(142, p2=1), m.efeito(44, 2, 1), m.efeito(166, 2, 50, 0, 9), m.efeito(318, 2, 3, 133, 0, "sr_x"), m.efeito(6, 2, -1)
    fogo = m.efeito(171, 2, tempo=9, rec="fogo")
    cab, base, pecas = m.separar(Racas({"sr_x": spl(icone, forca, magia, fogo, fogo, guarda, carisma)}), "sr_x")
    assert base == [icone]
    assert pecas[:3] == [(forca,), (magia,), (fogo, fogo)], "o poder duas vezes ao dia e um traco so"
    assert [m.op_rec(e)[0] for e in pecas[3]] == [318, 6] and m.op_rec(pecas[3][0])[1] == "@eu"
    assert m.separar(Racas({"uvs_n": spl(m.efeito(321, rec="sr_x"), icone, fogo)}), "uvs_n") is None, "o conserto do companheiro fica inteiro"
    assert m.separar(Racas({"uvs_y": spl(icone)}), "uvs_y") is None
    grafia = [m.separar(Racas({"sr_x": spl(icone, e)}), "sr_x")[2] for e in (fogo, fogo[:20] + b"FOGO" + fogo[24:])]
    assert grafia[0] == grafia[1], "o mesmo poder em maiusculas e minusculas e um traco so (UVDLUZ, 01/01/2027)"
    with pytest.raises(m.ex.NaoSei):
        m.separar(Racas({"sr_z": spl(forca, magia)}), "sr_z")


BLOCO = b'RE\n100AC\n160OB\n' + b'0 0 0 0 0 0 0 0 0 0 0 0 ""OB\nOB\n' * 2 + b'0 0 0 0 0 0 0 0 0 0 0 0 ""OB\n0 0 0 0 0"SR_X" "" AC\nRE\n'


def test_roteiro_e_tela_aplicam_um_por_traco():
    d = m.aplica_um_por_traco(BLOCO, {"sr_x": ["uvtrc001", "uvtrc002"]})
    assert list(s.Lado(Jogo({"a.bcs": d})).roteiros(["a"]).values()) == [["sr_x", "uvtrc001", "uvtrc002"]]
    with pytest.raises(m.ex.NaoSei):
        m.aplica_um_por_traco(BLOCO.replace(b"160OB", b"113OB"), {"sr_x": ["uvtrc001"]})
    t = m.tela("m_uvracd.lua", "{ raca = 1, magia = 'UVRX', ladrao = 'A' }", {"uvrx": ["uvtrc001"]})
    assert "magia = 'UVRX', tracos = { 'UVTRC001' }, ladrao" in t and m.tela("m_uvracd.lua", t, {"uvrx": ["uvtrc001"]}) == t
    x = m.tela("m_uvraca.lua", m.LUA_DA_TELA, {})
    assert "r.tracos" in x and m.tela("m_uvraca.lua", x, {}) == x


def test_ajuste_de_ladrao_da_raca_troca_de_nome(tmp_path):
    """leva 21: o minotauro (UVTMIN) e o gnoll (UVTGNO) tem o mesmo ajuste; o nome mora so na tabela da tela"""
    t = "{ raca = 1, magia = 'UVRMIN', ladrao = 'UVTMIN' }, { raca = 2, magia = 'UVRGNO', ladrao = 'UVTGNO' }"
    novo = m.tela("m_uvracd.lua", t, {}, {"uvtmin": "uvtgno"})
    assert novo == t.replace("'UVTMIN'", "'UVTGNO'")
    lados = []
    for i, x in enumerate((t, novo)):
        jogo, arq = Jogo({}), tmp_path / f"{i}.lua"
        arq.write_text(x)
        jogo.over = {"m_uvracd.lua": arq}
        lados.append(s.Lado(jogo).racas())
    assert lados[0]["ladrão da raça 1"] == ["uvtmin"] and lados[1]["ladrão da raça 1"] == ["uvtgno"]
    assert m.so_ladrao("uvtmin", t) and not m.so_ladrao("uvrmin", t) and not m.so_ladrao("uvtmin", t + "x = 'UVTMIN'")


def test_vaga_se_conhece_pelo_menu_que_tira():
    menu, opcao = (lambda n: spl(m.efeito(214, rec=n + "_x"))), (lambda n: spl(m.efeito(178, 2, 123, 4, 9), m.efeito(172, rec=n)))
    l = Jogo({"a3.spl": menu("a3"), "a4.spl": menu("a4"), "x3.spl": opcao("a3"), "x4.spl": opcao("a4"), "y3.spl": opcao("a3"), "z.spl": spl(m.efeito(178, 2, 123, 4, 9)), "w.spl": opcao("z")})
    v = lambda *ns: [{"codigo": n, "ext": "spl"} for n in ns]  # noqa: E731
    assert m.de_vaga(l, v("x3", "x4"))
    assert not m.de_vaga(l, v("x3", "y3")) and not m.de_vaga(l, v("x3", "z")) and not m.de_vaga(l, v("x3", "w"))  # o mesmo menu; nenhum; tira o que nao e menu


def test_quem_tira_pelo_nome():
    tira = lambda n: m.efeito(321, rec=n)  # noqa: E731
    nomes = lambda efs: [m.op_rec(e)[1] for e in efs]  # noqa: E731
    assert nomes(m.tira_todos([tira("sr_x")], {"sr_x": ["uvtrc001", "uvtrc002"]}, set(), "uvs_n")) == ["sr_x", "uvtrc001", "uvtrc002"]
    assert m.tira_todos([tira("morto")], {}, {"morto"}, "faxina") == [], "ninguem vivo da: a linha sai, e nao troca de nome"
    assert nomes(m.tira_todos([tira("vivo")], {}, {"morto"}, "faxina")) == ["vivo"]


def test_ficha_corrigida_e_a_sem_fonte():
    d = bytearray(0x300)
    struct.pack_into("<bb", d, 91, -128, 0)
    struct.pack_into("<b", d, 93, -106)
    j = Jogo({"sombra.cre": bytes(d)})
    x = {"fichas": ["sombra"], "campo": "eletricidade", "lugar": 91, "esta": -128, "certo": 100, "fonte": "livro"}
    y = {"fichas": ["sombra"], "campo": "magia", "lugar": 93, "esta": -106, "certo": 100, "fonte": "conta do mod. FALTA FONTE"}
    assert m.fichas(j, [x, y]) == ({"sombra": {91: 100}}, [("sombra", "magia")])
    assert m.fichas(j, [{**x, "esta": 77}]) == ({}, [])


def test_item_no_roteiro_so_em_acao_de_item():
    """31/12: as aspas vazias desalinhavam a busca, e tres roteiros ainda vestiam o anel que saiu"""
    ids = m.de_item("11 EquipItem(S:Object*)\n7 CreateCreature(S:NewObject*,P:Location*,I:Face*)")
    veste = b'AC\n11OB\n0 0 ""OB\nOB\n0 0 ""OB\n1 0 0 0 0"ANEL" "" AC\n'
    assert b'"NOVO"' in m.item_no_roteiro(veste, {"anel": "novo"}, ids, set())
    assert m.item_no_roteiro(veste.replace(b"11OB", b"7OB"), {"anel": "novo"}, ids, set()).count(b'"ANEL"') == 1


def test_a_soma_acusa_traco_perdido(tmp_path):
    raca = spl(m.efeito(142, p2=1), m.efeito(44, 2, 1))
    a, b = s.Lado(Jogo({"sr_x.spl": raca})), s.Lado(Jogo({"sr_x.spl": spl(m.efeito(142, p2=1)), "uvtrc001.spl": spl(m.efeito(44, 2, 1))}))
    assert a.de(["sr_x"]) == b.de(["sr_x", "uvtrc001"]) and a.de(["sr_x"]) != b.de(["sr_x"]) and a.de(["sr_x"]) != b.de(["sr_x", "uvtrc001", "uvtrc001"])
    assert h.efeito(m.efeito(44, 2, 1), 0)["prob"] == (0, 100) and json.dumps(m.porta_de(["b", "a"])) == '{"a": "uvporta1", "b": "uvporta2"}'


def test_prova_que_aplica_a_raca_leva_os_tracos():
    ps = {"sr_x": ["uvtrc001", "uvtrc002"]}
    a = ['SetGlobal("SUBRACE","LOCALS",1)', 'ApplySpellRES("SR_X",Myself)']
    assert m.com_tracos(a, ps) == a + ['ApplySpellRES("UVTRC001",Myself)', 'ApplySpellRES("UVTRC002",Myself)'] and m.com_tracos(a, {}) == a


def test_porta_nao_escreve_no_painel():
    cab = bytes(range(1, 0x73))
    d = m.calado(cab)
    assert len(d) == len(cab) and all(d[o:o + 4] == b"\xff" * 4 for o in (8, 12, 0x50, 0x54)) and d[0x3A:0x42] == bytes(8)
    assert all(d[i] == cab[i] for i in range(len(cab)) if not (8 <= i < 16 or 0x3A <= i < 0x42 or 0x50 <= i < 0x58))


def test_partes_nao_depende_de_maiuscula_no_nome_do_arquivo(tmp_path):
    """01/01/2027: a zero gravou UVTRC001.spl, e 109 tracos de raca pareciam perdidos"""
    (tmp_path / "univo_eet/enxuga_pacotes").mkdir(parents=True)
    (tmp_path / "override").mkdir()
    (tmp_path / "univo_eet/enxuga_pacotes/enxuga.json").write_text('{"partes": {"sr_x": ["uvtrc001"]}}', encoding="utf-8")
    (tmp_path / "override/UVTRC001.spl").write_bytes(b"")
    log = tmp_path / "WeiDU.log"
    log.write_text("~UNIVO_EET/UNIVO_EET.TP2~ #0 #2840 // antes\n", encoding="utf-8")
    assert m.partes(tmp_path) == {}
    log.write_text("~UNIVO_EET/UNIVO_EET.TP2~ #0 #2870 // um pacote\n", encoding="utf-8")
    assert m.partes(tmp_path) == {"sr_x": ["uvtrc001"]}


def test_mesmo_nome_de_outro_tipo_e_usuario():
    """01/01/2027: o bdamul11.itm usa o bdamul11.eff, e o 2870 o apagou"""
    assert m.pr.usuarios({("item", "x")}, "x", "eff") == {("item", "x")}
    assert m.pr.usuarios({("item", "x"), ("barra", "y")}, "x", "itm") == set() and m.pr.usuarios({("feitico", "x")}, "x", "spl") == set()


def test_o_nivel_de_quem_da_poder_nao_separa_o_traco():
    nivel = lambda e, n: e[:3] + bytes([n]) + e[4:]  # noqa: E731
    a, b = nivel(m.efeito(171, 2, rec="srffire", tempo=9), 0), nivel(m.efeito(171, 2, rec="SRFFIRE", tempo=9), 1)
    assert a != b and m.mesma_grafia(a) == m.mesma_grafia(b) and len(m.mesma_grafia(a)) == 48
    assert m.mesma_grafia(m.efeito(171, 2, 1, rec="x")) != m.mesma_grafia(m.efeito(171, 2, 2, rec="x"))  # parametro diferente: nao se junta sem fonte
    assert m.mesma_grafia(nivel(m.efeito(44, 2, 1), 1)) != m.mesma_grafia(nivel(m.efeito(44, 2, 1), 0))


def test_eff_de_quem_saiu_sai_junto():
    uso = {"a": {("feitico", "x")}, "b": {("feitico", "x"), ("feitico", "fica")}, "c": {("ficha", "x")}, "d": {("item", "i")}, "e": {("feitico", "x")}}
    assert m.sem_dono(uso, {("x", "spl"), ("i", "itm")}, ["e"]) == {"a", "d"}
