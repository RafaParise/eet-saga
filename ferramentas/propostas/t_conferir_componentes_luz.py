from funcao import luz


class MockJ:
    def __init__(self, conteudos):
        self.conteudos = conteudos

    def ler(self, nome):
        return self.conteudos.get(nome, b"")


# Caso comum: todos os valores batem
j1 = MockJ({
    "fpdraw.glsl": b"luz = 1.0;",
    "fpfont.glsl": b"luz = 1.0;",
    "fpseam.glsl": b"luz = 1.0;",
    "fpselect.glsl": b"luz = 1.0;",
    "fpsprite.glsl": b"luz = 1.0;",
    "fptone.glsl": b"luz = 1.0;",
    "fpyuv.glsl": b"luz = 1.0;",
    "fpyuvgry.glsl": b"luz = 1.0;",
})
assert luz(luz=1.0)(j1) == []

# Valor ausente em um shader
j2 = MockJ({
    "fpdraw.glsl": b"luz = 1.0;",
    "fpfont.glsl": b"outro = 2.0;",
    "fpseam.glsl": b"luz = 1.0;",
    "fpselect.glsl": b"luz = 1.0;",
    "fpsprite.glsl": b"luz = 1.0;",
    "fptone.glsl": b"luz = 1.0;",
    "fpyuv.glsl": b"luz = 1.0;",
    "fpyuvgry.glsl": b"luz = 1.0;",
})
assert "ausente" in luz(luz=1.0)(j2)[0]

# Valor diferente do prometido
j3 = MockJ({
    "fpdraw.glsl": b"luz = 2.0;",
    "fpfont.glsl": b"luz = 1.0;",
    "fpseam.glsl": b"luz = 1.0;",
    "fpselect.glsl": b"luz = 1.0;",
    "fpsprite.glsl": b"luz = 1.0;",
    "fptone.glsl": b"luz = 1.0;",
    "fpyuv.glsl": b"luz = 1.0;",
    "fpyuvgry.glsl": b"luz = 1.0;",
})
assert "prometido 1.0" in luz(luz=1.0)(j3)[0]

# Limite exato, um a menos, um a mais
j4 = MockJ({n: b"luz = 5.0;" for n in ["fpdraw.glsl", "fpfont.glsl", "fpseam.glsl", "fpselect.glsl", "fpsprite.glsl", "fptone.glsl", "fpyuv.glsl", "fpyuvgry.glsl"]})
assert luz(luz=5.0)(j4) == []
j4b = MockJ({n: b"luz = 5.0;" for n in ["fpdraw.glsl", "fpfont.glsl", "fpseam.glsl", "fpselect.glsl", "fpsprite.glsl", "fptone.glsl", "fpyuv.glsl", "fpyuvgry.glsl"]})
assert "prometido 4.0" in luz(luz=4.0)(j4b)[0]
assert "prometido 6.0" in luz(luz=6.0)(j4b)[0]

# Shader vazio
j5 = MockJ({n: b"" for n in ["fpdraw.glsl", "fpfont.glsl", "fpseam.glsl", "fpselect.glsl", "fpsprite.glsl", "fptone.glsl", "fpyuv.glsl", "fpyuvgry.glsl"]})
assert all("ausente" in m for m in luz(luz=1.0)(j5))

# Múltiplas chaves em quer
j6 = MockJ({
    "fpdraw.glsl": b"luz = 1.0; brilho = 2.0;",
    "fpfont.glsl": b"luz = 1.0; brilho = 3.0;",
    "fpseam.glsl": b"luz = 1.0; brilho = 2.0;",
    "fpselect.glsl": b"luz = 1.0; brilho = 2.0;",
    "fpsprite.glsl": b"luz = 1.0; brilho = 2.0;",
    "fptone.glsl": b"luz = 1.0; brilho = 2.0;",
    "fpyuv.glsl": b"luz = 1.0; brilho = 2.0;",
    "fpyuvgry.glsl": b"luz = 1.0; brilho = 2.0;",
})
assert "prometido 2.0" in luz(luz=1.0, brilho=2.0)(j6)[0]

# Valor negativo
j7 = MockJ({n: b"luz = -1.5;" for n in ["fpdraw.glsl", "fpfont.glsl", "fpseam.glsl", "fpselect.glsl", "fpsprite.glsl", "fptone.glsl", "fpyuv.glsl", "fpyuvgry.glsl"]})
assert luz(luz=-1.5)(j7) == []

# Valor decimal
j8 = MockJ({n: b"luz = 0.5;" for n in ["fpdraw.glsl", "fpfont.glsl", "fpseam.glsl", "fpselect.glsl", "fpsprite.glsl", "fptone.glsl", "fpyuv.glsl", "fpyuvgry.glsl"]})
assert luz(luz=0.5)(j8) == []

# Chave que não existe em nenhum shader
j9 = MockJ({n: b"luz = 1.0;" for n in ["fpdraw.glsl", "fpfont.glsl", "fpseam.glsl", "fpselect.glsl", "fpsprite.glsl", "fptone.glsl", "fpyuv.glsl", "fpyuvgry.glsl"]})
assert all("ausente" in m for m in luz(inexistente=42)(j9))

print("CERTO")
