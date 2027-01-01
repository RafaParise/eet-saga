from funcao import numeros


class FonteMock:
    def __init__(self, dados):
        self.dados = dados

    def ler(self, nome, ext):
        return self.dados.get((nome, ext), b"")


def u16(v):
    return v.to_bytes(2, "little")


def u32(v):
    return v.to_bytes(4, "little")


def i32(v):
    return v.to_bytes(4, "little", signed=True)


def i16(v):
    return v.to_bytes(2, "little", signed=True)


def make_spl(ho=0x100, hn=1, eo=0x200, gn=0, niveis=None):
    """Monta um SPL mínimo: header + níveis + efeitos (globais + níveis)."""
    if niveis is None:
        niveis = []
    
    # O header fica em 0x64 (100 bytes)
    # struct "<IHIHH" = 14 bytes em 0x64..0x71
    # Dados começam em 0x72 (114)
    # ho aponta para onde começam os níveis (cada nível = 40 bytes)
    # eo aponta para onde começam os efeitos (cada efeito = 48 bytes)
    
    base_dados = 0x72  # 100 + 14
    ho_real = base_dados
    eo_real = base_dados + 40 * hn
    
    # Padding até 0x64
    padding = b"\0" * 0x64
    # Header em 0x64
    header = u32(ho_real) + u16(hn) + u32(eo_real) + u16(0) + u16(gn)
    
    # Níveis - estrutura conforme magia():
    # b+0: tipo (B)
    # b+12 (0xC): alvo (B)
    # b+14 (0xE): alcance (H), minimo (H), vel (H)
    # b+30 (0x1E): n (H), ini (H)
    # b+38 (0x26): proj (H)
    nivel_bytes = b""
    efeito_idx = gn  # efeitos dos níveis começam depois dos globais
    for n in niveis:
        nivel_bytes += (
            bytes([n.get("tipo", 1)]) +           # offset 0: tipo
            b"\0" * 11 +                           # offset 1-11: padding
            bytes([n.get("alvo", 1)]) +           # offset 12 (0xC): alvo
            b"\0" +                                # offset 13: padding
            u16(n.get("alcance", 1)) +            # offset 14 (0xE): alcance
            u16(n.get("minimo", 1)) +             # offset 16: minimo
            u16(n.get("vel", 1)) +                # offset 18: vel
            b"\0" * 10 +                           # offset 20-29: padding
            u16(n.get("n", 0)) +                  # offset 30 (0x1E): n
            u16(efeito_idx) +                     # offset 32: ini
            b"\0" * 4 +                            # offset 34-37: padding
            u16(n.get("proj", 1))                 # offset 38 (0x26): proj
        )
        efeito_idx += n.get("n", 0)
    
    # Efeitos globais
    globais = b""
    for _ in range(gn):
        globais += make_efeito()
    
    # Efeitos dos níveis - usa op e rec do nível
    efeitos_nivel = b""
    for n in niveis:
        for _ in range(n.get("n", 0)):
            efeitos_nivel += make_efeito(op=n.get("op", 1), rec=n.get("rec", b""))
    
    return padding + header + nivel_bytes + globais + efeitos_nivel


def make_efeito(op=1, alvo=1, poder=0, a=0, b=0, tempo=0, res=0, dur=0, p1=0, p2=0, rec=b"", mx=0, mn=0, sv=0, sb=0, esp=0):
    """48 bytes de efeito SPL: <HBBiiBBiBB8siiiii"""
    rec_bytes = rec[:8].ljust(8, b"\0")
    return (
        u16(op) +                    # H: op
        bytes([alvo, poder]) +       # BB: alvo, poder
        i32(a) + i32(b) +            # ii: a, b
        bytes([tempo, res]) +        # BB: tempo, res
        i32(dur) +                   # i: dur
        bytes([p1, p2]) +            # BB: p1, p2
        rec_bytes +                  # 8s: rec
        i32(mx) + i32(mn) + i32(sv) + i32(sb) + i32(esp)  # iiiii: mx, mn, sv, sb, esp
    )


def make_eff_v2(op=1, alvo=1, a=0, b=0, tempo=0, dur=0, p1=0, p2=0, rec=b"", mx=0, mn=0, sv=0, sb=0, esp=0):
    """EFF V2.0 solto (0x48 bytes)."""
    d = bytearray(0x48)
    for i, v in enumerate((op, alvo, 0, a, b)):
        d[0x10 + i*4:0x10 + i*4 + 4] = i32(v)
    d[0x24:0x28] = i32(tempo)
    d[0x28:0x2C] = i32(dur)
    d[0x2C:0x2E] = i16(p1)
    d[0x2E:0x30] = i16(p2)
    d[0x30:0x38] = rec[:8].ljust(8, b"\0")
    for i, v in enumerate((mx, mn, sv, sb, esp)):
        d[0x38 + i*4:0x38 + i*4 + 4] = i32(v)
    return bytes(d)


# 1. Caso comum: SPL com 1 nível, 1 efeito global, 1 efeito no nível
fonte1 = FonteMock({
    ("teste", "spl"): make_spl(
        hn=1, gn=1,
        niveis=[{"n": 1, "ini": 0, "op": 100, "rec": b"teste"}]
    )
})
r = numeros(fonte1, "teste")
assert len(r) == 1
assert len(r[0]) == 2
assert isinstance(r[0][0], tuple)
assert isinstance(r[0][1], frozenset)

