from funcao import tem_conserto


def _spl(effect_id, param, offset_efeitos=0x6E):
    """Monta bytes mínimos de .spl: header 0x6A, offset em 0x6A, efeitos em offset_efeitos."""
    param_b = param.encode("latin1") + b"\0"
    param_b = param_b[:8].ljust(8, b"\0")
    efeito = effect_id.to_bytes(2, "little") + b"\0" * 18 + param_b + b"\0" * 20
    header = b"\0" * 0x6A + offset_efeitos.to_bytes(4, "little")
    return header + efeito


def _buffer_vazio():
    """Buffer válido (>= 110 bytes) sem efeitos: offset aponta para fim do arquivo."""
    return b"\0" * 0x6A + (0x6E).to_bytes(4, "little")


def _ler_ok(arquivo, ext):
    if arquivo == "testb":
        return _spl(321, "TESTD")
    if arquivo == "testd":
        return _spl(321, "TESTB")
    return _buffer_vazio()


def _ler_vazio(arquivo, ext):
    return _buffer_vazio()


def _ler_none(arquivo, ext):
    return _buffer_vazio()


def _ler_so_b(arquivo, ext):
    if arquivo == "testb":
        return _spl(321, "TESTD")
    return _buffer_vazio()


def _ler_so_d(arquivo, ext):
    if arquivo == "testd":
        return _spl(321, "TESTB")
    return _buffer_vazio()


def _ler_effect_320(arquivo, ext):
    if arquivo == "testb":
        return _spl(320, "TESTD")
    if arquivo == "testd":
        return _spl(320, "TESTB")
    return _buffer_vazio()


def _ler_effect_322(arquivo, ext):
    if arquivo == "testb":
        return _spl(322, "TESTD")
    if arquivo == "testd":
        return _spl(322, "TESTB")
    return _buffer_vazio()


def _ler_param_curto(arquivo, ext):
    if arquivo == "testb":
        return _spl(321, "TEST")
    if arquivo == "testd":
        return _spl(321, "TEST")
    return _buffer_vazio()


def _ler_param_longo(arquivo, ext):
    if arquivo == "testb":
        return _spl(321, "TESTDX")
    if arquivo == "testd":
        return _spl(321, "TESTBX")
    return _buffer_vazio()


def _ler_multiplos(arquivo, ext):
    if arquivo == "testb":
        return _spl(321, "TESTD") + _spl(321, "OUTRO", offset_efeitos=0x6E + 48)
    if arquivo == "testd":
        return _spl(321, "TESTB") + _spl(321, "OUTRO", offset_efeitos=0x6E + 48)
    return _buffer_vazio()


# Caso comum: ambos têm effect 321 com parâmetros corretos
assert tem_conserto(_ler_ok, "TEST") is True

# Lista vazia / texto vazio: ler devolve bytes válidos sem efeitos
assert tem_conserto(_ler_vazio, "TEST") is False

# ler devolve None -> tratado como buffer vazio
assert tem_conserto(_ler_none, "TEST") is False

# Só B tem o parâmetro
assert tem_conserto(_ler_so_b, "TEST") is False

# Só D tem o parâmetro
assert tem_conserto(_ler_so_d, "TEST") is False

# Effect 320 não passa (filtro == 321)
assert tem_conserto(_ler_effect_320, "TEST") is False

# Effect 322 não passa (filtro == 321)
assert tem_conserto(_ler_effect_322, "TEST") is False

# Parâmetro curto (um a menos): "TEST" em vez de "TESTD"/"TESTB"
assert tem_conserto(_ler_param_curto, "TEST") is False

# Parâmetro longo (um a mais): "TESTDX"/"TESTBX"
assert tem_conserto(_ler_param_longo, "TEST") is False

# Múltiplos efeitos no arquivo: só um é 321 com param certo
assert tem_conserto(_ler_multiplos, "TEST") is True

print("CERTO")
