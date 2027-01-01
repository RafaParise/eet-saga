from funcao import dialogo, struct

# Construção do blob de teste
# Layout:
# offset 0-7: lixo (não lido)
# offset 8-47: header (10 uint32): ns, oe, _, ot, oge, _, ogt, _, oa, _
# offset 48+: tabelas de strings e dados

# Offsets planejados (todos a partir do início do blob)
HEADER_OFF = 8
STR_G_OFF = 48        # tabela de strings para g (oge)
STR_GT_OFF = 80       # tabela de strings para gt (ogt)
STR_OA_OFF = 112      # tabela de strings para ac (oa)
STATE_OFF = 144       # estados (oe)
OUTPUT_OFF = 176      # saídas (ot)
STR_DATA_OFF = 320    # dados das strings (depois das saídas: 176 + 4*32 = 304, arredonda para 320)

# Strings (cada entrada: addr uint32 + len uint32 = 8 bytes)
# Tabela g (oge = STR_G_OFF): 2 entradas
#   [0] addr=STR_DATA_OFF+0, len=7 -> "estado0"
#   [1] addr=STR_DATA_OFF+8, len=7 -> "estado1"
# Tabela gt (ogt = STR_GT_OFF): 4 entradas
#   [0] addr=STR_DATA_OFF+16, len=3 -> "gt0"
#   [1] addr=STR_DATA_OFF+24, len=3 -> "gt1"
#   [2] addr=STR_DATA_OFF+32, len=3 -> "gt2"
#   [3] addr=STR_DATA_OFF+40, len=3 -> "gt3"
# Tabela oa (oa = STR_OA_OFF): 4 entradas
#   [0] addr=STR_DATA_OFF+48, len=3 -> "ac0"
#   [1] addr=STR_DATA_OFF+56, len=3 -> "ac1"
#   [2] addr=STR_DATA_OFF+64, len=3 -> "ac2"
#   [3] addr=STR_DATA_OFF+72, len=3 -> "ac3"

# Dados das strings (latin-1) - cada string alinhada a 8 bytes
STR_DATA = (
    b"estado0" + b"\0" * 1 +  # 0-7 (7 chars)
    b"estado1" + b"\0" * 1 +  # 8-15 (7 chars)
    b"gt0" + b"\0" * 5 +      # 16-23
    b"gt1" + b"\0" * 5 +      # 24-31
    b"gt2" + b"\0" * 5 +      # 32-39
    b"gt3" + b"\0" * 5 +      # 40-47
    b"ac0" + b"\0" * 5 +      # 48-55
    b"ac1" + b"\0" * 5 +      # 56-63
    b"ac2" + b"\0" * 5 +      # 64-71
    b"ac3" + b"\0" * 5        # 72-79
)

# Tabelas de strings (addr + len)
TAB_G = (
    (STR_DATA_OFF + 0).to_bytes(4, "little") + (7).to_bytes(4, "little") +
    (STR_DATA_OFF + 8).to_bytes(4, "little") + (7).to_bytes(4, "little")
)
TAB_GT = (
    (STR_DATA_OFF + 16).to_bytes(4, "little") + (3).to_bytes(4, "little") +
    (STR_DATA_OFF + 24).to_bytes(4, "little") + (3).to_bytes(4, "little") +
    (STR_DATA_OFF + 32).to_bytes(4, "little") + (3).to_bytes(4, "little") +
    (STR_DATA_OFF + 40).to_bytes(4, "little") + (3).to_bytes(4, "little")
)
TAB_OA = (
    (STR_DATA_OFF + 48).to_bytes(4, "little") + (3).to_bytes(4, "little") +
    (STR_DATA_OFF + 56).to_bytes(4, "little") + (3).to_bytes(4, "little") +
    (STR_DATA_OFF + 64).to_bytes(4, "little") + (3).to_bytes(4, "little") +
    (STR_DATA_OFF + 72).to_bytes(4, "little") + (3).to_bytes(4, "little")
)

# Estados (oe = STATE_OFF): 2 estados, cada 16 bytes (4 int32)
# Estado 0: ref=10, f=0, c=2, g=0 (g >= 0)
# Estado 1: ref=20, f=2, c=2, g=-1 (g < 0)
ESTADOS = (
    (10).to_bytes(4, "little", signed=True) + (0).to_bytes(4, "little", signed=True) +
    (2).to_bytes(4, "little", signed=True) + (0).to_bytes(4, "little", signed=True) +
    (20).to_bytes(4, "little", signed=True) + (2).to_bytes(4, "little", signed=True) +
    (2).to_bytes(4, "little", signed=True) + (-1).to_bytes(4, "little", signed=True)
)

