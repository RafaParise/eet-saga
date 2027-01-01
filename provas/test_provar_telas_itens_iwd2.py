"""2590 na tela: escolha dos itens, item identificado e julgamento (sem abrir o jogo)."""
import struct

import pytest

pytest.importorskip("provar_talentos")
import provar_telas_itens_iwd2 as p  # noqa: E402

TEXTOS = ["", "Historia nova.\n\nESTATÍSTICAS:\nPeso: 1", "Historia nova bem mais comprida.\n\nESTATÍSTICAS:\nPeso: 2", "Outra coisa do jogo.\n\nPeso: 3"]
NOVAS = {"Historia nova.", "Historia nova bem mais comprida."}


def item(n, tipo, saber=30):
    b = bytearray(b"ITM V1  " + bytes(0x6A))
    struct.pack_into("<H", b, p.TIPO, tipo), struct.pack_into("<H", b, p.SABER, saber), struct.pack_into("<I", b, p.DESC, n)
    return bytes(b)


def jogo(tmp_path):
    (tmp_path / "override").mkdir()
    for nome, b in {"A1.itm": item(1, 20), "a2.ITM": item(2, 20), "b1.itm": item(1, 10), "c1.itm": item(3, 11), "x.spl": b"nada"}.items():
        (tmp_path / "override" / nome).write_bytes(b)
    return tmp_path


def test_so_entra_item_com_historia_nova(tmp_path):
    assert set(p.itens_trocados(jogo(tmp_path), TEXTOS, NOVAS)) == {"a1", "a2", "b1"}


def test_um_de_cada_tipo_o_maior_primeiro(tmp_path):
    itens = p.itens_trocados(jogo(tmp_path), TEXTOS, NOVAS)
    assert p.escolher(itens, TEXTOS, 8) == ["a2", "b1"] and p.escolher(itens, TEXTOS, 1) == ["a2"]


def test_identificado_muda_so_o_saber():
    a, d = item(1, 20), p.identificado(item(1, 20))
    assert struct.unpack_from("<H", d, p.SABER)[0] == 0 and len(a) == len(d) and [i for i in range(len(a)) if a[i] != d[i]] == [p.SABER]


def test_julgar_certo_errado_e_sem_leitura():
    itens = {"a1": (1, 20, b""), "b1": (2, 10, b""), "c1": (3, 11, b"")}
    lido = {"a1": TEXTOS[1].replace("\n", "; "), "b1": "Historia velha; Peso: 2"}
    assert [ok for ok, _ in p.julgar(lido, ["a1", "b1", "c1"], itens, TEXTOS)] == [True, False, None]


def test_registro_cortado_no_meio_da_letra_com_acento(tmp_path):
    texto = "- Poder Mágico: lança Santuário"
    b = texto.encode()
    meio = b.index("á".encode()) + 1
    log = tmp_path / "jogo.log"
    log.write_bytes(b"UVREF ITEM a1 |" + b[:meio] + b"|\nUVREF ITEM a1 |" + b[meio:] + b"|\n")
    lido = p.c.ler(log.read_text(encoding="utf-8", errors="surrogateescape"))
    assert p.julgar(lido, ["a1"], {"a1": (0, 20, b"")}, [texto])[0][0] is True


def test_postos_o_motor_aceita_e_devolve(tmp_path, monkeypatch):
    (tmp_path / "x").mkdir()
    j = jogo(tmp_path / "x")
    monkeypatch.setattr(p.p, "guardada", lambda copia: tmp_path / "guarda" / "postos")
    itens = p.itens_trocados(j, TEXTOS, NOVAS)
    antes = {f.name: f.read_bytes() for f in (j / "override").iterdir()}
    p.p.por(j, p.postos(j, itens, ["a1", "a2"]))
    na_prova = {f.name: f.read_bytes() for f in (j / "override").iterdir()}
    assert set(na_prova) == set(antes) and {n for n in antes if antes[n] != na_prova[n]} == {"A1.itm", "a2.ITM"}
    p.p.devolver(j)
    assert {f.name: f.read_bytes() for f in (j / "override").iterdir()} == antes


@pytest.mark.parametrize("sobra,certo", [("; ; Não usável por:; Kensai", True), ("; ; Usável por:; Arqueiro", True), ("; Peso: 9", False), ("; Peso: 9; Não usável por:; Kensai", False)])
def test_so_a_lista_do_motor_pode_sobrar(sobra, certo):
    assert p.julgar({"a1": TEXTOS[1] + sobra}, ["a1"], {"a1": (1, 20, b"")}, TEXTOS)[0][0] is certo
