import ler_exe as x

ASM = "0000000000401000 <A::Um()>:\n  401000:\tmov    $0x9d235a0,%eax\n  401005:\tmov    $0xd235a0,%eax\n  40100a:\tcall   402000 <A::Dois(int)>\n\n0000000000402000 <A::Dois(int)>:\n  402000:\tjmp    402000 <A::Dois(int)>\n\n"


def test_simbolos_e_nome_no_endereco():
    n = x.simbolos("0000000000d235a0 B g_jogo\n                 U rand\n")
    assert n == {0xD235A0: "g_jogo"}
    v = x.ver(ASM, n, "A::Um()")
    assert "$0xd235a0{g_jogo}" in v and "Dois(int)>:" not in v


def test_quem_chama_fora_ela_mesma():
    assert x.chama(ASM, "A::Dois") == {"A::Um()": 1}


def test_funcao_que_nao_existe():
    assert x.ver(ASM, {}, "A::Tres()") == ""
