from funcao import criatura

# Molde com padrao nao-zero para detectar escritas em offset errado
molde = bytes([i % 256 for i in range(0x2D4)])
o = {"vida": 10, "for": 18, "int": 16, "sab": 14, "des": 15, "con": 16, "car": 12, "tend": 0x22}
f = {"ca": 5, "tac0": 15, "ataques": 2, "salva": [0, 0, 0, 0, 0], "r": {"fogo": 0, "frio": 0, "elet": 0, "acid": 0, "corte": 0, "esmaga": 0, "perfura": 0, "missil": 0}, "r_magia": 0, "nivel": 1, "dano": 6}
itens = {0: "sw1h01", 10: "sw1h02"}
scripts = ["scrl01", "scrl02"]

# Caso comum - save this result for offset tests
res = criatura(molde, o, f, itens, scripts)
assert len(res) > 0x2D4
assert res[0x10:0x14] == (0).to_bytes(4, "little")
assert res[0x20:0x24] == (0).to_bytes(4, "little")
assert res[0x24:0x28] == (10).to_bytes(2, "little") + (10).to_bytes(2, "little")
assert res[0x33] == 0
assert res[0x270] == 128
assert res[0x275] == 6
assert res[0x27B] == 0x22

# Offset 0x14 (20) para XP - mutacao 103: 20->21
# Original writes 3 uint32 (12 bytes) at offset 0x14
# Mutation would write at 0x15, leaving 0x14 as 0 but shifting everything
# Check all 12 bytes at correct offset are 0
assert res[0x14:0x20] == b"\0" * 12

# Offset 0x46 (70) para stats - mutacao 125: 70->71
# Verifica que CA esta no offset correto
assert res[0x46:0x48] == (5).to_bytes(2, "little", signed=True)  # ca
assert res[0x48:0x4A] == (5).to_bytes(2, "little", signed=True)  # ca again

# Slice nivel 0x234:0x237 (564:567) - mutacao 324: 567->568
assert res[0x234] == 1  # nivel
assert res[0x235] == 0
assert res[0x236] == 0

# Lista vazia de itens (mas f["dano"]=6 entao tem 1 efeito)
res = criatura(molde, o, f, {}, scripts)
# header 0x2D4 + mem(17*16=272) + lista(0) + efs(1*48) + final(80) = 1124
assert len(res) == 0x2D4 + 272 + 0 + 48 + 80

# Scripts vazios
res = criatura(molde, o, f, itens, [])
assert res[0x248:0x250] == b"\0" * 8

# Limites min(25, attr): 24, 25, 26
# Ordem no bytes: for(0x238), 0(0x239), int(0x23A), sab(0x23B), des(0x23C), con(0x23D), car(0x23E)
for attr, val, idx in [("for", 24, 0x238), ("int", 25, 0x23A), ("sab", 26, 0x23B)]:
    o2 = o.copy()
    o2[attr] = val
    res = criatura(molde, o2, f, itens, scripts)
    expected = val if val <= 25 else 25
    assert res[idx] == expected

# tend falsy -> 0x22
o2 = o.copy()
o2["tend"] = 0
res = criatura(molde, o2, f, itens, scripts)
assert res[0x27B] == 0x22

# legiao True -> 255
res = criatura(molde, o, f, itens, scripts, legiao=True)
assert res[0x270] == 255

# dano falsy -> sem efeito 73
f2 = f.copy()
f2["dano"] = 0
res = criatura(molde, o, f2, itens, scripts)
# sem efeito 73, so pode ter 233 se 10 em itens ou z0cwhala
# 10 em itens -> efeito 233,3,114 (opcode 233, target=1, power=0, param1=3, param2=114)
# procurar opcode 233 (0xe900) seguido de target=1, power=0, param1=3
assert b"\xe9\x00\x01\x00\x03\x00\x00\x00" in res

# z0cwhala em itens -> efeito 233,1,99 (opcode 233, target=1, power=0, param1=1, param2=99)
itens2 = {0: "z0cwhala"}
res = criatura(molde, o, f, itens2, scripts)
assert b"\xe9\x00\x01\x00\x01\x00\x00\x00" in res

# Scripts > 5 so pega 5
scripts_long = ["a", "b", "c", "d", "e", "f"]
res = criatura(molde, o, f, itens, scripts_long)
assert res[0x248:0x250] == b"a\0\0\0\0\0\0\0"
assert res[0x250:0x258] == b"b\0\0\0\0\0\0\0"

