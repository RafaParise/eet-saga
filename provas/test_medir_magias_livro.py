"""medir_magias_livro.py: as contas, com ficha de mentira; a partida e a prova de verdade."""
import struct

import medir_magias_livro as m


def ficha(efeitos):
    b = bytearray(0x2D4 + 0x108 * len(efeitos))
    struct.pack_into("<II", b, 0x2C4, 0x2D4, len(efeitos))
    for i, (dono, tempo, prazo) in enumerate(efeitos):
        q = 0x2D4 + 0x108 * i
        struct.pack_into("<H", b, q + 0x1C, tempo)
        struct.pack_into("<I", b, q + 0x20, prazo)
        b[q + 0x8C:q + 0x8C + len(dono)] = dono.encode()
    return bytes(b)


def test_vence_pega_o_maior_prazo_e_pula_o_permanente():
    assert m.vence(ficha([("SPWI212", 0, 100), ("spwi212", 0, 90), ("SPWI212", 1, 999), ("UVK01", 0, 50)])) == {"SPWI212": 100, "UVK01": 50}


def test_a_conta_separa_execucao_de_duracao():
    # ordem no segundo 10; sai 1,2 s depois e dura 162 s
    ordem = 10
    prazos = {"UVK00": (ordem + m.MARCA) * m.TIQUES, "UVNW212": int((ordem + 1.2 + 162) * m.TIQUES)}
    assert m.medir(prazos, "UVNW212", "UVK00", 162) == 1.2
    assert m.medir(prazos, "SPWI212", "UVK00", 162) is None


def test_nomes_cabem_e_nao_se_repetem():
    n = [m.nome(x) for *_, x, _ in m.lances()] + [k for *_, k in m.lances()]
    assert len(set(n)) == len(n) and max(map(len, n)) <= 8


def test_toda_magia_nova_tem_a_velha_para_comparar():
    x = [x for *_, x, _ in m.lances()]
    assert {i[1:] for i in x if i[0] == "n"} == {i[1:] for i in x if i[0] == "v"}
    assert set(m.dl.REGRAS) <= {i[1:] for i in x}


def test_o_save_base_com_o_mago_no_nivel_30_sobrevive_a_limpeza_do_destino(tmp_path, monkeypatch):
    # 27/12: a copia ficava dentro do destino, que a partida apaga ao comecar; e era a do save da equipe, cujo protagonista nao joga
    ficha, save, visto = bytearray(0x300), tmp_path / "save", []
    g = bytearray(0x200) + ficha
    struct.pack_into("<II", g, 0x20, 0x40, 1)
    struct.pack_into("<HII", g, 0x42, 0, 0x200, len(ficha))
    save.mkdir()
    (save / "BALDUR.gam").write_bytes(g)

    def jogar(a, *_):
        m.shutil.rmtree(a.destino, ignore_errors=True)
        b = m.v.gam_de(m.mv.ida.BASE).read_bytes()
        visto.append((b[0x200 + 0x234], b[0x200 + 0x273]))
        return False
    monkeypatch.setattr(m, "magias", lambda copia: {})
    monkeypatch.setattr(m.mv.ida, "BASE", save)
    monkeypatch.setattr(m.mv, "jogar", jogar)
    assert m.main([str(tmp_path / "_prova"), str(tmp_path / "destino")]) == 2
    assert visto == [(m.NIVEL_MAGO, 1)] and m.mv.ida.BASE == save
    assert [x.name for x in tmp_path.iterdir()] == ["save"]


def test_a_fila_do_mago_e_a_ultima_a_acabar():
    # as magias curtas dele tem de estar no save, que vem depois da ultima fila
    fim = {q: espera + 8 * len(fila) for q, (_, espera, fila) in m.FILAS.items()}
    assert max(fim, key=fim.get) == "Player1"
