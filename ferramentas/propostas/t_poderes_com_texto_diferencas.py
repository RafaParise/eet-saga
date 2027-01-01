from funcao import diferencas


def _ler_vazio(nome):
    return b""


def _ler_pequeno(nome):
    return b"x" * 0x71


def _ler_exato_72(nome):
    return b"x" * 0x72


def _ler_normal(nome):
    b = bytearray(0x72)
    b[8:12] = (100).to_bytes(4, "little")
    b[0x50:0x54] = (200).to_bytes(4, "little")
    b[0x3A:0x42] = b"icon1\0\0\0"
    return bytes(b)


def _ler_nome_diferente(nome):
    b = bytearray(0x72)
    b[8:12] = (999).to_bytes(4, "little")
    b[0x50:0x54] = (200).to_bytes(4, "little")
    b[0x3A:0x42] = b"icon1\0\0\0"
    return bytes(b)


def _ler_texto_diferente(nome):
    b = bytearray(0x72)
    b[8:12] = (100).to_bytes(4, "little")
    b[0x50:0x54] = (888).to_bytes(4, "little")
    b[0x3A:0x42] = b"icon1\0\0\0"
    return bytes(b)


def _ler_icone_diferente(nome):
    b = bytearray(0x72)
    b[8:12] = (100).to_bytes(4, "little")
    b[0x50:0x54] = (200).to_bytes(4, "little")
    b[0x3A:0x42] = b"iconX\0\0\0"
    return bytes(b)


def _ler_exato_72(nome):
    return b"x" * 0x72


def _txt_simples(num):
    return {100: "nome_ok", 200: "texto_ok", 999: "nome_errado", 888: "texto_errado"}.get(num, "")


def _txt_com_r(num):
    return {100: "nome_ok\r", 200: "texto_ok\r"}.get(num, "")


assert diferencas({}, _ler_vazio, _txt_simples) == []

assert diferencas({"SPL1": {"muda": []}}, _ler_normal, _txt_simples) == []

assert diferencas({"SPL1": {"muda": ["nome"]}}, _ler_pequeno, _txt_simples) == ["SPL1.spl: nao existe"]

assert diferencas({"SPL1": {"muda": ["nome"], "nome": ""}}, _ler_exato_72, _txt_simples) == []

assert diferencas({"SPL1": {"muda": ["nome"], "nome": "nome_ok"}}, _ler_normal, _txt_simples) == []

assert diferencas({"SPL1": {"muda": ["nome"], "nome": "nome_errado"}}, _ler_nome_diferente, _txt_simples) == []

assert diferencas({"SPL1": {"muda": ["nome"], "nome": "nome_ok"}}, _ler_nome_diferente, _txt_simples) == ["SPL1.spl: nome e 'nome_errado', devia ser 'nome_ok'"]

assert diferencas({"SPL1": {"muda": ["texto"], "texto": "texto_ok"}}, _ler_texto_diferente, _txt_simples) == ["SPL1.spl: texto e 'texto_errado', devia ser 'texto_ok'"]

assert diferencas({"SPL1": {"muda": ["icone"], "icone": "icon1"}}, _ler_icone_diferente, _txt_simples) == ["SPL1.spl: icone e 'iconx', devia ser 'icon1'"]

assert diferencas({"SPL1": {"muda": ["nome", "texto"], "nome": "nome_ok", "texto": "texto_ok"}}, _ler_normal, _txt_simples) == []

assert diferencas({"SPL1": {"muda": ["nome"], "nome": "nome_ok\r"}}, _ler_normal, _txt_com_r) == []

assert diferencas({"SPL1": {"muda": ["nome"], "nome": ""}}, _ler_normal, _txt_simples) == ["SPL1.spl: nome e 'nome_ok', devia ser ''"]

assert diferencas({"SPL1": {"muda": ["icone"], "icone": "icon1"}}, _ler_normal, _txt_simples) == []

assert diferencas({"A": {"muda": ["nome"], "nome": "x"}, "B": {"muda": ["texto"], "texto": "y"}}, _ler_normal, _txt_simples) == ["A.spl: nome e 'nome_ok', devia ser 'x'", "B.spl: texto e 'texto_ok', devia ser 'y'"]

print("CERTO")
