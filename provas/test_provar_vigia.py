"""a vigia que nao pisca (P342), sem jogo"""
import struct

import provar_vigia as v


MAGIA = bytearray(0x72 + 40)
struct.pack_into("<I", MAGIA, 0x64, 0x72)
struct.pack_into("<I", MAGIA, 0x6A, 0x72 + 40)


def ficha(*efs):
    b = bytearray(0x2D4)
    struct.pack_into("<II", b, 0x2C4, len(b), len(efs))
    for op, p1, fonte in efs:
        e = bytearray(264)
        struct.pack_into("<I", e, 8, op)
        struct.pack_into("<i", e, 0x14, p1)
        e[0x8C:0x94] = fonte.encode().ljust(8, b"\0")
        b += e
    return bytes(b)


def test_conta_o_bonus_e_ve_quem_repete():
    assert v.dano(ficha((286, 1, "UVW1"), (286, 1, "UVW2"), (286, 1, "OUTRO"))) == (2, 1)
    assert v.dano(ficha((286, 1, "UVW1"), (286, 1, "UVW1"))) == (2, 2)
    assert v.dano(ficha()) == (0, 0) and v.meio(ficha((1, 7, "UVWA"))) == (1, 1)


def test_julgar_separa_falta_sobra_e_acumulo():
    assert v.julgar(3, [(3, 1)] * 10) == (0, 0, 0)
    assert v.julgar(3, [(3, 1), (0, 0), (4, 2)]) == (1, 1, 1)
    assert v.julgar(0, [(0, 0)] * 3) == (0, 0, 0)


def test_o_prazo_muda_as_leituras_do_fim():
    assert v.some(2) == (6, 4) and v.some(5) == (9, 7)
    conta = lambda p: sum("leB 2" in y for _, y in v.fases(lambda y: y, [("uvxa00", (1, 1))], "x", 1, p))  # noqa: E731
    assert conta(5) - conta(2) == 3


def test_o_vigia_novo_so_pergunta():
    itm = bytearray(114 + 56)
    struct.pack_into("<IHIHH", itm, 0x64, 114, 1, 170, 0, 0)
    ler = lambda n, x: b"2DA V1.0\n0xffff\n STAT VALUE RELATION\n0_A 1 1 1\n" if x == "2da" else bytes(itm)  # noqa: E731
    v.w.m.so_guerreiros, v.w.m.arco, guarda = (lambda b, n: (b, b"")), (lambda b, n: b), (v.w.m.so_guerreiros, v.w.m.arco)
    try:
        out = v.arquivos(ler, lambda *a, **k: b"", lambda efs: bytes(0x72 + 40))
    finally:
        v.w.m.so_guerreiros, v.w.m.arco = guarda
    assert struct.unpack_from("<I", out["uvw1.spl"], 0x72 + 40 + 48 + 14)[0] == 2
    ops = lambda n: [(struct.unpack_from("<H", out[n], z)[0], out[n][z + 20:z + 28].rstrip(b"\0").decode()) for z in range(0x72 + 40, len(out[n]), 48)]  # noqa: E731
    for n in ("uvwvd.spl", "uvwvq.spl", "uvwvf.spl"):
        assert {op for op, _ in ops(n)} == {326}
    assert ops("uvw2.spl") == [(321, "UVW2"), (286, ""), (326, "UVW3")]  # a excepcional so depois de "Forca 18 ou mais"
    assert "UVWX" not in [r for _, r in ops("uvwvd.spl")] and ("UVWX" in [r for _, r in ops("uvwvq.spl")])


def test_cenas_cabem_nas_vagas():
    assert max(map(len, v.CENAS.values())) <= min(len(v.m.LUGARES), len(v.w.NOMES) + 1)


def test_historia_separa_piscar_de_comecar_tarde():
    assert v.historia([3, 3, 3]) == "sempre" and v.historia([0, 0]) == "nunca"
    assert v.historia([0, 3, 3]) == "comecou no save 2"
    assert v.historia([3, 0, 3]) == "PISCOU no save 2" and v.historia([0, 3, 2, 3]) == "PISCOU no save 3"


