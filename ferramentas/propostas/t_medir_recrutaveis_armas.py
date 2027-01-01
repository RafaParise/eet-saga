from funcao import armas


class Leitor:
    def __init__(self, dados):
        self.dados = dados

    def ler(self, item, tipo):
        return self.dados.get(item, b"")


def make_itm(proficiency, enchantment, offset, n, extended_headers):
    """Cria um ITM valido.
    extended_headers: lista de (tipo, byte2) para cada extended header.
    """
    tamanho = offset + 56 * n
    itm = bytearray(tamanho)
    itm[0:4] = b"ITM "
    itm[0x31] = proficiency
    # enchantment (4 bytes little-endian at 0x60)
    itm[0x60:0x64] = enchantment.to_bytes(4, "little")
    # offset (4 bytes little-endian at 0x64)
    itm[0x64:0x68] = offset.to_bytes(4, "little")
    # n (2 bytes little-endian at 0x68)
    itm[0x68:0x6A] = n.to_bytes(2, "little")
    for k, (tipo, byte2) in enumerate(extended_headers):
        base = offset + 56 * k
        itm[base] = tipo
        itm[base + 2] = byte2
    return bytes(itm)


# Caso comum: ITM valido com tipos 1 e 2 (perto e distancia)
itm_valido = make_itm(5, 10, 0x72, 2, [(1, 1), (2, 1)])

# ITM com tipo 4 (lancador)
itm_lancador = make_itm(7, 15, 0x72, 1, [(4, 1)])

# ITM invalido: cabecalho errado
itm_cabecalho_errado = b"XXXX" + b"\x00" * 0x70

# ITM invalido: muito curto (< 0x72)
itm_curto = b"ITM " + b"\x00" * 50

# ITM sem armas (byte 2 != 1 nos extended headers)
itm_sem_armas = make_itm(3, 5, 0x72, 1, [(1, 0)])  # byte2 = 0

# ITM com n = 0 (sem extended headers)
itm_sem_extended = make_itm(2, 8, 0x72, 0, [])

# Limite: offset exatamente no final do arquivo minimo (0x72)
itm_offset_limite = make_itm(1, 3, 0x72, 1, [(1, 1)])

# Limite: offset um a mais (0x73) - extended header comeca fora
itm_offset_mais = bytearray(0x73 + 10)  # arquivo termina antes do extended header
itm_offset_mais[0:4] = b"ITM "
itm_offset_mais[0x31] = 1
itm_offset_mais[0x60:0x64] = (3).to_bytes(4, "little")
itm_offset_mais[0x64:0x68] = (0x73).to_bytes(4, "little")
itm_offset_mais[0x68:0x6A] = (1).to_bytes(2, "little")
itm_offset_mais = bytes(itm_offset_mais)

# Limite: n = 1 (minimo para ter extended header)
itm_n_um = make_itm(4, 6, 0x72, 1, [(2, 1)])

# Limite: n = 65535 (maximo uint16) - so testa que nao estoura, usa n=1 real
itm_n_max = make_itm(4, 6, 0x72, 65535, [(1, 1)])

# Lista vazia
assert armas(Leitor({}), []) == []

# Item inexistente -> pula
assert armas(Leitor({"inexistente": b"ITM " + b"\x00" * 0x70}), ["inexistente"]) == []

# Caso comum: dois tipos de arma no mesmo item
leitor = Leitor({"espada": itm_valido, "arco": itm_lancador})
resultado = armas(leitor, ["espada", "arco"])
assert len(resultado) == 3
assert (1, 10, 5, "espada") in resultado
assert (2, 10, 5, "espada") in resultado
assert (4, 15, 7, "arco") in resultado

# Cabecalho invalido -> pula
assert armas(Leitor({"ruim": itm_cabecalho_errado}), ["ruim"]) == []

# Arquivo muito curto -> pula
assert armas(Leitor({"curto": itm_curto}), ["curto"]) == []

# Sem armas (byte 2 != 1) -> pula
assert armas(Leitor({"sem_armas": itm_sem_armas}), ["sem_armas"]) == []

# Sem extended headers (n=0) -> pula
assert armas(Leitor({"sem_ext": itm_sem_extended}), ["sem_ext"]) == []

# Offset no limite (0x72) funciona
assert armas(Leitor({"limite": itm_offset_limite}), ["limite"]) == [(1, 3, 1, "limite")]

# Offset um a mais (0x73) -> extended header invalido, pula
assert armas(Leitor({"offset_mais": itm_offset_mais}), ["offset_mais"]) == []

# n = 1 funciona
assert armas(Leitor({"n_um": itm_n_um}), ["n_um"]) == [(2, 6, 4, "n_um")]

# n grande nao estoura (so processa o que tem)
assert armas(Leitor({"n_max": itm_n_max}), ["n_max"]) == [(1, 6, 4, "n_max")]

# Multiplos itens, alguns invalidos
leitor2 = Leitor({
    "bom1": itm_valido,
    "ruim": itm_cabecalho_errado,
    "bom2": itm_lancador,
})
resultado2 = armas(leitor2, ["bom1", "ruim", "bom2"])
assert len(resultado2) == 3
assert (1, 10, 5, "bom1") in resultado2
assert (2, 10, 5, "bom1") in resultado2
assert (4, 15, 7, "bom2") in resultado2

print("CERTO")
