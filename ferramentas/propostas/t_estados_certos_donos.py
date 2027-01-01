from funcao import donos


class MockLer:
    def __init__(self, dados):
        self.dados = dados

    def ler(self, nome, ext):
        return self.dados.get((nome, ext), b"")

    def txt(self, valor):
        if isinstance(valor, int):
            return f"SPL_{valor}"
        return valor.decode("utf-8", errors="ignore")


class MockB:
    def __init__(self, ler_dados, spl=None, itm=None):
        self.l = MockLer(ler_dados)
        self.spl = spl or []
        self.itm = itm or []


def test_caso_comum_spl():
    b = MockB({("ARQ1", "spl"): b"\x01\x00\x00\x00", ("ARQ2", "spl"): b""}, spl=["ARQ1", "ARQ2"])
    vivos = {"ARQ1", "ARQ2"}
    regra = {"tipo": "spl", "arquivos": ["ARQ1", "ARQ2", "ARQ3"], "irmaos": False}
    resultado = donos(b, vivos, regra)
    assert resultado == (["ARQ1"], "spl", 0x28)


def test_caso_comum_itm():
    b = MockB({("ITEM1", "itm"): b"\x02\x00\x00\x00"}, itm=["ITEM1"])
    vivos = {"ITEM1"}
    regra = {"tipo": "itm", "arquivos": ["ITEM1", "ITEM2"], "irmaos": False}
    resultado = donos(b, vivos, regra)
    assert resultado == (["ITEM1"], "itm", 0x38)


def test_lista_vazia_arquivos():
    b = MockB({}, spl=[], itm=[])
    vivos = set()
    regra = {"tipo": "spl", "arquivos": [], "irmaos": False}
    resultado = donos(b, vivos, regra)
    assert resultado == ([], "spl", 0x28)


def test_arquivo_nao_existe_ler_retorna_vazio():
    b = MockB({("NAO_EXISTE", "spl"): b""}, spl=["NAO_EXISTE"])
    vivos = {"NAO_EXISTE"}
    regra = {"tipo": "spl", "arquivos": ["NAO_EXISTE"], "irmaos": False}
    resultado = donos(b, vivos, regra)
    assert resultado == ([], "spl", 0x28)


def test_passo_spl_exato_0x28_nao_41():
    b = MockB({("X", "spl"): b"\x01\x00\x00\x00"}, spl=["X"])
    vivos = {"X"}
    regra = {"tipo": "spl", "arquivos": ["X"], "irmaos": False}
    _, _, passo = donos(b, vivos, regra)
    assert passo == 0x28
    assert passo != 41


def test_passo_itm_exato_0x38_nao_57():
    b = MockB({("Y", "itm"): b"\x01\x00\x00\x00"}, itm=["Y"])
    vivos = {"Y"}
    regra = {"tipo": "itm", "arquivos": ["Y"], "irmaos": False}
    _, _, passo = donos(b, vivos, regra)
    assert passo == 0x38
    assert passo != 57


def test_passo_outro_tipo_0x38():
    b = MockB({("Z", "outro"): b"\x01\x00\x00\x00"}, itm=["Z"])
    vivos = {"Z"}
    regra = {"tipo": "outro", "arquivos": ["Z"], "irmaos": False}
    _, _, passo = donos(b, vivos, regra)
    assert passo == 0x38


def test_tipo_spl_usa_passo_0x28():
    b = MockB({("A", "spl"): b"\x01\x00\x00\x00"}, spl=["A"])
    vivos = {"A"}
    regra = {"tipo": "spl", "arquivos": ["A"], "irmaos": False}
    _, _, passo = donos(b, vivos, regra)
    assert passo == 0x28


def test_tipo_itm_usa_passo_0x38():
    b = MockB({("A", "itm"): b"\x01\x00\x00\x00"}, itm=["A"])
    vivos = {"A"}
    regra = {"tipo": "itm", "arquivos": ["A"], "irmaos": False}
    _, _, passo = donos(b, vivos, regra)
    assert passo == 0x38


def test_irmaos_true_adiciona_irmaos_mesmo_na_tela():
    dados_base = b"x" * 0x72
    dados_base = dados_base[:8] + (1).to_bytes(4, "little") + dados_base[12:]
    dados_irmao1 = b"x" * 0x72
    dados_irmao1 = dados_irmao1[:8] + (1).to_bytes(4, "little") + dados_irmao1[12:]
    dados_irmao2 = b"x" * 0x72
    dados_irmao2 = dados_irmao2[:8] + (2).to_bytes(4, "little") + dados_irmao2[12:]
    b = MockB(
        {("BASE", "spl"): dados_base, ("IRMAO1", "spl"): dados_irmao1, ("IRMAO2", "spl"): dados_irmao2},
        spl=["BASE", "IRMAO1", "IRMAO2"]
    )
    vivos = {"BASE", "IRMAO1", "IRMAO2"}
    regra = {"tipo": "spl", "arquivos": ["BASE"], "irmaos": True}
    resultado = donos(b, vivos, regra)
    assert "BASE" in resultado[0]
    assert "IRMAO1" in resultado[0]
    assert "IRMAO2" not in resultado[0]