def test_cena_do_comeco_guarda_os_saves_que_promete():
    x = v.fases_comeco(lambda y: y, [("uvza00", (1, 1))])
    conta = {k: sum(y == "SaveGame(1)" for _, y in f) for k, f in x.items()}
    assert conta == {"igual": 8, "troca": 7}
    assert all(f"uvLog('salvo{n}.')" in [y for _, y in f] for k, f in x.items() for n in range(1, conta[k] + 1))
    assert not any("uvza" in y for f in x.values() for _, y in f) and all("fim" in f[-1][1] for f in x.values())
    assert "SLOT_WEAPON1" in [y for _, y in x["troca"] if "SelectWeapon" in y][-1]  # a ultima troca e para a arma vigiada


def test_grupo_so_absolve_se_a_falha_apareceu_fora_dele():
    assert v.julgar_grupo({"perto": {"heroi": "sempre", "uvya02": "comecou no save 2", "uvya25": "PISCOU no save 3"}}) == 0
    assert v.julgar_grupo({"perto": {"heroi": "sempre", "uvya25": "sempre"}}) == 2
    assert v.julgar_grupo({"perto": {"uvya25": "PISCOU no save 3"}, "longe": {"uvya02": "PISCOU no save 2"}}) == 1
    assert v.julgar_grupo({"perto": {"heroi": "nunca"}}) == 1


def test_grupo_le_a_equipe_e_a_tela():
    b = bytearray(0xB4 + 2 * 352)
    struct.pack_into("<II", b, 0x20, 0xB4, 2)
    for i, nome in enumerate((b"ABDEL", b"UVYA02")):
        z = 0xB4 + 352 * i
        struct.pack_into("<II", b, z + 4, len(b), 0x2D4)
        struct.pack_into("<HHHH", b, z + 0x20, 1110, 600, 398 + i, 146)
        b += bytes(0x280) + nome.ljust(32, b"\0") + bytes(0x2D4 - 0x2A0)
    equipe, tela, onde = v.vistos_no_grupo(bytes(b))
    assert set(equipe) == {"heroi", "uvya02"} and tela == (398, 146) and onde == (1110, 600)


def test_cena_do_grupo():
    x = [y for _, y in v.fases_grupo(lambda y: y, [("uvya00", (1, 1))], (4000, 3000))]
    assert sum("JoinParty()" in y for y in x) == 5 and x.count("SaveGame(1)") == v.SAVES_GRUPO
    assert x.index("MoveViewPoint([4000.3000],INSTANT)") < x.index("SaveGame(1)")


def test_instalado_cobra_de_todos_e_le_o_prazo_da_copia():
    assert v.julgar_instalado({"perto": {"heroi": "sempre", "uvya25": "sempre"}, "longe": {"uvya02": "comecou no save 2"}}) == 0
    assert v.julgar_instalado({"perto": {"heroi": "sempre", "uvya25": "PISCOU no save 3"}}) == 1  # quem esta fora tambem conta
    assert v.julgar_instalado({"perto": {"heroi": "nunca"}}) == 1
    b = v.feitico(lambda _: bytes(MAGIA), v.w.efeito(321, res="UVFLG1"), v.w.efeito(286, 1, 0, modo=0, dur=3))
    assert v.prazo_instalado(lambda n, x: b) == 3 and v.prazo_instalado(lambda n, x: None) is None
    assert v.dano(ficha((286, 1, "UVFLG1"), (286, 1, "UVFLG2"))) == (2, 1)
    assert 'GiveItemCreate("DART01"' in " ".join(y for _, y in v.fases_grupo(lambda y: y, [("uvya00", (1, 1))], (1, 1), "DART01"))


def test_girar_muda_o_lugar_e_nao_as_pessoas():
    g = v.girada(v.FORCA, 1)
    assert sorted(map(str, g)) == sorted(map(str, v.FORCA)) and g[5] == v.FORCA[6] and g[-1] == v.FORCA[0]
    assert v.girada(v.FORCA, 0) == v.FORCA == v.girada(v.FORCA, len(v.FORCA))


def test_arma_que_ja_tem_a_vigia_do_2280():
    def item(op, res):
        return bytes(0x6A) + struct.pack("<IHH", 0x72, 0, 1) + struct.pack("<H", op) + bytes(18) + res.ljust(8, b"\0") + bytes(20)
    assert v.ja_vigiada(item(272, b"UVFLVd"))
    assert not v.ja_vigiada(item(272, b"UVWED")) and not v.ja_vigiada(item(177, b"UVFLVd"))
