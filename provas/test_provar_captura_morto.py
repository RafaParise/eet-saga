"""provar_captura_morto: a captura na BD6100 com dois mortos, um convidado vivo, a chegada ao Passeio e a recarga"""
import struct
from collections import Counter

import provar_captura_morto as m


def test_a_ordem_da_partida():
    fs = m.fases()
    onde = lambda q, de=0: next(i for i, x in enumerate(fs) if i >= de and q in x[2])  # noqa: E731
    vai, morre, captura, anda = onde("MoveToArea('BD6100')"), onde('Kill("CORAN")'), onde('"BD6100",5'), onde("MoveToArea('AR0700')")
    assert vai < morre < onde("SaveGame") < captura < onde("SaveGame", captura) < anda < onde('"AR0700",5') < onde("SaveGame", anda) < onde("LoadGame") < onde("SaveGame", onde("LoadGame"))
    assert sum("SaveGame" in x[2] for x in fs) == len(m.PARADAS) == 4  # o jogo guarda no maximo quatro saves rapidos
    assert "Kill" in fs[8][2] and "SaveGame" in fs[9][2] and "fim" in fs[-1][2]  # os numeros que o passos() espera
    assert "SaveGame" in fs[12][2] and "SaveGame" in fs[16][2] and "LoadGame" in fs[17][2] and "SaveGame" in fs[18][2]


def test_sem_pasta_nao_joga(tmp_path):
    assert m.main([str(tmp_path), str(tmp_path / "nada"), "--so-comparar"]) == 2


def test_so_a_regua_ganha_nome(monkeypatch):
    visto = {}
    monkeypatch.setattr(m, "montar", lambda base, equipe, marca: visto.update(equipe=equipe, marca=marca) or b"")
    ficha = bytes(0x280) + b"None".ljust(32, b"\0")
    m.so_a_regua(b"", [(b"r", ficha)] * 5)
    assert not visto["marca"] and [x[1][0x280:0x284] for x in visto["equipe"]] == [b"None"] * 4 + [b"UVT4"]


def dois(coran, uvt4, fica=(0, 0)):
    return {"mortos": {"CORAN": coran, "UVT4": uvt4}, "chao": {"AR0602": {"itens": 9, "CORAN": 0, "UVT4": 0}, "BD6100": {"itens": 3, "CORAN": fica[0], "UVT4": fica[1]}}}


ANTES = {"mortos": {"CORAN": (False, "BD6100", 3, 0), "UVT4": (True, "BD6100", 2, 0)}, "chao": {"BD6100": {"itens": 30, "CORAN": 1, "UVT4": 1}}}


def test_iguais_passa_e_cada_diferenca_reprova():
    fora = (False, "", 128, 0)
    assert m.comparar(ANTES, dois(fora, fora)) == []
    assert m.comparar(ANTES, dois((False, "AR0602", 3, 0), fora))
    assert m.comparar(ANTES, dois(fora, fora, (0, 1)))


def test_sem_mortos_ou_sem_chegar_nao_prova():
    fora = (False, "", 128, 0)
    assert m.comparar({**ANTES, "mortos": {}}, dois(fora, fora))[0].startswith("SEM PROVA")
    assert m.comparar(ANTES, ANTES)[0].startswith("SEM PROVA")


def test_pilhas_uma_vez_e_no_lugar():
    def z(**onde):
        return {"chao": {n: {"itens": 5, **{q: x[i] for i, q in enumerate(m.MARCA)}} for n, x in onde.items()}}
    assert m.pilhas(z(AR0700=(1, 1), BD6100=(0, 0))) == []
    assert len(m.pilhas(z(BD6100=(0, 0)))) == 2  # como hoje: sumiram
    assert len(m.pilhas(z(AR0700=(1, 0), BD6100=(0, 1)))) == 1  # uma ficou para tras
    assert len(m.pilhas(z(AR0700=(1, 1), BD6100=(1, 0)))) == 1  # dobrada
    assert len(m.pilhas(z(AR0700=(2, 1)))) == 1


