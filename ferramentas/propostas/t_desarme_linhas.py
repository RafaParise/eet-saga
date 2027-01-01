from funcao import linhas


class Loader:
    def __init__(self, spl_data=b""):
        self.spl_data = spl_data

    def ler(self, nome, ext):
        if ext == "spl":
            return self.spl_data
        return b""


# Caso comum: uma arma mecânica válida (area e nome saem em minúsculas pela função)
l = Loader()
armas = [{"area": "AR0100", "nome": "armadilha1", "classe": "mecanica", "desarmar": 50, "magias": []}]
assert linhas(l, armas) == (["ar0100\tarmadilha1\tm\t1"], [])

# Lista vazia
assert linhas(l, []) == ([], [])

# Arma mágica: tipo "g", nível vem da magia
# NIVEL = (1, 1, 3, 5, 7, 9, 12, 14, 16, 18)
# valor 0 no offset 0x34 -> índice 0 -> nível 1
spl_nivel1 = b"\x00" * 0x34 + (0).to_bytes(4, "little") + b"\x00" * 100
l1 = Loader(spl_nivel1)
armas_mag = [{"area": "AR0100", "nome": "magica1", "classe": "magica", "desarmar": 50, "magias": ["spwi101"]}]
assert linhas(l1, armas_mag) == (["ar0100\tmagica1\tg\t1"], [])

# Mágica com nível 3 (valor 2 no offset 0x34 -> índice 2 -> nível 3)
spl_nivel3 = b"\x00" * 0x34 + (2).to_bytes(4, "little") + b"\x00" * 100
l3 = Loader(spl_nivel3)
armas_mag3 = [{"area": "AR0100", "nome": "magica3", "classe": "magica", "desarmar": 50, "magias": ["spwi201"]}]
assert linhas(l3, armas_mag3) == (["ar0100\tmagica3\tg\t3"], [])

# Mágica com nível 18 (valor 9 no offset 0x34 -> índice 9 -> nível 18)
spl_nivel18 = b"\x00" * 0x34 + (9).to_bytes(4, "little") + b"\x00" * 100
l18 = Loader(spl_nivel18)
armas_mag18 = [{"area": "AR0100", "nome": "magica18", "classe": "magica", "desarmar": 50, "magias": ["spwi901"]}]
assert linhas(l18, armas_mag18) == (["ar0100\tmagica18\tg\t18"], [])

# desarmar >= 100 -> tipo None -> ignorado (continue)
armas_skip = [{"area": "AR0100", "nome": "skip", "classe": "mecanica", "desarmar": 100, "magias": []}]
assert linhas(l, armas_skip) == ([], [])

# Múltiplos tipos para mesma (area, nome) -> vai para fora
armas_duplo = [
    {"area": "AR0100", "nome": "duplo", "classe": "mecanica", "desarmar": 50, "magias": []},
    {"area": "AR0100", "nome": "duplo", "classe": "magica", "desarmar": 50, "magias": ["spwi101"]},
]
assert linhas(l1, armas_duplo) == ([], [("ar0100", "duplo")])

# nome vazio -> vai para fora
armas_nome_vazio = [{"area": "AR0100", "nome": "", "classe": "mecanica", "desarmar": 50, "magias": []}]
assert linhas(l, armas_nome_vazio) == ([], [("ar0100", "")])

# nome com tab -> vai para fora
armas_tab = [{"area": "AR0100", "nome": "com\ttab", "classe": "mecanica", "desarmar": 50, "magias": []}]
assert linhas(l, armas_tab) == ([], [("ar0100", "com\ttab")])

# nome com 32 chars -> OK (limite não é > 32)
nome_32 = "a" * 32
armas_32 = [{"area": "AR0100", "nome": nome_32, "classe": "mecanica", "desarmar": 50, "magias": []}]
assert linhas(l, armas_32) == ([f"ar0100\t{nome_32}\tm\t1"], [])

# nome com 33 chars -> vai para fora (len > 32)
nome_33 = "a" * 33
armas_33 = [{"area": "AR0100", "nome": nome_33, "classe": "mecanica", "desarmar": 50, "magias": []}]
assert linhas(l, armas_33) == ([], [("ar0100", nome_33)])

# Múltiplas armas mesma area/nome, mesmo tipo -> combina, pega max nível
spl_max = b"\x00" * 0x34 + (9).to_bytes(4, "little") + b"\x00" * 100
lmax = Loader(spl_max)
armas_multi = [
    {"area": "AR0100", "nome": "multi", "classe": "magica", "desarmar": 50, "magias": ["spwi101", "spwi901"]},
]
assert linhas(lmax, armas_multi) == (["ar0100\tmulti\tg\t18"], [])

# Area e nome em maiúsculas -> normalizados para minúsculas na chave e na saída
armas_case = [{"area": "AR0100", "nome": "NOME", "classe": "mecanica", "desarmar": 50, "magias": []}]
assert linhas(l, armas_case) == (["ar0100\tnome\tm\t1"], [])

print("CERTO")