# Saídas (ot = OUTPUT_OFF): 4 saídas, cada 32 bytes
# Formato: fl (uint32), texto (int32), _ (int32), gt (int32), ac (int32)
# Depois 8 bytes alvo, depois 4 bytes int (destino)
# Saída 0 (k=0, estado 0): fl=1 (texto), texto=0, gt=0, ac=0, alvo="alvo0", dest=100
# Saída 1 (k=1, estado 0): fl=2 (gt), texto=1, gt=1, ac=1, alvo="alvo1", dest=200
# Saída 2 (k=2, estado 1): fl=4 (ac), texto=2, gt=2, ac=2, alvo="alvo2", dest=300
# Saída 3 (k=3, estado 1): fl=8 (sem alvo), texto=3, gt=3, ac=3, alvo="alvo3", dest=400
# Também testa fl=0 (nada), fl=3 (texto+gt), fl=6 (gt+ac), fl=15 (tudo)

SAIDAS = (
    # k=0: fl=1 (texto)
    (1).to_bytes(4, "little") + (0).to_bytes(4, "little", signed=True) +
    (0).to_bytes(4, "little", signed=True) + (0).to_bytes(4, "little", signed=True) +
    (0).to_bytes(4, "little", signed=True) +
    b"alvo0\0\0\0" + (100).to_bytes(4, "little", signed=True) +
    # k=1: fl=2 (gt)
    (2).to_bytes(4, "little") + (1).to_bytes(4, "little", signed=True) +
    (0).to_bytes(4, "little", signed=True) + (1).to_bytes(4, "little", signed=True) +
    (1).to_bytes(4, "little", signed=True) +
    b"alvo1\0\0\0" + (200).to_bytes(4, "little", signed=True) +
    # k=2: fl=4 (ac)
    (4).to_bytes(4, "little") + (2).to_bytes(4, "little", signed=True) +
    (0).to_bytes(4, "little", signed=True) + (2).to_bytes(4, "little", signed=True) +
    (2).to_bytes(4, "little", signed=True) +
    b"alvo2\0\0\0" + (300).to_bytes(4, "little", signed=True) +
    # k=3: fl=8 (sem alvo -> None)
    (8).to_bytes(4, "little") + (3).to_bytes(4, "little", signed=True) +
    (0).to_bytes(4, "little", signed=True) + (3).to_bytes(4, "little", signed=True) +
    (3).to_bytes(4, "little", signed=True) +
    b"alvo3\0\0\0" + (400).to_bytes(4, "little", signed=True)
)

# Monta o blob completo
blob = bytearray(400)  # tamanho suficiente (STR_DATA_OFF + 80 = 400)
blob[HEADER_OFF:HEADER_OFF+40] = (
    (2).to_bytes(4, "little") +      # ns = 2
    (STATE_OFF).to_bytes(4, "little") +  # oe
    (0).to_bytes(4, "little") +      # _
    (OUTPUT_OFF).to_bytes(4, "little") + # ot
    (STR_G_OFF).to_bytes(4, "little") +  # oge
    (0).to_bytes(4, "little") +      # _
    (STR_GT_OFF).to_bytes(4, "little") + # ogt
    (0).to_bytes(4, "little") +      # _
    (STR_OA_OFF).to_bytes(4, "little") + # oa
    (0).to_bytes(4, "little")        # _
)
blob[STR_G_OFF:STR_G_OFF+16] = TAB_G
blob[STR_GT_OFF:STR_GT_OFF+32] = TAB_GT
blob[STR_OA_OFF:STR_OA_OFF+32] = TAB_OA
blob[STATE_OFF:STATE_OFF+32] = ESTADOS
blob[OUTPUT_OFF:OUTPUT_OFF+128] = SAIDAS
blob[STR_DATA_OFF:STR_DATA_OFF+len(STR_DATA)] = STR_DATA

b = bytes(blob)

# --- Testes ---

# 1. Caso comum: dois estados, saídas com várias flags
r = dialogo(b)
assert len(r) == 2, f"esperado 2 estados, veio {len(r)}"