def viagem(bau=("A", "B", "X", "P"), chao=(), recarga=None, sujo=False, area="BD6100"):
    def d(area, itens, baus):
        return {"area": area, "itens": Counter(itens), "baus": baus}
    la = {("AR0700.ARE", "UVESCOMB"): list(bau), ("AR0700.ARE", ""): list(chao)}
    return {"antes": d(area, ["A", "B"], {("BD6100.ARE", ""): ["P"]}), "bg2": d("AR0602", [], {}), "passeio": d("AR0700", [], la),
            "recarga": d("AR0700", [], la if recarga is None else recarga), "convidado": Counter(["X"]), "sujo": sujo}


def test_mochilas_inteiras_e_recarga_igual():
    assert m.comparar_mochilas(viagem(), True) == []
    assert len(m.comparar_mochilas(viagem(bau=("A", "X", "P")), True)) == 3  # sumiu da equipe (e da conta junta)
    assert "Minsc" in m.comparar_mochilas(viagem(bau=("A", "B", "P")), True)[0]  # sumiu so a do convidado
    assert "pilhas" in m.comparar_mochilas(viagem(bau=("A", "B", "X")), True)[0]
    assert m.comparar_mochilas(viagem(bau=("A", "B", "X")), False) == []  # sem o conserto a pilha some mesmo: aviso, nao defeito novo
    assert "recarregar" in m.comparar_mochilas(viagem(recarga={("AR0700.ARE", "UVESCOMB"): ["A", "B", "X", "P"], ("AR0700.ARE", ""): ["P"]}), True)[0]


def test_sem_recarga_ou_no_lugar_errado_nao_prova():
    assert m.comparar_mochilas(viagem(sujo=True), True)[0].startswith("SEM PROVA")
    assert m.comparar_mochilas(viagem(area="BG2600"), True)[0].startswith("SEM PROVA")


def test_o_minsc_da_equipe_e_nao_o_da_area_dele(tmp_path):
    def ficha(ea, item):
        b = bytearray(0x2D4 + 20)
        b[0x270], b[0x280:0x285] = ea, b"Minsc"
        struct.pack_into("<II", b, 0x2BC, 0x2D4, 1)
        b[0x2D4:0x2D4 + len(item)] = item
        return bytes(b)
    f = [ficha(128, b"DELE"), ficha(3, b"NOSSO")]
    g = bytearray(0x40 + 704)
    struct.pack_into("<II", g, 0x30, 0x40, 2)
    for i, x in enumerate(f):
        struct.pack_into("<II", g, 0x40 + 352 * i + 4, len(g), len(x))
        g += x
    (tmp_path / "BALDUR.gam").write_bytes(g)
    assert m.convidado_vivo(tmp_path) == Counter(["NOSSO"])


def test_instalado_cobra_as_pilhas_sem_trocar_nada(tmp_path, monkeypatch):
    (tmp_path / "partida").mkdir()
    (tmp_path / "partida" / "jogo.log").write_text("")
    fora = (False, "", 128, 0)
    vazio = viagem(bau=("A", "B", "X"))  # as pilhas sumiram
    monkeypatch.setattr(m.cap.v, "ultimo", lambda x: x.name)
    monkeypatch.setattr(m, "ler", lambda s: ANTES if s == "antes" else dois(fora, fora))
    monkeypatch.setattr(m, "mochilas", lambda s: vazio)
    monkeypatch.setattr(m, "jogar", lambda *a: None)
    monkeypatch.setattr(m, "com_conserto", lambda c: 1 / 0)
    assert m.main([str(tmp_path), str(tmp_path)]) == 0  # sem a opcao, so aviso
    assert m.main([str(tmp_path), str(tmp_path), "--instalado"]) == 1


def test_a_marca_e_um_item_que_cai_no_chao(tmp_path):
    for nome, marca in (("a.itm", 0xE0), ("b.itm", 0x14), ("c.itm", 0x0C), ("d.itm", 0x04)):
        (tmp_path / nome).write_bytes(b"\0" * 0x18 + marca.to_bytes(4, "little") + b"\0" * 200)
    assert m.que_se_larga(tmp_path).name == "c.itm"
