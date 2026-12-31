"""Conversor da equipe (equipe_padrao.py) com ficha e jogo falsos: nada do jogo comprado entra aqui."""
from pathlib import Path
import struct

import equipe_padrao as ep


def spl(efeitos):
    """magia de um cabecalho; efeitos = [(opcode, p1, p2, timing, recurso)]"""
    d = bytearray(0x72 + 40)
    struct.pack_into("<IHI", d, 0x64, 0x72, 1, 0x72 + 40)
    struct.pack_into("<HH", d, 0x72 + 0x1E, len(efeitos), 0)
    for op, p1, p2, tempo, rec in efeitos:
        f = bytearray(48)
        struct.pack_into("<HBBiI", f, 0, op, 2, 1, p1, p2)
        f[0xC] = tempo
        f[0x14:0x1C] = ep.nome8(rec)
        d += f
    return bytes(d)


class Jogo:
    def __init__(self, **arq):
        self.arq = arq

    def ler(self, nome, ext):
        return self.arq.get(f"{nome}_{ext}", b"")


def ficha(raca, efeitos=(), sabe=(), itens=(), voz=0):
    cab = bytearray(0x2D4)
    cab[:8], cab[0x33], cab[0x234], cab[0x272] = b"CRE V1.0", 1, 1, raca
    struct.pack_into("<i", cab, 0xA4, voz)
    struct.pack_into("<I", cab, 0x2B8, 0x2D4)
    f = ep.Ficha(bytes(cab) + bytes(80))
    f.efeitos, f.itens = list(efeitos), [ep.nome8(i) + bytes(12) for i in itens]
    for nome, vezes in sabe:
        f.inata(nome, vezes)
    c = f.bytes()
    h = bytearray(0x64)
    h[:8], h[8:12] = b"CHR V2.0", b"Nome"
    struct.pack_into("<II", h, 0x28, 0x64, len(c))
    return bytes(h) + c


def abrir(chr_):
    o, n = struct.unpack_from("<II", chr_, 0x28)
    assert o + n == len(chr_)
    return ep.Ficha(chr_[o:])


def ops(f):
    return [struct.unpack_from("<IIIiI", e, 8)[0::3] for e in f.efeitos]


def test_drow_refaz_o_pacote_com_os_indices_deste_jogo():
    jogo = Jogo(sr_drow_spl=spl([(142, 0, 211, 9, ""), (19, 1, 0, 1, ""), (171, 0, 0, 9, "UVDLUZ"), (171, 0, 0, 9, "SRFFIRE"),
                                 (171, 0, 0, 9, "SRFFIRE")]), uvdluz_spl=b"x", srffire_spl=b"x")
    velho = [ep.efeito(142, 0, 149, pai="SR_DROW"), ep.efeito(233, 1, 90), ep.efeito(187, 3, variavel="SUBRACE")]
    novo, _, _, ruins = ep.converter(ficha(2, velho, [("SRFFIRE", 3)]), jogo, [], ep.Sons([]))
    f = abrir(novo)
    assert not ruins
    icones = [struct.unpack_from("<I", e, 0x18)[0] for e in f.efeitos if struct.unpack_from("<I", e, 8)[0] == 142]
    assert icones == [211]  # o 149 era do outro jogo
    assert sorted(op for op, _ in ops(f)) == [142, 187, 233]  # o atributo (timing 1) nao soma de novo
    memo = [ep.txt(m[:8]) for _, ms in f.grupos for m in ms]
    assert sorted(memo) == ["SRFFIRE", "SRFFIRE", "UVDLUZ"]
    assert sorted(ep.txt(m[:8]) for m in f.sabe) == ["SRFFIRE", "UVDLUZ"]


def test_condicao_de_classe_do_mod_e_respeitada():
    jogo = Jogo(sr_hlgho_spl=spl([(142, 0, 5, 9, ""), (318, 205, 115, 0, "SR_HLGHO"), (91, 5, 0, 9, ""), (171, 0, 0, 9, "SPCL412")]), spcl412_spl=b"x")
    sub = [ep.efeito(187, 8, variavel="SUBRACE")]
    feiticeira = abrir(ep.converter(ficha(5, sub), jogo, [], ep.Sons([]))[0])
    ladra = abrir(ep.converter(ficha(5, sub, [("SPCL412", 1)]), jogo, [], ep.Sons([]))[0])
    assert not feiticeira.sabe and sorted(op for op, _ in ops(feiticeira)) == [142, 187]
    assert len(ladra.sabe) == 1 and 91 in [op for op, _ in ops(ladra)]


