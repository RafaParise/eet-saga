"""o que conta como invenção de autor: nem original, nem renomeado pelo conversor, nem cópia"""
import json
import struct

import itens_de_autor as t

ORIG, IWD2 = {"ring30", "plat04"}, {"00amul30", "10ax1hho", "zzl6ma", "00brac03"}


def test_arquivo_do_conversor():
    assert t.do_iwd2("z0amul30", IWD2) == "00amul30" and t.do_iwd2("z1ax1hho", IWD2) == "10ax1hho" and t.do_iwd2("zzl6ma", IWD2) == "zzl6ma"
    assert t.do_iwd2("zbrac03z", IWD2) == "brac03" and t.do_iwd2("zring30z", IWD2, ORIG) == "ring30"
    assert t.do_iwd2("fcaml01", IWD2, ORIG) is None and t.do_iwd2("z0nada", IWD2, ORIG) is None


def test_separa_autor_de_copia():
    itens = {"plat04": "Placas +1", "z0amul30": "Amuleto do Norte", "uvj001": "Amuleto do Norte", "novo01": "Placas +3", "fcaml01": "Amuleto de Barreiras", "uvj063": "Amuleto de Barreiras",
             "uvrl4": "Azagaia Nossa +4", "zring30z": "Anel do Encanto"}
    assert t.separar(itens, ORIG, IWD2, {"placas"}) == {"Amuleto de Barreiras": ["fcaml01", "uvj063"]}


def test_novo_sem_julgamento_e_julgado_que_sumiu():
    tab = {"itens": {"velho": {}, "chapeu": {"nome_comum": True}}}
    assert t.faltas({"Coisa": ["novo", "uvj1"]}, tab) == (["novo (Coisa)"], ["velho"])
    assert t.faltas({"Coisa": ["velho"]}, tab) == ([], [])


def test_quem_criou_e_o_primeiro_e_nao_quem_mexeu(tmp_path):
    (tmp_path / "WeiDU.log").write_text("~MODA/MODA.TP2~ #0 #1 // a\n~MODB/MODB.TP2~ #0 #2 // b\n")
    for mod, c, un, ma in (("moda", 1, "override/x.itm\noverride/ring30.itm\n", "override/RING30.ITM\tmoda/backup/1/RING30.ITM\n"), ("modb", 2, "override/x.itm\n", "")):
        d = tmp_path / mod / "backup" / str(c)
        d.mkdir(parents=True)
        (d / f"UNINSTALL.{c}").write_text(un)
        (d / f"MAPPINGS.{c}").write_text(ma)
    assert t.quem_criou(tmp_path) == {"x": "moda #1"}


def test_key():
    b = b"KEY V1  " + struct.pack("<IIII", 0, 2, 24, 24) + b"RING30\0\0" + struct.pack("<HI", 0x3ED, 0) + b"OUTRO\0\0\0" + struct.pack("<HI", 0x3EE, 0)
    assert t.do_key(b) == {"ring30"}


def test_tabela_inteira():
    tab = json.loads(t.TABELA.read_text(encoding="utf-8"))
    assert all(x["grupo"] in tab["grupos"] and x["da"] and x["fonte"] and x["sugestao"] for x in tab["itens"].values())