# 2. Lista vazia: fonte.ler devolve vazio
fonte_vazia = FonteMock({})
assert numeros(fonte_vazia, "naoexiste") == []

# 3. Limite fundo > 3
fonte_fundo = FonteMock({("x", "spl"): make_spl(hn=1, niveis=[{"n": 1, "ini": 0}])})
assert numeros(fonte_fundo, "x", fundo=4) == []

# 4. ext="eff" caminho direto
fonte_eff = FonteMock({("meu", "eff"): make_eff_v2(op=200, rec=b"efftest")})
r = numeros(fonte_eff, "meu", ext="eff")
assert len(r) == 1
assert r[0][0] == ()
assert isinstance(r[0][1], frozenset)

# 5. SPL sem níveis (hn=0) -> só globais
fonte_sem_niveis = FonteMock({("semnv", "spl"): make_spl(hn=0, gn=1)})
r = numeros(fonte_sem_niveis, "semnv")
assert len(r) == 1
assert r[0][0] == ()
assert isinstance(r[0][1], frozenset)

# 6. VISUAL op é ignorado (op 7 em VISUAL) - sem efeitos globais para não poluir
fonte_visual = FonteMock({
    ("vis", "spl"): make_spl(hn=1, gn=0, niveis=[{"n": 1, "ini": 0, "op": 7}])
})
r = numeros(fonte_visual, "vis")
assert len(r) == 1
assert len(r[0][1]) == 0

# 7. TECNICO op é ignorado (op 171 em TECNICO)
fonte_tecnico = FonteMock({
    ("tec", "spl"): make_spl(hn=1, gn=0, niveis=[{"n": 1, "ini": 0, "op": 171}])
})
r = numeros(fonte_tecnico, "tec")
assert len(r[0][1]) == 0

# 8. CURA op é ignorado (op 2 em CURA)
fonte_cura = FonteMock({
    ("cura", "spl"): make_spl(hn=1, gn=0, niveis=[{"n": 1, "ini": 0, "op": 2}])
})
r = numeros(fonte_cura, "cura")
assert len(r[0][1]) == 0

# 9. rec começa com #cure -> ignorado
fonte_rec_cure = FonteMock({
    ("reccure", "spl"): make_spl(hn=1, gn=0, niveis=[{"n": 1, "ini": 0, "op": 100, "rec": b"#cure123"}])
})
r = numeros(fonte_rec_cure, "reccure")
assert len(r[0][1]) == 0

# 10. rec começa com dw# -> ignorado
fonte_rec_dw = FonteMock({
    ("recdw", "spl"): make_spl(hn=1, gn=0, niveis=[{"n": 1, "ini": 0, "op": 100, "rec": b"dw#abc"}])
})
r = numeros(fonte_rec_dw, "recdw")
assert len(r[0][1]) == 0

# 11. SUB mapeia op para "spl" -> chamada recursiva (op 146 em SUB)
fonte_sub = FonteMock({
    ("pai", "spl"): make_spl(hn=1, gn=0, niveis=[{"n": 1, "ini": 0, "op": 146, "rec": b"sub1"}]),
    ("sub1", "spl"): make_spl(hn=1, gn=0, niveis=[{"n": 1, "ini": 0, "op": 999, "rec": b"ok"}]),
})
r = numeros(fonte_sub, "pai")
assert len(r) == 1
regras = r[0][1]
assert any(999 in reg for reg in regras)

# 12. SUB mapeia op para "eff" -> chamada recursiva com ext="eff" (op 177 em SUB -> "eff")
fonte_sub_eff = FonteMock({
    ("pai2", "spl"): make_spl(hn=1, gn=0, niveis=[{"n": 1, "ini": 0, "op": 177, "rec": b"subeff"}]),
    ("subeff", "eff"): make_eff_v2(op=888, rec=b"effok"),
})
r = numeros(fonte_sub_eff, "pai2")
assert len(r) == 1
regras = r[0][1]
assert any(888 in reg for reg in regras)

# 13. Efeito sem rec e sem SUB -> vai para else (linha 52)
fonte_sem_rec = FonteMock({
    ("semrec", "spl"): make_spl(hn=1, gn=0, niveis=[{"n": 1, "ini": 0, "op": 500, "rec": b""}]),
})
r = numeros(fonte_sem_rec, "semrec")
assert len(r) == 1
regras = r[0][1]
assert any(isinstance(reg, tuple) and len(reg) == 8 and reg[0] == 500 for reg in regras)

# 14. Limite de comparação: fundo == 3 ainda processa, fundo == 4 para
fonte_fundo3 = FonteMock({("f3", "spl"): make_spl(hn=1, niveis=[{"n": 1, "ini": 0, "op": 100}])})
assert numeros(fonte_fundo3, "f3", fundo=3) != []
assert numeros(fonte_fundo3, "f3", fundo=4) == []

# 15. Efeito com SUB mas rec vazio -> não entra no if ext and e["rec"]
fonte_sub_sem_rec = FonteMock({
    ("pai3", "spl"): make_spl(hn=1, gn=0, niveis=[{"n": 1, "ini": 0, "op": 146, "rec": b""}]),
})
r = numeros(fonte_sub_sem_rec, "pai3")
assert len(r) == 1
regras = r[0][1]
assert any(isinstance(reg, tuple) and reg[0] == 146 for reg in regras)

print("CERTO")