def test_quem_nao_tem_sub_raca_recebe_a_padrao_e_item_que_falta_e_problema():
    jogo = Jogo(uvs_omon_spl=spl([(142, 0, 9, 9, "")]), bdhamm03_itm=b"x")
    novo, _, _, ruins = ep.converter(ficha(7, itens=["T-HAMM03", "NADA"]), jogo, [], ep.Sons([]))
    f = abrir(novo)
    assert ep.txt(f.itens[0][:8]) == "BDHAMM03" and ruins == ["item NADA nao existe no jogo"]
    assert [struct.unpack_from("<i", e, 0x14)[0] for e in f.efeitos if ep.variavel(e) == "SUBRACE"] == [21]


def test_voz_do_bg1_fica_200000_adiante():
    sons = ep.Sons([""] * 3 + ["OUTRO"])
    sons.values_.add(ep.BG1 + 5)
    assert ep.voz(5, [], sons) == ep.BG1 + 5
    assert ep.voz(1, ["", "OUTRO"], sons) == 3
    assert ep.voz(1, ["", "SUMIU"], sons) == -1


def test_biografia_acompanha_o_chr(tmp_path):
    (tmp_path / "HEROI.chr").write_bytes(b"x")
    assert ep.biografia(tmp_path / "HEROI.chr") is None
    (tmp_path / "heroi.BIO").write_bytes(b"nasceu no escuro")
    assert ep.biografia(tmp_path / "HEROI.chr") == b"nasceu no escuro"


def test_biografia_revista_e_sobrenome_so_entram_depois_de_ele_ler(tmp_path, monkeypatch):
    monkeypatch.setattr(ep, "NOVAS", tmp_path / "novas")
    ep.NOVAS.mkdir()
    (ep.NOVAS / "OGBERSER.txt").write_text("Bodil nasceu.\n\nCresceu.\n", encoding="utf-8")
    chr_ = tmp_path / "ogberser.chr"
    chr_.write_bytes(b"CHR V2.0" + b"Boddil Gunnhildr".ljust(32, b"\0") + b"resto")
    chr_.with_suffix(".bio").write_bytes(b"velha")
    assert ep.biografia(chr_) == b"velha" and ep.com_nome(chr_.read_bytes(), chr_.stem) == chr_.read_bytes()
    (ep.NOVAS / "LIDAS.txt").write_text("")
    assert ep.biografia(chr_) == b"  Bodil nasceu.\r\n  Cresceu."
    b = ep.com_nome(chr_.read_bytes(), chr_.stem)
    assert len(b) == len(chr_.read_bytes()) and ep.txt(b[8:0x28]) == "Bodil Hornraven" and b.endswith(b"resto") and ep.com_nome(b, "OBBLADE") == b


def test_a_lista_da_criacao_conhece_os_nomes_de_antes_e_os_de_hoje():
    menu = (Path(ep.__file__).parent.parent / "mods/iwd2_ui/menus/CHARGEN.menu").read_text(encoding="utf-8", errors="replace")
    assert all(f"'{n}'" in menu for n in (*ep.NOMES.values(), "Valkyrja Hilde", "Boddil Gunnhildr"))


def test_cor_da_sub_raca_continua_antes_da_cor_do_rupert():
    jogo = Jogo(sr_drow_spl=spl([(7, 0, 0, 9, "")]))
    velho = [ep.efeito(7, 0, 0, pai="SR_DROW"), ep.efeito(7, 66, 0, pai="JL#PE066"), ep.efeito(187, 3, variavel="SUBRACE", especial=1)]
    f = abrir(ep.converter(ficha(2, velho), jogo, [], ep.Sons([]))[0])
    assert [struct.unpack_from("<I", e, 0x14)[0] for e in f.efeitos if struct.unpack_from("<I", e, 8)[0] == 7] == [0, 66]


def test_remontar_sem_mudar_nada_preserva_as_listas():
    a = abrir(ficha(1, [ep.efeito(233, 2, 90)], [("X", 2)], ["ITEM"]))
    b = ep.Ficha(a.bytes())
    assert (a.efeitos, a.sabe, a.itens, a.grupos, a.posicoes) == (b.efeitos, b.sabe, b.itens, b.grupos, b.posicoes)


