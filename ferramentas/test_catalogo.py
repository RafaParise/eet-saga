"""Testes do catalogo.py com jogo inventado (nenhum arquivo de jogo)."""
import importlib.util
import json
import struct
from pathlib import Path

import pytest

s = importlib.util.spec_from_file_location("catalogo", Path(__file__).with_name("catalogo.py"))
c = importlib.util.module_from_spec(s)
s.loader.exec_module(c)
PT = json.loads(c.PT.read_text(encoding="utf-8"))
TLK = ["", "Goblin Feio", "Espada Boa", "Bola de Fogo", "Bárbaro", "Matador de Magos", "<NO TEXT>"]


def cre(nome, anim, raca=1, classe=2, curto=0, kit=0):
    b = bytearray(0x2D4)
    b[:8] = b"CRE V1.0"
    struct.pack_into("<ii", b, 8, nome, curto)
    struct.pack_into("<I", b, 0x14, 35)
    struct.pack_into("<I", b, 0x28, anim)
    b[0x234], b[0x272], b[0x273] = 3, raca, classe
    struct.pack_into("<I", b, 0x244, kit)
    return bytes(b)


def ficha(marca, nome, ef=(), tipo=0, larga=True, golpe=None, nivel=0):
    n = 0x38 if golpe else 0
    b = bytearray(0x72 + n + 0x30 * len(ef))
    b[:8] = marca
    struct.pack_into("<ii", b, 8, 0, nome)
    b[0x18] = 4 if larga else 0
    struct.pack_into("<H", b, 0x1C, tipo)
    if marca[:3] == b"SPL":
        struct.pack_into("<I", b, 0x34, nivel)
    struct.pack_into("<IHI", b, 0x64, 0x72, bool(golpe), 0x72 + n)
    if golpe:
        lados, dados, bonus, dano = golpe
        b[0x72 + 0x16], b[0x72 + 0x18] = lados, dados
        struct.pack_into("<hH", b, 0x72 + 0x1A, bonus, dano)
    for i, (op, r) in enumerate(ef):
        p = 0x72 + n + 0x30 * i
        struct.pack_into("<H", b, p, op)
        b[p + 0x14:p + 0x1C] = r.encode().ljust(8, b"\0")
    return bytes(b)


def eff(op, r):
    b = bytearray(0x110)
    b[:8] = b"EFF V2.0"
    struct.pack_into("<I", b, 0x10, op)
    b[0x30:0x38] = r.encode().ljust(8, b"\0")
    return bytes(b)


class Falso:
    def __init__(self, arq, tmp=None, lua=""):
        self.arq, self.over = {k.lower(): v for k, v in arq.items()}, {}
        if lua:
            (tmp / "M_UVAPAD.LUA").write_text(lua, encoding="utf-8")
            self.over["m_uvapad.lua"] = tmp / "M_UVAPAD.LUA"

    def nomes(self, ext):
        return sorted(k[:-4] for k in self.arq if k.endswith("." + ext))

    def ler(self, n, ext):
        return self.arq.get(f"{n}.{ext}", b"")

    def txt(self, i):
        return TLK[i] if 0 <= i < len(TLK) else ""


BASE = {"animate.ids": b"IDS V1.0\r\n0xE400 GOBLIN_AXE\r\n0xE284 INVISIBLE_SMALL\r\n0x6100 FIGHTER_MALE_HUMAN\r\n", "race.ids": b"1 HUMAN\n161 GOBLIN\n",
        "class.ids": b"2 FIGHTER\n7 FIGHTER_MAGE\n", "kitlist.2da": b"2DA V1.0\n*\n ROWNAME LOWER MIXED HELP ABILITIES PROFICIENCY UNUSABLE CLASS KITIDS\n0 RESERVE * * * * * * * *\n1 BARBARIAN 4 4 0 X 1 1 2 0x00004001\n"}


def linhas(arq, **k):
    return {(x[0], x[1]): x for x in c.monta(Falso({**BASE, **arq}, **k), c.Origem({"BG1": {"gob.cre"}, "BG2": {"gob.cre"}}), PT)}


def test_criatura_com_nome_raca_classe_modelo_e_origem():
    x = linhas({"gob.cre": cre(1, 0xE400, 161)})["Criatura", "gob"]
    assert x[2:] == ("Goblin Feio", True, "BG1 e BG2", "Goblin, Guerreiro", "0xE400 Goblin com machado", "nível 3, 35 XP")


def test_nome_curto_vale_quando_o_longo_falta_e_no_text_nao_e_nome():
    assert linhas({"a.cre": cre(-1, 0xE400, curto=1)})["Criatura", "a"][2:4] == ("Goblin Feio", True)
    assert linhas({"a.cre": cre(6, 0xE400)})["Criatura", "a"][2:4] == ("Goblin com machado, sem nome no jogo", False)