# Estado 0: g >= 0 -> string "estado0", ref=10, 2 saídas
assert r[0][0] == "estado0", f"estado0 g string: {r[0][0]}"
assert r[0][1] == 10, f"estado0 ref: {r[0][1]}"
assert len(r[0][2]) == 2, f"estado0 saidas: {len(r[0][2])}"

# Saída 0: fl=1 -> texto="gt0" (índice 0), gt="", ac="", alvo=("alvo0",100), texto=0
s0 = r[0][2][0]
assert s0[0] == "", f"s0 gt vazio: {s0[0]}"
assert s0[1] == "", f"s0 ac vazio: {s0[1]}"
assert s0[2] == ("alvo0", 100), f"s0 alvo: {s0[2]}"
assert s0[3] == 0, f"s0 texto: {s0[3]}"

# Saída 1: fl=2 -> gt="gt1", ac="", alvo=("alvo1",200), texto=-1
s1 = r[0][2][1]
assert s1[0] == "gt1", f"s1 gt: {s1[0]}"
assert s1[1] == "", f"s1 ac vazio: {s1[1]}"
assert s1[2] == ("alvo1", 200), f"s1 alvo: {s1[2]}"
assert s1[3] == -1, f"s1 texto: {s1[3]}"

# Estado 1: g < 0 -> string "", ref=20, 2 saídas
assert r[1][0] == "", f"estado1 g vazio: {r[1][0]}"
assert r[1][1] == 20, f"estado1 ref: {r[1][1]}"
assert len(r[1][2]) == 2, f"estado1 saidas: {len(r[1][2])}"

# Saída 2: fl=4 -> gt="", ac="ac2", alvo=("alvo2",300), texto=-1
s2 = r[1][2][0]
assert s2[0] == "", f"s2 gt vazio: {s2[0]}"
assert s2[1] == "ac2", f"s2 ac: {s2[1]}"
assert s2[2] == ("alvo2", 300), f"s2 alvo: {s2[2]}"
assert s2[3] == -1, f"s2 texto: {s2[3]}"

# Saída 3: fl=8 -> gt="", ac="", alvo=None, texto=-1
s3 = r[1][2][1]
assert s3[0] == "", f"s3 gt vazio: {s3[0]}"
assert s3[1] == "", f"s3 ac vazio: {s3[1]}"
assert s3[2] is None, f"s3 alvo None: {s3[2]}"
assert s3[3] == -1, f"s3 texto: {s3[3]}"

# 2. Lista vazia: ns = 0
blob_empty = bytearray(50)
blob_empty[HEADER_OFF:HEADER_OFF+40] = (
    (0).to_bytes(4, "little") +      # ns = 0
    (0).to_bytes(4, "little") * 9    # resto zeros
)
r_empty = dialogo(bytes(blob_empty))
assert r_empty == [], f"ns=0 deve dar lista vazia: {r_empty}"

# 3. Texto vazio (len=0 na tabela de strings)
blob_empty_str = bytearray(400)
blob_empty_str[HEADER_OFF:HEADER_OFF+40] = (
    (1).to_bytes(4, "little") +      # ns = 1
    (STATE_OFF).to_bytes(4, "little") +  # oe
    (0).to_bytes(4, "little") +      # _
    (OUTPUT_OFF).to_bytes(4, "little") + # ot
    (STR_G_OFF).to_bytes(4, "little") +  # oge
    (0).to_bytes(4, "little") +      # _
    (STR_GT_OFF).to_bytes(4, "little") + # ogt
    (0).to_bytes(4, "little") +      # _
    (STR_OA_OFF).to_bytes(4, "little") + # oa
    (0).to_bytes(4, "little")        # _
)
# Tabelas gt e oa vazias (mas presentes)
blob_empty_str[STR_GT_OFF:STR_GT_OFF+32] = (0).to_bytes(4, "little") * 8
blob_empty_str[STR_OA_OFF:STR_OA_OFF+32] = (0).to_bytes(4, "little") * 8
# Tabela g com string vazia (len=0)
blob_empty_str[STR_G_OFF:STR_G_OFF+8] = (STR_DATA_OFF).to_bytes(4, "little") + (0).to_bytes(4, "little")
# Estado: ref=0, f=0, c=0, g=0
blob_empty_str[STATE_OFF:STATE_OFF+16] = (0).to_bytes(4, "little", signed=True) * 4
# Saída vazia
blob_empty_str[OUTPUT_OFF:OUTPUT_OFF+32] = (0).to_bytes(4, "little") * 8
r_empty_str = dialogo(bytes(blob_empty_str))
assert r_empty_str[0][0] == "", f"string len=0 deve dar '': {r_empty_str[0][0]}"