def test_irmaos_false_nao_adiciona():
    b = MockB(
        {("BASE", "spl"): b"\x01\x00\x00\x00", ("IRMAO", "spl"): b"\x01\x00\x00\x00"},
        spl=["BASE", "IRMAO"]
    )
    vivos = {"BASE", "IRMAO"}
    regra = {"tipo": "spl", "arquivos": ["BASE"], "irmaos": False}
    resultado = donos(b, vivos, regra)
    assert resultado == (["BASE"], "spl", 0x28)


def test_irmaos_none_nao_adiciona():
    b = MockB(
        {("BASE", "spl"): b"\x01\x00\x00\x00", ("IRMAO", "spl"): b"\x01\x00\x00\x00"},
        spl=["BASE", "IRMAO"]
    )
    vivos = {"BASE", "IRMAO"}
    regra = {"tipo": "spl", "arquivos": ["BASE"]}
    resultado = donos(b, vivos, regra)
    assert resultado == (["BASE"], "spl", 0x28)


def test_irmaos_sub_vira_add_nao_inclui_vazio():
    dados_base = b"x" * 0x72
    dados_base = dados_base[:8] + (1).to_bytes(4, "little") + dados_base[12:]
    dados_vazio = b"x" * 0x72
    dados_vazio = dados_vazio[:8] + (0).to_bytes(4, "little") + dados_vazio[12:]
    dados_irmao = b"x" * 0x72
    dados_irmao = dados_irmao[:8] + (1).to_bytes(4, "little") + dados_irmao[12:]
    b = MockB(
        {("BASE", "spl"): dados_base, ("VAZIO_TELA", "spl"): dados_vazio, ("IRMAO", "spl"): dados_irmao},
        spl=["BASE", "VAZIO_TELA", "IRMAO"]
    )
    vivos = {"BASE", "VAZIO_TELA", "IRMAO"}
    regra = {"tipo": "spl", "arquivos": ["BASE"], "irmaos": True}
    resultado = donos(b, vivos, regra)
    assert "VAZIO_TELA" not in resultado[0]
    assert "IRMAO" in resultado[0]


def test_irmaos_and_vira_or_nao_inclui_tipo_errado():
    b = MockB(
        {("BASE", "spl"): b"\x01\x00\x00\x00", ("OUTRO_TIPO", "itm"): b"\x01\x00\x00\x00"},
        spl=["BASE"], itm=["OUTRO_TIPO"]
    )
    vivos = {"BASE", "OUTRO_TIPO"}
    regra = {"tipo": "spl", "arquivos": ["BASE"], "irmaos": True}
    resultado = donos(b, vivos, regra)
    assert "OUTRO_TIPO" not in resultado[0]


def test_irmaos_eq_vira_neq_seleciona_tipo_certo():
    dados_base = b"x" * 0x72
    dados_base = dados_base[:8] + (1).to_bytes(4, "little") + dados_base[12:]
    dados_irmao_spl = b"x" * 0x72
    dados_irmao_spl = dados_irmao_spl[:8] + (1).to_bytes(4, "little") + dados_irmao_spl[12:]
    dados_irmao_itm = b"x" * 0x72
    dados_irmao_itm = dados_irmao_itm[:8] + (1).to_bytes(4, "little") + dados_irmao_itm[12:]
    b = MockB(
        {("BASE", "spl"): dados_base, ("IRMAO_SPL", "spl"): dados_irmao_spl, ("IRMAO_ITM", "itm"): dados_irmao_itm},
        spl=["BASE", "IRMAO_SPL"], itm=["IRMAO_ITM"]
    )
    vivos = {"BASE", "IRMAO_SPL", "IRMAO_ITM"}
    regra = {"tipo": "spl", "arquivos": ["BASE"], "irmaos": True}
    resultado = donos(b, vivos, regra)
    assert "IRMAO_SPL" in resultado[0]
    assert "IRMAO_ITM" not in resultado[0]