def test_kit_da_ficha_vem_com_as_metades_trocadas():
    assert linhas({"a.cre": cre(1, 0x6100, kit=0x40010000)})["Criatura", "a"][5] == "Humano, Bárbaro"
    assert linhas({"a.cre": cre(1, 0x6100, kit=0x40000000)})["Criatura", "a"][5] == "Humano, Guerreiro"


def test_ajudante_de_cena_ganha_descricao_e_nao_nome():
    x = linhas({"a.cre": cre(-1, 0xE284)})["Criatura", "a"]
    assert x[3] is False and x[2].startswith("Ajudante de cena")


def test_animacao_usada_fora_da_lista_aparece_sem_nada():
    v = linhas({"a.cre": cre(1, 0x1234)})
    assert v["Animação", "0x1234"][2] == ""


def test_item_sem_nome_e_descrito_pelo_golpe():
    v = linhas({"m.itm": ficha(b"ITM V1  ", -1, tipo=28, larga=False, golpe=(6, 1, 2, 3)), "s.itm": ficha(b"ITM V1  ", 2, tipo=20)})
    assert v["Item", "m"][2] == "Arma ou poder de criatura, sem nome no jogo: 1d6+2 cortante"
    assert v["Item", "s"][2:6] == ("Espada Boa", True, "não identificada", "Espada grande")


def test_efeito_interno_herda_o_nome_de_quem_o_lanca_ate_pela_cadeia_e_pelo_eff():
    v = linhas({"fogo.spl": ficha(b"SPL V1  ", 3, [(146, "p1")], tipo=1, nivel=3), "p1.spl": ficha(b"SPL V1  ", -1, [(177, "x")]), "x.eff": eff(146, "p2"),
                "p2.spl": ficha(b"SPL V1  ", -1), "so.spl": ficha(b"SPL V1  ", -1), "nega.spl": ficha(b"SPL V1  ", 3, [(206, "so")])})
    assert v["Magia", "fogo"][2:6] == ("Bola de Fogo", True, "não identificada", "Magia de mago, nível 3")
    assert v["Magia", "p1"][2] == "Efeito interno de «Bola de Fogo» (fogo)"
    assert "Bola de Fogo" in v["Magia", "p2"][2]
    assert "ligado a" in v["Magia", "so"][2]  # imunidade cita a magia, mas não a lança


def test_ciclo_de_magias_termina():
    v = linhas({"a.spl": ficha(b"SPL V1  ", -1, [(146, "b")]), "b.spl": ficha(b"SPL V1  ", -1, [(146, "a")])})
    assert "sem dono" in v["Magia", "a"][2]
    # e também quando quem entra no ciclo tem nome
    v = linhas({"f.spl": ficha(b"SPL V1  ", 3, [(146, "a")]), "a.spl": ficha(b"SPL V1  ", -1, [(146, "b")]), "b.spl": ficha(b"SPL V1  ", -1, [(146, "a")])})
    assert (v["Magia", "a"][2], v["Magia", "b"][2]) == ("Efeito interno de «Bola de Fogo» (f)", "Efeito interno de «Bola de Fogo» (a)")


@pytest.mark.parametrize("simbolo,nome", [("MAGE_FEMALE_ELF_LOW", "Maga elfa, corpo simples (não muda com a armadura)"), ("mage_male_halfling", "Mago halfling"), ("TROLL", "Troll"), ("UV_PASSO_TROLL__7_16_3", "Troll, passo 7 e porte 3"), ("UV_PASSO_TROLL", "Troll, no passo do outro jogo"), ("UV_PASSO_NADA__7_16_3", ""), ("UV_OLHOS_FULANO", "Corpo com os olhos de Fulano"), ("NADA_DISSO", "")])
def test_nome_da_animacao(simbolo, nome):
    assert c.nome_animacao(simbolo, PT) == nome


def test_classe_composta_e_qualquer():
    assert c.nome_simbolo("FIGHTER_MAGE_THIEF", PT, "classes") == "Guerreiro / Mago / Ladrão"
    assert c.nome_simbolo("MAGE_ALL", PT, "classes") == "Mago (qualquer)"
    assert c.nome_simbolo("XYZ", PT, "classes") == ""


LUA = "uvModelos = {\n  { id = 22016, raca = 0, sexo = 1, tipo = 0, nome = 'Guerreiro humano, clássico do BG1' },\n  { id = 22017, raca = 0, sexo = 1, nome = 'Guerreiro humano, clássico do BG1' },\n}"