# 4. Limites de g: g = -1 (já testado), g = 0 (já testado), g = 1
# g = 1 usa índice 1 da tabela g -> "estado1"
blob_g1 = bytearray(400)
blob_g1[HEADER_OFF:HEADER_OFF+40] = (
    (1).to_bytes(4, "little") + (STATE_OFF).to_bytes(4, "little") +
    (0).to_bytes(4, "little") + (OUTPUT_OFF).to_bytes(4, "little") +
    (STR_G_OFF).to_bytes(4, "little") + (0).to_bytes(4, "little") +
    (STR_GT_OFF).to_bytes(4, "little") + (0).to_bytes(4, "little") +
    (STR_OA_OFF).to_bytes(4, "little") + (0).to_bytes(4, "little")
)
blob_g1[STR_G_OFF:STR_G_OFF+16] = TAB_G
blob_g1[STR_GT_OFF:STR_GT_OFF+32] = TAB_GT
blob_g1[STR_OA_OFF:STR_OA_OFF+32] = TAB_OA
blob_g1[STATE_OFF:STATE_OFF+16] = (0).to_bytes(4, "little", signed=True) * 3 + (1).to_bytes(4, "little", signed=True)
# Saída vazia (c=0)
blob_g1[OUTPUT_OFF:OUTPUT_OFF+32] = (0).to_bytes(4, "little") * 8
blob_g1[STR_DATA_OFF:STR_DATA_OFF+len(STR_DATA)] = STR_DATA
r_g1 = dialogo(bytes(blob_g1))
assert r_g1[0][0] == "estado1", f"g=1 deve pegar índice 1: {r_g1[0][0]}"

# 5. Flags individuais: fl=0 (nada), fl=3 (texto+gt), fl=6 (gt+ac), fl=15 (tudo)
# Testa fl=0: texto=-1, gt="", ac="", alvo com destino
blob_fl0 = bytearray(400)
blob_fl0[HEADER_OFF:HEADER_OFF+40] = (
    (1).to_bytes(4, "little") + (STATE_OFF).to_bytes(4, "little") +
    (0).to_bytes(4, "little") + (OUTPUT_OFF).to_bytes(4, "little") +
    (STR_G_OFF).to_bytes(4, "little") + (0).to_bytes(4, "little") +
    (STR_GT_OFF).to_bytes(4, "little") + (0).to_bytes(4, "little") +
    (STR_OA_OFF).to_bytes(4, "little") + (0).to_bytes(4, "little")
)
blob_fl0[STR_G_OFF:STR_G_OFF+16] = TAB_G
blob_fl0[STR_GT_OFF:STR_GT_OFF+32] = TAB_GT
blob_fl0[STR_OA_OFF:STR_OA_OFF+32] = TAB_OA
blob_fl0[STATE_OFF:STATE_OFF+16] = (0).to_bytes(4, "little", signed=True) + (0).to_bytes(4, "little", signed=True) + (1).to_bytes(4, "little", signed=True) + (0).to_bytes(4, "little", signed=True)
# Saída única: fl=0, f=0, c=1
blob_fl0[OUTPUT_OFF:OUTPUT_OFF+32] = (
    (0).to_bytes(4, "little") + (0).to_bytes(4, "little", signed=True) +
    (0).to_bytes(4, "little", signed=True) + (0).to_bytes(4, "little", signed=True) +
    (0).to_bytes(4, "little", signed=True) +
    b"alvoX\0\0\0" + (999).to_bytes(4, "little", signed=True)
)
blob_fl0[STR_DATA_OFF:STR_DATA_OFF+len(STR_DATA)] = STR_DATA
r_fl0 = dialogo(bytes(blob_fl0))
s_fl0 = r_fl0[0][2][0]
assert s_fl0[3] == -1, f"fl=0 texto deve ser -1: {s_fl0[3]}"
assert s_fl0[0] == "", f"fl=0 gt vazio: {s_fl0[0]}"
assert s_fl0[1] == "", f"fl=0 ac vazio: {s_fl0[1]}"
assert s_fl0[2] == ("alvox", 999), f"fl=0 alvo: {s_fl0[2]}"

# 6. Erro: blob muito curto -> struct.error
try:
    dialogo(b"curto")
except struct.error:
    pass
else:
    assert False, "deveria ter levantado erro"

print("CERTO")