# Vaga 10 mapeia para indice 2
itens3 = {10: "teste"}
res = criatura(molde, o, f, itens3, scripts)
# vaga 10 -> vagas[2] = 0
# verifica no final do arquivo (vagas): 38 shorts little-endian
# struct.pack('<38hHH', *vagas, 0, 0) = 38*2 + 2*2 = 80 bytes
# vagas esta em res[-80:-4] (38 * 2 bytes)
vagas_bytes = res[-80:-4]
assert vagas_bytes[4] == 0 and vagas_bytes[5] == 0  # indice 2 = bytes 4,5 (little-endian short 0)

# Tamanho efeito 48 - mutacao 425: 48->49
# Com 2 itens e dano=6: 1 efeito (dano) + 1 efeito (item 10) = 2 efeitos
# Tamanho total deve incluir 2*48 = 96 bytes de efeitos
res2 = criatura(molde, o, f, itens, scripts)
# Verifica que o tamanho dos efeitos esta correto olhando o offset pe
# struct.unpack("<11I", ...) - 11 unsigned ints = 44 bytes
pm = int.from_bytes(res2[0x2A0:0x2A4], "little")
pi = int.from_bytes(res2[0x2B0:0x2B4], "little")
pv = int.from_bytes(res2[0x2B8:0x2BC], "little")
n_itens = int.from_bytes(res2[0x2C0:0x2C4], "little")
pe = int.from_bytes(res2[0x2C4:0x2C8], "little")
n_efs = int.from_bytes(res2[0x2C8:0x2CC], "little")
assert n_efs == 2
assert pv == pe + 48 * 2  # 48 bytes por efeito

# min(25, attr) cap 25 - mutacao 493: 25->26
o3 = o.copy()
o3["for"] = 30
res3 = criatura(molde, o3, f, itens, scripts)
assert res3[0x238] == 25  # capped at 25, not 26

# mem struct pack constants - mutacao 528: 0->1
# mem tem 17 entradas (7+9+1), cada uma 16 bytes = 272 bytes
# Verifica estrutura do mem
assert len(res2) >= pm + 272
# Primeira entrada do mem: n=0, t=0 -> HHHHII = 0,0,0,0,0,0
mem_start = pm
# HHHHII = 6 * 2 + 2 * 4 = 12 + 8 = 20? Wait: H=2, I=4. HHHHII = 4*2 + 2*4 = 8+8=16 bytes
# pack: 0,0,0,0,0,0
expected_mem0 = (0).to_bytes(2, "little") * 4 + (0).to_bytes(4, "little") * 2
assert res2[mem_start:mem_start+16] == expected_mem0

# Effect struct constants - mutacao 406: 0->1
# Effect struct: <HBBiiBBiBB8siiiiI = op, target, power, p1, p2, timing, resist, duration, prob, resref, ...
# For dano effect (op=73): target=1, power=0, p1=dano, p2=0, timing=9, resist=0, duration=0, prob=100, resref=b"", ...
# For item 10 effect (op=233): target=1, power=0, p1=3, p2=114, ...
# Check first effect (dano=6, op=73) at pe
ef1_start = pe
# HBBii = 2+1+1+4+4 = 12 bytes for op,target,power,p1,p2
op1 = int.from_bytes(res2[ef1_start:ef1_start+2], "little")
target1 = res2[ef1_start+2]
power1 = res2[ef1_start+3]
p1_1 = int.from_bytes(res2[ef1_start+4:ef1_start+8], "little")
p2_1 = int.from_bytes(res2[ef1_start+8:ef1_start+12], "little")
assert op1 == 73
assert target1 == 1
assert power1 == 0
assert p1_1 == 6  # dano value
assert p2_1 == 0

# Check second effect (item 10, op=233) at pe+48
ef2_start = pe + 48
op2 = int.from_bytes(res2[ef2_start:ef2_start+2], "little")
target2 = res2[ef2_start+2]
power2 = res2[ef2_start+3]
p1_2 = int.from_bytes(res2[ef2_start+4:ef2_start+8], "little")
p2_2 = int.from_bytes(res2[ef2_start+8:ef2_start+12], "little")
assert op2 == 233
assert target2 == 1
assert power2 == 0
assert p1_2 == 3
assert p2_2 == 114

# b[0x33] = 0 - mutacao 81: 0->1 (ja testado no caso comum linha 15)
# b[0x275] = 6 - mutacao 63: 6->7 (ja testado linha 17)

print("CERTO")
