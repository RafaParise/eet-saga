import struct

import provar_colchetes as c

TLK = {278585: "[A b][A b]O homem falava de disturbios em Kuldahar. [Slightly dismissive]Seus ferimentos.", 287868: "[Ilumina-se.] Ah, eu ja disse isso a voce, nao foi? [Frunce a testa.] Mas",
       288018: "[Confiante] Claro que posso fazer! [Suspira] No entanto", 269211: "\\[Estas anotacoes estao escritas em sangue.\\]\n\nSessao 8,355, presentes:\n"}


def log(esconde):
    tira = lambda z: c.SINAL.sub("", z) if esconde else z  # noqa: E731
    visivel = lambda f: tira(TLK[f]).replace("\\", "").replace("\n", "; ")  # noqa: E731
    return "".join(f"UVREF FALA {f} |{visivel(f)}|\nUVREF RESPOSTA {f} |{tira(TLK[c.RESPOSTA])}|\nUVREF CAIXA |^0xffbed7d7Q^-: {visivel(f)}|\n" for f in c.FALAS)


def test_escondido_passa_e_visivel_reprova():
    assert {ok for ok, _ in c.julgar(c.ler(log(True)), TLK)} == {True}
    ruins = [z for ok, z in c.julgar(c.ler(log(False)), TLK) if not ok]
    assert any("Slightly dismissive" in z for z in ruins) and not any("controle" in z and "resposta" not in z for z in ruins)


def test_sem_leitura_nao_passa():
    assert {ok for ok, _ in c.julgar(({}, {}, []), TLK)} == {None}


def test_conversa_em_fila():
    b, n = c.conversa(), len(c.FALAS)
    _, ns, est, nt, tra, gat, ng, *_ = struct.unpack_from("<8s11I", b)
    assert (ns, nt, ng) == (n, n, 1)
    assert [struct.unpack_from("<I", b, est + 16 * i)[0] for i in range(n)] == list(c.FALAS)
    assert [struct.unpack_from("<I", b, tra + 32 * i + 28)[0] for i in range(n - 1)] == list(range(1, n))
    onde, tam = struct.unpack_from("<II", b, gat)
    assert b[onde:onde + tam] == b"True()"
