from funcao import arquivos

class MockLer:
    def __init__(self, data):
        self.data = data
    def ler(self, nome, ext):
        return self.data.get((nome, ext))

a = MockLer({
    ("spell1", "vvc"): b"vvc_from_a",
    ("spell1", "bam"): b"bam_from_a",
    ("sound1", "wav"): b"wav_from_a",
    ("sound2", "wav"): b"wav_from_a",
    ("sound3", "wav"): b"wav_from_a",
    ("limite", "wav"): b"wav_from_a",
    ("xlimite", "wav"): b"wav_from_a",
})
# vvc: offset 8 = bam name (8 bytes), offset 0x78/0x80/0x98 = sound names (8 bytes each)
def make_vvc(bam_name, s78="", s80="", s98=""):
    v = bytearray(160)
    v[8:16] = (bam_name + "\0").encode("latin-1")[:8]
    if s78: v[0x78:0x80] = (s78 + "\0").encode("latin-1")[:8]
    if s80: v[0x80:0x88] = (s80 + "\0").encode("latin-1")[:8]
    if s98: v[0x98:0xa0] = (s98 + "\0").encode("latin-1")[:8]
    return bytes(v)

i = MockLer({
    ("spell1", "vvc"): make_vvc("sound1", "sound1", "sound2"),
    ("sound1", "bam"): b"bam_from_i",
    ("sound1", "wav"): b"wav_from_i",
    ("sound2", "wav"): b"wav_from_i",
})

# Caso comum: vvc existe, bam encontrado, som no offset 0x78
out = arquivos(a, i, ["spell1"])
assert ("spell1", "vvc") in out and out[("spell1", "vvc")] == b"vvc_from_a"
assert ("sound1", "bam") in out and out[("sound1", "bam")] == b"bam_from_i"
assert ("sound1", "wav") in out and out[("sound1", "wav")] == b"wav_from_a"

# Lista vazia
assert arquivos(a, i, []) == {}

# vvc vazio (None) -> bam = n, sem vvc no out, sem som
i2 = MockLer({})
out2 = arquivos(a, i2, ["spell2"])
assert ("spell2", "vvc") not in out2
assert ("spell2", "bam") not in out2

# bam nao encontrado em i
i3 = MockLer({("spell3", "vvc"): b"\x00\x00\x00\x00\x00\x00\x00\x00spell3\0"})
out3 = arquivos(a, i3, ["spell3"])
assert ("spell3", "vvc") in out3
assert ("spell3", "bam") not in out3

# Som no offset 0x80 (128)
i4 = MockLer({("spell4", "vvc"): make_vvc("bam4", "", "sound2"), ("sound2", "wav"): b"wav_i"})
out4 = arquivos(a, i4, ["spell4"])
assert ("sound2", "wav") in out4 and out4[("sound2", "wav")] == b"wav_from_a"

# Som no offset 0x98 (152)
i5 = MockLer({("spell5", "vvc"): make_vvc("bam5", "", "", "sound3"), ("sound3", "wav"): b"wav_i"})
out5 = arquivos(a, i5, ["spell5"])
assert ("sound3", "wav") in out5 and out5[("sound3", "wav")] == b"wav_from_a"

# Nome do som vazio (so \0) -> nao entra
i6 = MockLer({("spell6", "vvc"): make_vvc("bam6", "\0")})
out6 = arquivos(a, i6, ["spell6"])
assert ("spell6", "vvc") in out6
assert not any(k[1] == "wav" for k in out6)

# Som nao encontrado em i -> nao entra
i7 = MockLer({("spell7", "vvc"): make_vvc("bam7", "nosound")})
out7 = arquivos(a, i7, ["spell7"])
assert ("spell7", "vvc") in out7
assert not any(k[1] == "wav" for k in out7)

# Limite: offset exato 0x78 (120) - primeiro byte do nome
i8 = MockLer({("spell8", "vvc"): make_vvc("bam8", "limite"), ("limite", "wav"): b"wav_i"})
out8 = arquivos(a, i8, ["spell8"])
assert ("limite", "wav") in out8

# Limite: offset 0x77 (um a menos) - nao deve pegar (o slice v[0x78:0x80] nao pega)
i9 = MockLer({("spell9", "vvc"): make_vvc("bam9", "xlimite"), ("xlimite", "wav"): b"wav_i"})
# make_vvc poe em 0x78, entao para testar 0x77 preciso vvc manual
vvc_menos = bytearray(160)
vvc_menos[8:16] = b"bam9\0\0\0\0"
vvc_menos[0x77:0x7f] = b"xlimite\0"
i9 = MockLer({("spell9", "vvc"): bytes(vvc_menos), ("xlimite", "wav"): b"wav_i"})
out9 = arquivos(a, i9, ["spell9"])
assert not any(k[1] == "wav" for k in out9)

# Limite: offset 0x80 (proximo slot valido) - deve pegar
i10 = MockLer({("spell10", "vvc"): make_vvc("bam10", "", "limite"), ("limite", "wav"): b"wav_i"})
out10 = arquivos(a, i10, ["spell10"])
assert ("limite", "wav") in out10

# Teste de erro: decode latin-1 com byte invalido (nao deve acontecer com latin-1, mas testa ValueError)
# latin-1 aceita tudo 0-255, entao nao ha ValueError possivel aqui. Pulamos.

print("CERTO")