def test_irmaos_in_vira_not_in_inclui_corretos():
    dados_base = b"x" * 0x72
    dados_base = dados_base[:8] + (1).to_bytes(4, "little") + dados_base[12:]
    dados_irmao_sim = b"x" * 0x72
    dados_irmao_sim = dados_irmao_sim[:8] + (1).to_bytes(4, "little") + dados_irmao_sim[12:]
    dados_irmao_nao = b"x" * 0x72
    dados_irmao_nao = dados_irmao_nao[:8] + (2).to_bytes(4, "little") + dados_irmao_nao[12:]
    b = MockB(
        {("BASE", "spl"): dados_base, ("IRMAO_SIM", "spl"): dados_irmao_sim, ("IRMAO_NAO", "spl"): dados_irmao_nao},
        spl=["BASE", "IRMAO_SIM", "IRMAO_NAO"]
    )
    vivos = {"BASE", "IRMAO_SIM", "IRMAO_NAO"}
    regra = {"tipo": "spl", "arquivos": ["BASE"], "irmaos": True}
    resultado = donos(b, vivos, regra)
    assert "IRMAO_SIM" in resultado[0]
    assert "IRMAO_NAO" not in resultado[0]


def test_arquivos_filtra_ler_vazio():
    b = MockB({("A", "spl"): b"\x00\x00\x00\x00", ("B", "spl"): b""}, spl=["A", "B"])
    vivos = {"A", "B"}
    regra = {"tipo": "spl", "arquivos": ["A", "B"], "irmaos": False}
    resultado = donos(b, vivos, regra)
    assert resultado[0] == ["A"]


def test_arquivos_so_entra_se_ler_nao_vazio():
    b = MockB({("EXISTE", "spl"): b"\x01\x00\x00\x00"}, spl=["EXISTE"])
    vivos = {"EXISTE", "SO_VIVOS"}
    regra = {"tipo": "spl", "arquivos": ["EXISTE", "SO_VIVOS"], "irmaos": False}
    resultado = donos(b, vivos, regra)
    assert resultado == (["EXISTE"], "spl", 0x28)


def test_varios_arquivos_ordenados():
    b = MockB(
        {("C", "spl"): b"\x01\x00\x00\x00", ("A", "spl"): b"\x01\x00\x00\x00", ("B", "spl"): b"\x01\x00\x00\x00"},
        spl=["A", "B", "C"]
    )
    vivos = {"A", "B", "C"}
    regra = {"tipo": "spl", "arquivos": ["C", "A", "B"], "irmaos": False}
    resultado = donos(b, vivos, regra)
    assert resultado[0] == ["A", "B", "C"]


def test_arquivos_duplicados_em_regra():
    b = MockB({("A", "spl"): b"\x01\x00\x00\x00"}, spl=["A"])
    vivos = {"A"}
    regra = {"tipo": "spl", "arquivos": ["A", "A"], "irmaos": False}
    resultado = donos(b, vivos, regra)
    assert resultado == (["A"], "spl", 0x28)


def test_vivos_vazio_irmaos_ainda_funciona():
    b = MockB({("A", "spl"): b"\x01\x00\x00\x00"}, spl=["A"])
    vivos = set()
    regra = {"tipo": "spl", "arquivos": ["A"], "irmaos": True}
    resultado = donos(b, vivos, regra)
    assert resultado == (["A"], "spl", 0x28)


def test_irmaos_true_sem_base_nao_adiciona_nada():
    b = MockB(
        {("IRMAO", "spl"): b"\x01\x00\x00\x00"},
        spl=["IRMAO"]
    )
    vivos = {"IRMAO"}
    regra = {"tipo": "spl", "arquivos": ["BASE_INEXISTENTE"], "irmaos": True}
    resultado = donos(b, vivos, regra)
    assert resultado == ([], "spl", 0x28)


def test_na_tela_len_maior_igual_0x72_retorna_txt():
    dados = b"x" * 0x72
    dados = dados[:8] + (123).to_bytes(4, "little") + dados[12:]
    b = MockB({("LONGO", "spl"): dados}, spl=["LONGO"])
    vivos = {"LONGO"}
    regra = {"tipo": "spl", "arquivos": ["LONGO"], "irmaos": False}
    resultado = donos(b, vivos, regra)
    assert resultado == (["LONGO"], "spl", 0x28)


def test_na_tela_len_menor_0x72_retorna_vazio():
    dados = b"x" * (0x72 - 1)
    b = MockB({("CURTO", "spl"): dados}, spl=["CURTO"])
    vivos = {"CURTO"}
    regra = {"tipo": "spl", "arquivos": ["CURTO"], "irmaos": False}
    resultado = donos(b, vivos, regra)
    assert resultado == (["CURTO"], "spl", 0x28)


