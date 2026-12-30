import struct

import itens_a_venda as v


def item(nome="Espada Azul", jogo=1, **k):
    return {"nome": nome, "jogo": jogo, "move": True, "maldito": False, "tipo": "espada", "equipa": True, "serve": True, "preco": 100, "saga": "BG1", **k}


def um(x, vende=None, fonte=None, historia=None, motivo=lambda i: None, arena=frozenset(), **outros):
    return v.julgar({"a": x, **outros}, vende or {}, fonte or {}, historia or {}, motivo, arena)["a"][0]


def test_vendido_e_gemeo():
    assert um(item(), {"a": {"loja"}}) == "VENDIDO"
    assert um(item(), {"b": {"loja"}}, {"a": {"are:x"}}, b=item("ESPADA AZUL")) == "GEMEO"
    assert um(item(), {"b": {"loja"}}, {"a": {"are:x"}}, b=item(jogo=2)) == "VERSAO"


def test_a_fila():
    assert um(item(), fonte={"a": {"are:x"}}) == "SEM LOJA"
    assert um(item()) == "NUNCA"
    assert um(item(), {"a": {"bp"}}, {"a": {"are:x"}}, arena={"bp"}) == "SO ARENA"
    assert um(item(), {"a": {"bp", "loja"}}, arena={"bp"}) == "VENDIDO"
    assert um(item(), {"b": {"bp"}}, {"a": {"are:x"}}, arena={"bp"}, b=item()) == "SEM LOJA"  # gemeo so na arena nao serve


def test_o_que_fica_fora():
    assert um(item(""), fonte={"a": {"are:x"}}) == "INTERNO"
    assert um(item(move=False), fonte={"a": {"are:x"}}) == "INTERNO"
    assert um(item(preso=True)) == "INTERNO"
    assert um(item(), fonte={"a": {"spl:x"}}) == "INTERNO"
    assert um(item(), fonte={"a": {"are:x"}}, motivo=lambda i: "porque sim") == "MOTIVO"
    assert um(item(maldito=True), fonte={"a": {"are:x"}}) == "MALDITO"
    assert um(item(serve=False, tipo="livro", equipa=False), fonte={"a": {"are:x"}}) == "SEM USO"


def test_historia_so_tira_o_que_nao_e_equipamento_ou_abre_porta():
    onde = {"a": {"are:x"}}
    assert um(item(equipa=False, tipo="diverso"), fonte=onde, historia={"a": {"equipe"}}) == "HISTORIA"
    assert um(item(), fonte=onde, historia={"a": {"chave"}}) == "HISTORIA"
    assert um(item(), fonte=onde, historia={"a": {"equipe"}}) == "CITADO"


def ficha(ao_vestir=0, usos=()):
    d = bytearray(0x72 + 56 * len(usos))
    struct.pack_into("<IH", d, 0x64, 0x72, len(usos))
    struct.pack_into("<H", d, 0x70, ao_vestir)
    for k, n in enumerate(usos):
        struct.pack_into("<H", d, 0x72 + 56 * k + 0x1E, n)
    return bytes(d)


def test_serve():
    assert not v.serve(ficha(usos=(0,)), "gema")  # cabecalho de uso vazio
    assert v.serve(ficha(usos=(0, 2)), "pergaminho") and v.serve(ficha(1), "anel")
    assert not v.serve(ficha(), "anel") and v.serve(ficha(), "espada")


class Jogo:
    def __init__(self, **arq):
        self.arq = arq

    def nomes(self, ext):
        return [n for n, (e, _) in self.arq.items() if e == ext]

    def ler(self, n, ext):
        return self.arq[n][1]


def test_venda_por_roteiro_e_por_conversa():
    acao = b'RS\nRE\n100AC\n%dOB\n0 0 0 0 0 0 0 0 0 0 0 0 ""OB\nOB\n0 0 0 ""OB\nOB\n0 0 0 ""OB\n1 0 0 0 0"RIBALD" "UVJ001" AC\nRE\n'
    l = Jogo(a=("bcs", acao % 250), b=("bcs", acao % 82), c=("dlg", 'AddStoreItem("Loja","ITEM2",1,0,0,1)'))
    assert v.postos_na_loja(l, 250, lambda d: d) == {("ribald", "uvj001"), ("loja", "item2")}


def test_quem_so_conta_nao_e_historia():
    assert v.SemContador(type("L", (), {"nomes": lambda s, e: ["uvnorte", "baldur", "uvnortc"], "ler": 0, "txt": 0})()).nomes("bcs") == ["baldur"]


def test_a_fila_conta_por_nome_e_a_tabela_mostra_o_sem_preco():
    itens = {"a": item(preco=0), "b": item("espada azul"), "c": item("Outra")}
    dec = v.julgar(itens, {"c": {"loja"}}, {"a": {"are:x"}, "b": {"are:y"}}, {}, lambda i: None)
    assert v.nomes_na_fila(dec, itens) == {"espada azul": ["a", "b"]}
    t = v.tabela(dec, itens, v.collections.Counter(d for d, _ in dec.values()))
    assert "a, b" in t and "**sem preço**" in t and "Outra" not in t


def test_peca_que_a_conversa_pede_nao_vai_a_venda_so_porque_a_arena_a_vende():
    so_arena = dict(vende={"a": {"bp"}}, fonte={"a": {"are:x"}}, historia={"a": {"equipe"}}, arena={"bp"})
    assert um(item(equipa=False), **so_arena) == "HISTORIA"  # a cabeca de mangual do Cespenar
    assert um(item(), **so_arena) == "CITADO"
    assert um(item(serve=False), {"a": {"bp"}}, arena={"bp"}) == "SEM USO"


def test_conversas_le_as_tres_tabelas():
    textos = [b'PartyHasItem("a")', b'HasItem("b",Myself)', b'TakePartyItem("c")']
    cab, tab, corpo = bytearray(b"DLG V1.0" + bytes(0x2C)), b"", b""
    for k, (c, t) in enumerate(zip((0x18, 0x20, 0x28), textos)):
        struct.pack_into("<II", cab, c, len(cab) + 8 * k, 1)
        tab += struct.pack("<II", len(cab) + 24 + len(corpo), len(t))
        corpo += t
    assert v.conversas(bytes(cab) + tab + corpo) == [t.decode() for t in textos]
    assert v.conversas(b"") == []
