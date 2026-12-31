import struct

import provar_salvaguarda as p
import salvaguarda_bhaal as s


def cre(notas, novo=1, efeitos=0, rabo=b"RABO"):
    """ficha minima: cabecalho, `efeitos` efeitos e um pedaco depois deles (o que a lista de itens apontaria)"""
    b = bytearray(0x2D4)
    b[:8], b[0x33], b[0x54:0x59], b[0x234] = b"CRE V1.0", novo, bytes(notas), 10
    t = 264 if novo else 48
    fim = 0x2D4 + t * efeitos
    struct.pack_into("<II", b, 0x2C4, 0x2D4, efeitos)
    for z in s.g.SECOES:
        struct.pack_into("<I", b, z, fim)
    return bytes(b) + bytes(t * efeitos) + rabo


def efs(b):
    o, q = struct.unpack_from("<II", b, 0x2C4)
    if b[0x33]:
        return [(struct.unpack_from("<I", b, z + 8)[0], *struct.unpack_from("<iI", b, z + 0x14), struct.unpack_from("<I", b, z + 0x1C)[0]) for z in range(o, o + 264 * q, 264)]
    return [(struct.unpack_from("<H", b, z)[0], *struct.unpack_from("<iI", b, z + 4), b[z + 12]) for z in range(o, o + 48 * q, 48)]


def test_cada_salvaguarda_baixa_vira_5_mais_a_diferenca():
    for novo in (0, 1):
        z = s.consertar(cre([3, 5, 0, 9, 4], novo, 1))
        assert list(z[0x54:0x59]) == [5, 5, 5, 9, 5]
        assert efs(z)[1:] == [(33, 2, 0, 9), (35, 5, 0, 9), (37, 1, 0, 9)]
        assert all(z[struct.unpack_from("<I", z, q)[0]:] == b"RABO" for q in s.g.SECOES)


def test_quem_nao_precisa_fica_igual_e_duas_vezes_da_no_mesmo():
    assert s.consertar(cre([5, 6, 7, 8, 9])) == cre([5, 6, 7, 8, 9])
    z = s.consertar(cre([0] * 5))
    assert s.consertar(z) == z


def test_o_controle_sem_conserto_tem_de_reprovar():
    certo = {(k, n, com): x for n in p.NOTAS for k, com, x in (("normal", False, 0.9), ("normal", True, 0.9), ("bhaal", False, 0.05 if n < 5 else 0.95), ("bhaal", True, 1.0))}
    assert all(ok for ok, _ in p.julgar(certo))
    assert [ok for ok, _ in p.julgar({**certo, ("bhaal", 2, False): 0.9})][1] is None
    assert [ok for ok, _ in p.julgar({**certo, ("bhaal", 2, True): 0.05})][1] is False
    assert next(p.julgar({}))[0] is None


def test_o_feitico_tem_um_efeito_por_tipo():
    assert len({z[0] for z in p.MARCAS.items()}) == len(set(p.MARCAS.values())) == 5 and len(p.gente()) == len(p.NOTAS) * 2 * p.VEZES
    assert p.feitico()[:4] == b"SPL "


def test_item_que_fixa_a_salvaguarda_tira_a_ficha_da_conta():
    def item(op, p2):
        b = bytearray(0x72 + 48)
        struct.pack_into("<I", b, 0x6A, 0x72)
        struct.pack_into("<HHiI", b, 0x72, op, 0, 2, p2)
        return bytes(b)
    assert s.fixa(item(33, 1)) and not s.fixa(item(33, 0)) and not s.fixa(item(98, 1)) and not s.fixa(b"")
    b = bytearray(cre([3] * 5))
    struct.pack_into("<II", b, 0x2BC, len(b), 1)
    b += b"SLAYERWP" + bytes(12)
    outra = cre([3] * 5)

    class Jogo:
        def nomes(self, t):
            return {"cre": ["slayer", "outra"], "itm": ["SLAYERWP"]}[t]

        def ler(self, n, t):
            return {"slayer": bytes(b), "outra": outra, "SLAYERWP": item(33, 1), "pdialog": b"a\nb\nc\n", "interdia": b"a\nb\nc\n"}[n]
    assert [n for n, _ in s.fichas(Jogo())] == ["outra"]


def test_inimigo_com_nome_de_recrutavel_entra_e_o_recrutavel_nao():
    """31/12: a Caelar inimiga e os dois Sarevok do palacio passavam por recrutaveis, e o medir dizia 0"""
    def ficha(nome, ea, conversa):
        b = bytearray(cre([1] * 5))
        b[0x270], b[0x280:0x288], b[0x2CC:0x2D4] = ea, nome.ljust(8, b"\0"), conversa.ljust(8, b"\0")
        return bytes(b)
    gente = {"bdcaela2": ficha(b"BDCAELAR", 255, b"BDCAELAR"), "sarevo": ficha(b"SAREVOK", 128, b"SAREVO"), "sarevo2": ficha(b"SAREVOK", 128, b"SAREVO"),
             "bdcaelar": ficha(b"BDCAELAR", 128, b"BDCAELAR"), "muda": ficha(b"SAREVOK", 128, b"None"), "sumida": ficha(b"SAREVOK", 128, b"NAOHA")}

    class Jogo:
        def nomes(self, t):
            return {"cre": list(gente), "itm": []}[t]

        def ler(self, n, t):
            tab = b"a\nb\nc\nSAREVOK x\nBDCAELAR x\n"
            if t == "dlg":
                return {"BDCAELAR": b'SetGlobal("x","GLOBAL",1) JoinParty()', "SAREVO": b"Enemy()"}[n]
            return gente.get(n) or {"pdialog": tab, "interdia": tab}[n]
    assert [n for n, _ in s.fichas(Jogo())] == ["bdcaela2", "sarevo", "sarevo2"]


def test_a_ficha_do_jogo_vai_nua_e_com_a_salvaguarda_dela():
    b = bytearray(cre([1] * 5) + b"\xAA" * 200)
    struct.pack_into("<I", b, 0x2B8, len(b) - 100)
    struct.pack_into("<I", b, 0x2C0, 3)
    b[0x5D] = 100
    z = p.nua(bytes(b), "uvs001")
    assert list(z[0x54:0x59]) == [1] * 5 and z[0x5D] == 0 and struct.unpack_from("<I", z, 0x2C0)[0] == 0 and z[len(z) - 100:len(z) - 24] == b"\xff" * 76 and z[0x280:0x286] == b"uvs001"
