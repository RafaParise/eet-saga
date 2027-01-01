from funcao import grupos

class Leitor:
    def __init__(self, arquivos):
        self._arquivos = arquivos
    def nomes(self, ext):
        return [n[:-len("." + ext)] for n in self._arquivos if n.endswith("." + ext)]
    def ler(self, nome, ext):
        return self._arquivos[nome + "." + ext].encode("latin1")

# Caso comum: spawngrp.2da completo (funcao inclui linha de indice 0 1 2 como criatura)
leitor = Leitor({
    "spawngrp.2da": "2DA V1.0\n\nRDKOBOLD GOBLIN ORC\n0 1 2\n1 KOBOLD GOBLIN ORC\n2 KOBOLD2 GOBLIN2 ORC2\ndifficulty 5 10 15\n"
})
assert grupos(leitor) == {
    "rdkobold": (5, ["1", "kobold", "kobold2"]),
    "goblin": (10, ["2", "goblin", "goblin2"]),
    "orc": (15, ["orc", "orc2"]),
}

# spawngrp ausente -> {}
assert grupos(Leitor({})) == {}

# spawngrp vazio (so cabecalho) -> ValueError (funcao nao trata)
try:
    grupos(Leitor({"spawngrp.2da": "2DA V1.0\n\n"}))
    assert False, "esperava ValueError"
except ValueError:
    pass

# Linha difficulty ausente -> StopIteration (next sem default)
try:
    grupos(Leitor({"spawngrp.2da": "2DA V1.0\n\nA B\n0 1\n"}))
    assert False, "esperava StopIteration"
except StopIteration:
    pass

# Indice fora de alcance em forca -> IndexError
try:
    grupos(Leitor({"spawngrp.2da": "2DA V1.0\n\nA B\n0 1\ndifficulty 5\n"}))
    assert False, "esperava IndexError"
except IndexError:
    pass

# Linha de criatura sem coluna i+1 -> pula (len(x) > i+1)
leitor = Leitor({"spawngrp.2da": "2DA V1.0\n\nA\n0\ndifficulty 7\n1 X\n"})
assert grupos(leitor) == {"a": (7, ["x"])}

# Valor * na criatura -> pula (x[i+1] != "*")
leitor = Leitor({"spawngrp.2da": "2DA V1.0\n\nA\n0\ndifficulty 3\n1 *\n2 Y\n"})
assert grupos(leitor) == {"a": (3, ["y"])}

# Primeira coluna nao digito -> pula (x[0].isdigit())
leitor = Leitor({"spawngrp.2da": "2DA V1.0\n\nA\n0\ndifficulty 2\nNAO_DIGITO Z\n1 W\n"})
assert grupos(leitor) == {"a": (2, ["w"])}

# Varios grupos, so alguns com criaturas (inclui linha de indice)
leitor = Leitor({"spawngrp.2da": "2DA V1.0\n\nA B C\n0 1 2\ndifficulty 1 2 3\n1 X *\n2 * Y\n"})
assert grupos(leitor) == {"a": (1, ["1", "x"]), "b": (2, ["2", "y"]), "c": (3, [])}

# Nomes de grupos em maiusculas -> lower no resultado (inclui linha de indice)
leitor = Leitor({"spawngrp.2da": "2DA V1.0\n\nGRUPO1 GRUPO2\n0 1\ndifficulty 9 8\n1 MONSTRO1 MONSTRO2\n"})
assert grupos(leitor) == {"grupo1": (9, ["1", "monstro1"]), "grupo2": (8, ["monstro2"])}

# Dificuldade zero e negativa (int converte)
leitor = Leitor({"spawngrp.2da": "2DA V1.0\n\nA\n0\ndifficulty 0\n1 X\n"})
assert grupos(leitor) == {"a": (0, ["x"])}

# Linha difficulty com espacos extras -> split() remove
leitor = Leitor({"spawngrp.2da": "2DA V1.0\n\nA\n0\ndifficulty   42  \n1 X\n"})
assert grupos(leitor) == {"a": (42, ["x"])}

# Linha de criatura com colunas extras -> pega tudo a partir de i+1
leitor = Leitor({"spawngrp.2da": "2DA V1.0\n\nA B\n0 1\ndifficulty 5 6\n1 X EXTRA\n2 Y EXTRA\n"})
assert grupos(leitor) == {"a": (5, ["1", "x", "y"]), "b": (6, ["extra", "extra"])}

# spawngrp presente -> nao retorna {} (pega 'not in' virando 'in')
assert grupos(Leitor({"spawngrp.2da": "2DA V1.0\n\nA\n0\ndifficulty 1\n1 X\n"})) != {}

# Linha difficulty com case diferente -> lower() compara
leitor = Leitor({"spawngrp.2da": "2DA V1.0\n\nA\n0\nDIFFICULTY 9\n1 X\n"})
assert grupos(leitor) == {"a": (9, ["x"])}

# Indice i no limite de forca (ultimo grupo) - funcao pega linha de indice como criatura
leitor = Leitor({"spawngrp.2da": "2DA V1.0\n\nA B\n0 1\ndifficulty 7 8\n1 X\n2 Y\n"})
assert grupos(leitor) == {"a": (7, ["1", "x", "y"]), "b": (8, [])}

# Criatura com * no meio -> so pula aquele (mas len(x) > i+1 filtra linha curta)
leitor = Leitor({"spawngrp.2da": "2DA V1.0\n\nA B\n0 1\ndifficulty 4 5\n1 *\n2 Z\n"})
assert grupos(leitor) == {"a": (4, ["1", "z"]), "b": (5, [])}

# Vazio apos splitlines[2:] -> ValueError no unpack
try:
    grupos(Leitor({"spawngrp.2da": "2DA V1.0\n"}))
    assert False, "esperava ValueError"
except ValueError:
    pass

# Linha difficulty so com um valor mas dois grupos -> IndexError no forca[i]
try:
    grupos(Leitor({"spawngrp.2da": "2DA V1.0\n\nA B\n0 1\ndifficulty 9\n"}))
    assert False, "esperava IndexError"
except IndexError:
    pass

print("CERTO")