def tlk(pasta, textos):
    pasta.mkdir(parents=True, exist_ok=True)
    for n in ep.TLKS:
        ep.gravar_tlk(pasta / n, 0, [(bytes(18), x) for x in textos])


def textos(pasta, n="dialog.tlk"):
    return [t for _, t in ep.ler_tlk(pasta / n)[1]]


def test_biografia_vai_ao_fim_do_tlk_e_repetir_nao_duplica(tmp_path):
    tlk(tmp_path, [b"a", b"b"])
    refs = ep.por_biografias(tmp_path, {"X": b"um", "Y": b"dois"}, {})
    assert refs == {"X": 2, "Y": 3} and textos(tmp_path) == textos(tmp_path, "dialogf.tlk") == [b"a", b"b", b"um", b"dois"]
    assert ep.por_biografias(tmp_path, {"X": b"novo", "Y": b"dois", "Z": b"tres"}, refs) == {"X": 2, "Y": 3, "Z": 4}
    assert textos(tmp_path) == [b"a", b"b", b"novo", b"dois", b"tres"]
    ep.tirar_biografias(tmp_path, {"X": 2, "Y": 3, "Z": 4})
    assert textos(tmp_path) == [b"a", b"b"]


def test_desfazer_nao_muda_o_numero_de_texto_alheio(tmp_path):
    tlk(tmp_path, [b"a", b"nosso", b"de outro mod"])
    ep.tirar_biografias(tmp_path, {"X": 1})
    assert textos(tmp_path) == [b"a", b"", b"de outro mod"]


def test_ficha_leva_a_variavel_da_biografia():
    f = abrir(ep.com_variavel(ficha(1, itens=["X"]), 4))
    assert [(ep.variavel(e), struct.unpack_from("<i", e, 0x14)[0]) for e in f.efeitos] == [("UVBIO", 4)] and len(f.itens) == 1


def test_bloco_entra_no_comeco_uma_vez_e_sai_inteiro():
    d = b"SC\nCR\nresto\nCR\nSC\n"
    um = ep.trocar_bloco(d, b"", b"CR\num\nCR\n")
    dois = ep.trocar_bloco(um, b"CR\num\nCR\n", b"CR\ndois\nCR\n")
    assert dois == b"SC\nCR\ndois\nCR\nCR\nresto\nCR\nSC\n"
    assert ep.trocar_bloco(dois, b"CR\ndois\nCR\n", b"") == d


def test_um_bloco_por_lugar_e_scripts_de_todas_as_campanhas():
    baf = ep.baf_biografias({"X": 900, "Y": 901})
    assert baf.count("IF\n") == 12 and "SetPlayerSound(Player6,901,74)" in baf
    assert ep.mundos(b"2DA V1.0\n*\n   WORLDSCRIPT\nSOA BALDUR x\nBG1 BALDUR x\n\nSOD BDBALDUR x\nZ *\n") == ["baldur", "bdbaldur"]


def test_registro_antigo_ainda_serve(tmp_path):
    (tmp_path / ep.REGISTRO).write_text('["characters/A.chr"]')
    assert ep.ler_registro(tmp_path) == ({"characters/A.chr"}, {}, b"", [])


def test_sai_so_o_menor_lote_e_os_lugares_acompanham():
    chr_ = ficha(7, itens=["T-HAMM03", "T-HAMM03", "HELM01"])
    f = abrir(chr_)
    f.itens = [it[:10] + struct.pack("<H", q) + it[12:] for it, q in zip(f.itens, (40, 37, 0))]
    f.posicoes = struct.pack("<40H", 2, *[0xFFFF] * 8, 0, 1, *[0xFFFF] * 27, 3, 0)
    c = f.bytes()
    h = bytearray(chr_[:0x64])
    struct.pack_into("<I", h, 0x2C, len(c))
    novo, qtd = ep.sem_lote(bytes(h) + c, "T-HAMM03")
    g = abrir(novo)
    assert qtd == 37 and [ep.txt(i[:8]) for i in g.itens] == ["T-HAMM03", "HELM01"]
    lugares = struct.unpack("<40H", g.posicoes)
    assert (lugares[0], lugares[9], lugares[10], lugares[38], lugares[39]) == (1, 0, 0xFFFF, 3, 0)
    assert ep.sem_lote(novo, "T-HAMM03") == (novo, 0)  # um lote so: fica