def test_irmaos_com_itm():
    dados_base = b"x" * 0x72
    dados_base = dados_base[:8] + (1).to_bytes(4, "little") + dados_base[12:]
    dados_irmao = b"x" * 0x72
    dados_irmao = dados_irmao[:8] + (1).to_bytes(4, "little") + dados_irmao[12:]
    b = MockB(
        {("BASE", "itm"): dados_base, ("IRMAO", "itm"): dados_irmao},
        itm=["BASE", "IRMAO"]
    )
    vivos = {"BASE", "IRMAO"}
    regra = {"tipo": "itm", "arquivos": ["BASE"], "irmaos": True}
    resultado = donos(b, vivos, regra)
    assert "BASE" in resultado[0]
    assert "IRMAO" in resultado[0]
    assert resultado[1] == "itm"
    assert resultado[2] == 0x38


def test_conjunto_quais_remove_string_vazia():
    dados_base = b"x" * 0x72
    dados_base = dados_base[:8] + (1).to_bytes(4, "little") + dados_base[12:]
    dados_vazio = b"x" * 0x72
    dados_vazio = dados_vazio[:8] + (0).to_bytes(4, "little") + dados_vazio[12:]
    dados_irmao = b"x" * 0x72
    dados_irmao = dados_irmao[:8] + (1).to_bytes(4, "little") + dados_irmao[12:]
    b = MockB(
        {("BASE", "spl"): dados_base, ("VAZIO", "spl"): dados_vazio, ("IRMAO", "spl"): dados_irmao},
        spl=["BASE", "VAZIO", "IRMAO"]
    )
    vivos = {"BASE", "VAZIO", "IRMAO"}
    regra = {"tipo": "spl", "arquivos": ["BASE", "VAZIO"], "irmaos": True}
    resultado = donos(b, vivos, regra)
    assert "BASE" in resultado[0]
    assert "IRMAO" in resultado[0]
    assert "VAZIO" in resultado[0]


def test_irmaos_and_precisa_dos_dois():
    b = MockB(
        {("BASE", "spl"): b"\x01\x00\x00\x00", ("IRMAO_EXT_OK_TELA_NAO", "spl"): b"\x02\x00\x00\x00", ("IRMAO_EXT_NAO_TELA_OK", "itm"): b"\x01\x00\x00\x00"},
        spl=["BASE", "IRMAO_EXT_OK_TELA_NAO"], itm=["IRMAO_EXT_NAO_TELA_OK"]
    )
    vivos = {"BASE", "IRMAO_EXT_OK_TELA_NAO", "IRMAO_EXT_NAO_TELA_OK"}
    regra = {"tipo": "spl", "arquivos": ["BASE"], "irmaos": True}
    resultado = donos(b, vivos, regra)
    assert "IRMAO_EXT_OK_TELA_NAO" not in resultado[0]
    assert "IRMAO_EXT_NAO_TELA_OK" not in resultado[0]


def test_irmaos_in_precisa_estar_em_quais():
    b = MockB(
        {("BASE", "spl"): b"\x01\x00\x00\x00", ("IRMAO_NAO_EM_QUAIS", "spl"): b"\x03\x00\x00\x00"},
        spl=["BASE", "IRMAO_NAO_EM_QUAIS"]
    )
    vivos = {"BASE", "IRMAO_NAO_EM_QUAIS"}
    regra = {"tipo": "spl", "arquivos": ["BASE"], "irmaos": True}
    resultado = donos(b, vivos, regra)
    assert "IRMAO_NAO_EM_QUAIS" not in resultado[0]


test_caso_comum_spl()
test_caso_comum_itm()
test_lista_vazia_arquivos()
test_arquivo_nao_existe_ler_retorna_vazio()
test_passo_spl_exato_0x28_nao_41()
test_passo_itm_exato_0x38_nao_57()
test_passo_outro_tipo_0x38()
test_tipo_spl_usa_passo_0x28()
test_tipo_itm_usa_passo_0x38()
test_irmaos_true_adiciona_irmaos_mesmo_na_tela()
test_irmaos_false_nao_adiciona()
test_irmaos_none_nao_adiciona()
test_irmaos_sub_vira_add_nao_inclui_vazio()
test_irmaos_and_vira_or_nao_inclui_tipo_errado()
test_irmaos_eq_vira_neq_seleciona_tipo_certo()
test_irmaos_in_vira_not_in_inclui_corretos()
test_arquivos_filtra_ler_vazio()
test_arquivos_so_entra_se_ler_nao_vazio()
test_varios_arquivos_ordenados()
test_arquivos_duplicados_em_regra()
test_vivos_vazio_irmaos_ainda_funciona()
test_irmaos_true_sem_base_nao_adiciona_nada()
test_na_tela_len_maior_igual_0x72_retorna_txt()
test_na_tela_len_menor_0x72_retorna_vazio()
test_irmaos_com_itm()
test_conjunto_quais_remove_string_vazia()
test_irmaos_and_precisa_dos_dois()
test_irmaos_in_precisa_estar_em_quais()
print("CERTO")