def test_modelo_nosso_ganha_nome_e_o_eekeeper_ganha_proposta(tmp_path):
    ids = b"0x5600 UV_APARENCIA_5600\n0x5601 UV_APARENCIA_5601\n"
    v = linhas({"animate.ids": ids}, tmp=tmp_path, lua=LUA)
    assert v["Animação", "0x5600"][2:5] == ("Guerreiro humano, clássico do BG1", True, "nosso (univo_aparencia)")
    ruins = c.do_eekeeper(Falso({**BASE, "animate.ids": ids}, tmp_path, LUA), PT)
    assert ruins[0][2].endswith("proposto UV_GUERREIRO_HUMANO_CLASSICO_DO_BG1")
    assert ruins[1][2].endswith("proposto UV_GUERREIRO_HUMANO_CLASSICO_DO_BG1_5601")  # igual ao anterior: leva o número


def test_eekeeper_acusa_kit_sem_nome_repetido_e_simbolo_repetido():
    kits = BASE["kitlist.2da"] + b"2 K2 4 4 0 X 1 1 2 0x4002\n3 K3 0 0 0 X 1 1 2 0x4003\n"
    r = c.do_eekeeper(Falso({**BASE, "kitlist.2da": kits, "race.ids": b"163 SVIRFNEBLIN\n189 SVIRFNEBLIN\n"}), PT)
    assert ("kit", "K3", "sem nome") in r and ("raça", "163 e 189", "mesmo símbolo: SVIRFNEBLIN") in r
    assert any(x[0] == "kit" and x[2].startswith("mesmo nome") for x in r)
    assert c.do_eekeeper(Falso(BASE), PT) == []
    assert len(c.sem_motivo(r, {"kit:K3": "porque sim"})) == len(r) - 1


def test_origem_e_do_primeiro_mod_que_escreveu(tmp_path):
    (tmp_path / "WeiDU.log").write_text("// log\n~IWD1_EET/IWD1_EET.TP2~ #7 #1 // x\n~STRATAGEMS/SETUP-STRATAGEMS.TP2~ #0 #10 // y\n~NOVO/NOVO.TP2~ #0 #1 // z\n")
    for p, t in (("weidu_external/iwd1_eet/backup/1", "override/IDGOB.cre\n"), ("weidu_external/backup/stratagems/10", "override/idgob.cre\noverride/scs.spl\n"), ("novo/backup/1", "override\\n.itm\n")):
        (tmp_path / p).mkdir(parents=True)
        (tmp_path / p / f"UNINSTALL.{p.rsplit('/', 1)[1]}").write_text(t)
    o = c.Origem({"BG2": {"velho.cre"}}, tmp_path)
    assert [o("idgob", "cre"), o("scs", "spl"), o("n", "itm"), o("VELHO", "cre"), o("z", "cre")] == ["Icewind Dale 1", "mod SCS (Stratagems)", "mod novo", "BG2", "não identificada"]


def test_busca_sem_acento_e_codigo_exato_primeiro():
    v = [("Item", "barbaro2", "x", True, "", "", "", ""), ("Kit", "k", "Bárbaro", True, "", "Guerreiro", "", ""), ("Item", "barbaro", "y", True, "", "", "", "")]
    assert [x[1] for x in c.busca(v, "BARBARO")] == ["barbaro", "k", "barbaro2"]
    assert [x[1] for x in c.busca(v, "guerreiro barbaro")] == ["k"]


def test_pagina_nao_deixa_o_texto_fechar_o_script_e_relatorio_conta():
    v = [("Item", "a", "</script>", True, "BG1", "", "", ""), ("Item", "b", "desc", False, "BG1", "", "", ""), ("Animação", "0x1", "", False, "", "", "", "")]
    assert c.pagina(v).count("</script>") == 1
    t = c.relatorio(v, [("kit", "K", "sem nome")], {})
    assert "| Item | 2 | 1 | 1 | 0 |" in t and "| Animação | 1 | 0 | 0 | 1 |" in t and "1 por resolver" in t


def test_vocabulario_sem_repetido():
    v = [x.lower() for x in PT["animacoes"].values()]
    assert sorted({x for x in v if v.count(x) > 1}) == []


