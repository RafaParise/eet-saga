from funcao import pedidos

def make_wed(layers, base_size=512):
    """Constrói um buffer WED com as camadas dadas.
    layers: lista de dicts com chaves: w, h, nome, ot, oi, tiles (lista de (ini, qtd, sec)), values (bytes em oi)"""
    buf = bytearray(base_size)
    # Header
    buf[8:12] = len(layers).to_bytes(4, "little")
    buf[12:16] = (0).to_bytes(4, "little")  # _portas
    buf[16:20] = (20).to_bytes(4, "little")  # o=20
    offset = 20
    for layer in layers:
        w, h = layer["w"], layer["h"]
        nome = layer["nome"].encode("latin1")[:8].ljust(8, b"\0")
        ot, oi = layer["ot"], layer["oi"]
        buf[offset:offset+2] = w.to_bytes(2, "little")
        buf[offset+2:offset+4] = h.to_bytes(2, "little")
        buf[offset+4:offset+12] = nome
        buf[offset+12:offset+16] = b"\0\0\0\0"
        buf[offset+16:offset+20] = ot.to_bytes(4, "little")
        buf[offset+20:offset+24] = oi.to_bytes(4, "little")
        # Tiles
        for z, (ini, qtd, sec) in enumerate(layer.get("tiles", [])):
            t_off = ot + 10 * z
            buf[t_off:t_off+2] = ini.to_bytes(2, "little")
            buf[t_off+2:t_off+4] = qtd.to_bytes(2, "little")
            buf[t_off+4:t_off+6] = sec.to_bytes(2, "little")
        # Values
        if "values" in layer:
            buf[oi:oi+len(layer["values"])] = layer["values"]
        offset += 24
    return bytes(buf)

# Caso comum: uma camada 2x2, qtd>0 e sec!=0xFFFF
wed = make_wed([{
    "w": 2, "h": 2, "nome": "teste", "ot": 100, "oi": 200,
    "tiles": [
        (0, 2, 5),    # tile 0: ini=0, qtd=2, sec=5
        (2, 1, 0xFFFF), # tile 1: ini=2, qtd=1, sec=0xFFFF
        (3, 0, 10),   # tile 2: ini=3, qtd=0, sec=10
        (0, 0, 0xFFFF), # tile 3: ini=0, qtd=0, sec=0xFFFF
    ],
    "values": (7).to_bytes(2, "little") + (3).to_bytes(2, "little") + (9).to_bytes(2, "little")
}])
# Tile 0: qtd=2 -> lê índices 0,1 -> valores 7,3; sec=5 -> max(7,3,5)=7
# Tile 1: qtd=1 -> lê índice 2 -> valor 9; sec=0xFFFF ignorado -> max(7,9)=9
# Tile 2: qtd=0 -> só sec=10 -> max(9,10)=10
# Tile 3: qtd=0, sec=0xFFFF -> nada -> max=10
assert pedidos(wed) == [("teste", 2, 2, 10)], "caso comum"

# Lista vazia: n=0
wed_vazio = make_wed([])
assert pedidos(wed_vazio) == [], "n=0"

# Nome vazio: deve pular a camada
wed_nome_vazio = make_wed([{"w": 2, "h": 2, "nome": "", "ot": 100, "oi": 200, "tiles": []}])
assert pedidos(wed_nome_vazio) == [], "nome vazio"

# w=0: deve pular
wed_w_zero = make_wed([{"w": 0, "h": 2, "nome": "x", "ot": 100, "oi": 200, "tiles": []}])
assert pedidos(wed_w_zero) == [], "w=0"

# h=0: deve pular
wed_h_zero = make_wed([{"w": 2, "h": 0, "nome": "x", "ot": 100, "oi": 200, "tiles": []}])
assert pedidos(wed_h_zero) == [], "h=0"

# qtd=0: não lê de oi, usa apenas sec
wed_qtd_zero = make_wed([{
    "w": 1, "h": 1, "nome": "a", "ot": 100, "oi": 200,
    "tiles": [(0, 0, 8)],
    "values": b""
}])
assert pedidos(wed_qtd_zero) == [("a", 1, 1, 8)], "qtd=0 usa sec"

# sec=0xFFFF: não usa sec, usa apenas qtd
wed_sec_max = make_wed([{
    "w": 1, "h": 1, "nome": "b", "ot": 100, "oi": 200,
    "tiles": [(0, 1, 0xFFFF)],
    "values": (6).to_bytes(2, "little")
}])
assert pedidos(wed_sec_max) == [("b", 1, 1, 6)], "sec=0xFFFF ignora sec"

# Limite: maior inicia em -1, qtd=1 com valor 0 -> maior=0
wed_maior_zero = make_wed([{
    "w": 1, "h": 1, "nome": "c", "ot": 100, "oi": 200,
    "tiles": [(0, 1, 0xFFFF)],
    "values": (0).to_bytes(2, "little")
}])
assert pedidos(wed_maior_zero) == [("c", 1, 1, 0)], "maior=0 vindo de qtd"

# Limite: sec=0xFFFE (um a menos que 0xFFFF) deve ser usado
wed_sec_quase_max = make_wed([{
    "w": 1, "h": 1, "nome": "d", "ot": 100, "oi": 200,
    "tiles": [(0, 0, 0xFFFE)],
    "values": b""
}])
assert pedidos(wed_sec_quase_max) == [("d", 1, 1, 0xFFFE)], "sec=0xFFFE usado"

# Duas camadas: segunda válida, primeira pulada (nome vazio)
wed_duas = make_wed([
    {"w": 2, "h": 2, "nome": "", "ot": 100, "oi": 200, "tiles": []},
    {"w": 1, "h": 1, "nome": "ok", "ot": 150, "oi": 250,
     "tiles": [(0, 1, 0xFFFF)],
     "values": (42).to_bytes(2, "little")}
])
assert pedidos(wed_duas) == [("ok", 1, 1, 42)], "duas camadas, primeira pulada"

# qtd>0 com multi-valores: maior vem do max dos valores lidos
wed_multi_qtd = make_wed([{
    "w": 1, "h": 1, "nome": "e", "ot": 100, "oi": 200,
    "tiles": [(0, 3, 0xFFFF)],
    "values": (1).to_bytes(2, "little") + (5).to_bytes(2, "little") + (3).to_bytes(2, "little")
}])
assert pedidos(wed_multi_qtd) == [("e", 1, 1, 5)], "max de qtd=3"

print("CERTO")