def test_magia_solta_ganha_dono_por_criatura_tabela_tela_roteiro_ids_e_codigo(tmp_path):
    vazia = ficha(b"SPL V1  ", -1)
    dono = bytearray(cre(1, 0xE400) + b"conhece\0" + bytes(4))
    struct.pack_into("<II", dono, 0xA0, 0x2D4, 1)
    arq = {f"{n}.spl": vazia for n in ("conhece", "natab", "natela", "norot", "sppr101", "fogaol1b", "uvkl0a", "ligada", "nada")}
    v = linhas({**arq, "gob.cre": bytes(dono), "clab.2da": b"2DA V1.0\n*\n L1\nA AP_NATAB\n", "r.bcs": b'SC\n10 0 0 0 0"NOROT" ""OB', "spell.ids": b"1101 CLERIC_BLESS\n",
                "fogaol1.spl": ficha(b"SPL V1  ", 3, [(321, "ligada")])}, tmp=tmp_path, lua="usa('NATELA')")
    d = {n: v["Magia", n][2] for n in ("conhece", "natab", "natela", "norot", "sppr101", "fogaol1b", "uvkl0a", "ligada", "nada")}
    assert d == {"conhece": "Poder de criatura: «Goblin Feio» (gob)", "natab": "Poder ou efeito da tabela clab.2da", "natela": "Usada pela tela do jogo (m_uvapad.lua)",
                 "norot": "Lançada pelo roteiro r.bcs", "sppr101": "No SPELL.IDS: CLERIC_BLESS", "fogaol1b": "Parte de «Bola de Fogo» (fogaol1), pelo código",
                 "uvkl0a": "Tinta da janela de aparência: couro, cor 10", "ligada": "Efeito interno ligado a «Bola de Fogo» (fogaol1)", "nada": "Efeito interno sem dono achado (veio de: não identificada)"}


def test_efeito_da_criatura_nos_dois_formatos():
    for velho in (0, 1):
        passo, op, r = (0x108, 8, 0x28) if velho else (0x30, 0, 0x14)
        e = bytearray(passo)
        struct.pack_into("<H", e, op, 146)
        e[r:r + 4] = b"PODE"
        d = bytearray(cre(1, 0xE400) + e)
        d[0x33] = velho
        struct.pack_into("<II", d, 0x2C4, 0x2D4, 1)
        assert list(c.da_criatura(bytes(d))) == ["pode"]


def test_origem_pelo_pacote_e_sod_some_quando_o_bg1_tem():
    o = c.Origem({"BG1": {"a.cre", "bdorc.cre"}, "SoD": {"a.cre", "b.cre", "bdorc.cre"}}, pacote=lambda n, e: "uvcores.bif")
    o.mods = {"uvcores.bif": "univo_aparencia"}
    assert [o("a", "cre"), o("b", "cre"), o("bdorc", "cre"), o("uvkl0a", "spl")] == ["BG1", "SoD", "SoD", "nosso (univo_aparencia)"]


def test_as_lobas_tem_nome_e_proposta(tmp_path):
    arq = {**BASE, "animate.ids": b"0x7E10 UV_APARENCIA_7E10\n"}
    assert "proposto UV_LOBISOMEM_FEMEA" in c.do_eekeeper(Falso(arq, tmp_path, LUA), PT)[0][2]


def test_magias_nossas_de_atributo_e_pericia():
    prof = b"2DA V1.0\n0\n ID NAME_REF\nLARGE_SWORD 89 2\n"
    v = linhas({"uvn215.spl": ficha(b"SPL V1  ", -1, [(15, "")]), "uvdc893.spl": ficha(b"SPL V1  ", -1), "uvpe992.spl": ficha(b"SPL V1  ", -1), "weapprof.2da": prof})
    assert v["Magia", "uvn215"][2] == "Raça nova: Destreza vira 15"
    assert v["Magia", "uvdc893"][2] == "Classe dupla: devolve 3 estrela(s) em Espada Boa"
    assert "sem dono" in v["Magia", "uvpe992"][2]  # perícia que o jogo não tem


def test_magia_lancada_por_conversa_e_magia_com_o_codigo_do_item():
    s = ficha(b"SPL V1  ", -1)
    v = linhas({"fala.spl": s, "d.dlg": b'DLG V1.0 ApplySpellRES("FALA",Player1)', "arco.spl": s, "arco.itm": ficha(b"ITM V1  ", 2, tipo=15)})
    assert v["Magia", "fala"][2] == "Lançada pela conversa d.dlg"
    assert v["Magia", "arco"][2] == "Efeito do item «Espada Boa», de mesmo código"


def test_buscar_sem_dizer_o_arquivo_usa_o_guardado(tmp_path, monkeypatch, capsys):
    monkeypatch.setattr(c, "CASA", tmp_path / "casa")
    with pytest.raises(SystemExit):
        c.main(["--buscar", "x"])  # nada guardado ainda: diz como montar
    assert "monte antes" in capsys.readouterr().err
    c.CASA.mkdir()
    (c.CASA / "catalogo.json").write_text(json.dumps({"linhas": [["Item", "sw1", "Espada Ácida", True, "BG1", "", "", ""]]}), encoding="utf-8")
    assert c.main(["--buscar", "acida"]) == 0 and "sw1 | Espada Ácida" in capsys.readouterr().out
    assert c.main(["--buscar", "nadinha"]) == 1
