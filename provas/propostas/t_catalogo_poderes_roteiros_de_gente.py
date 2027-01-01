from funcao import roteiros_de_gente

class MockL:
    def __init__(self, cre_files):
        self.cre_files = cre_files
    def nomes(self, tipo):
        return list(self.cre_files.keys()) if tipo == "cre" else []
    def ler(self, nome, tipo):
        return self.cre_files.get(nome, b"")

l_vazio = MockL({})
assert roteiros_de_gente(l_vazio) == set()

l_sem_cre = MockL({"outro.bcs": b"OUTRO"})
assert roteiros_de_gente(l_sem_cre) == set()

cre_valido = b"CRE V1.0" + b"\0" * (0x248 - 8)
cre_valido += b"SCRIPT01"
cre_valido += b"SCRIPT02"
cre_valido += b"SCRIPT03"
cre_valido += b"SCRIPT04"
cre_valido += b"SCRIPT05"
l_comum = MockL({"cre1.cre": cre_valido})
assert roteiros_de_gente(l_comum) == {"script01", "script02", "script03", "script04", "script05"}

cre_vazio_scripts = b"CRE V1.0" + b"\0" * (0x270 - 8)
l_sem_scripts = MockL({"cre1.cre": cre_vazio_scripts})
assert roteiros_de_gente(l_sem_scripts) == set()

cre_com_none = b"CRE V1.0" + b"\0" * (0x248 - 8)
cre_com_none += b"NONE\0\0\0\0"
cre_com_none += b"\0" * 8 * 4
l_com_none = MockL({"cre1.cre": cre_com_none})
assert roteiros_de_gente(l_com_none) == set()

cre_com_vazio = b"CRE V1.0" + b"\0" * (0x248 - 8)
cre_com_vazio += b"\0" * 8 * 5
l_com_vazio = MockL({"cre1.cre": cre_com_vazio})
assert roteiros_de_gente(l_com_vazio) == set()

cre_misto = b"CRE V1.0" + b"\0" * (0x248 - 8)
cre_misto += b"SCRIPT01"
cre_misto += b"NONE\0\0\0\0"
cre_misto += b"\0" * 8
cre_misto += b"SCRIPT02"
cre_misto += b"\0" * 8
l_misto = MockL({"cre1.cre": cre_misto})
assert roteiros_de_gente(l_misto) == {"script01", "script02"}

cre_header_curto = b"CRE V1.0"[:7]
l_header_curto = MockL({"cre1.cre": cre_header_curto})
assert roteiros_de_gente(l_header_curto) == set()

cre_header_exato = b"CRE V1.0"
l_header_exato = MockL({"cre1.cre": cre_header_exato + b"\0" * (0x270 - 8)})
assert roteiros_de_gente(l_header_exato) == set()

cre_header_longo = b"CRE V1.0X"
l_header_longo = MockL({"cre1.cre": cre_header_longo + b"\0" * (0x270 - 9)})
assert roteiros_de_gente(l_header_longo) == set()

cre_multi = b"CRE V1.0" + b"\0" * (0x248 - 8)
cre_multi += b"SCR1\0\0\0\0"
cre_multi += b"SCR2\0\0\0\0"
cre_multi += b"SCR3\0\0\0\0"
cre_multi += b"SCR4\0\0\0\0"
cre_multi += b"SCR5\0\0\0\0"
cre2 = b"CRE V1.0" + b"\0" * (0x248 - 8)
cre2 += b"SCR6\0\0\0\0"
cre2 += b"SCR7\0\0\0\0"
cre2 += b"\0" * 8 * 3
l_multi = MockL({"cre1.cre": cre_multi, "cre2.cre": cre2})
assert roteiros_de_gente(l_multi) == {"scr1", "scr2", "scr3", "scr4", "scr5", "scr6", "scr7"}

cre_offset_inicio = b"CRE V1.0" + b"\0" * (0x248 - 8)
cre_offset_inicio += b"SCRIPT01"
cre_offset_inicio += b"\0" * 8 * 4
l_offset_inicio = MockL({"cre1.cre": cre_offset_inicio})
assert roteiros_de_gente(l_offset_inicio) == {"script01"}

cre_offset_fim = b"CRE V1.0" + b"\0" * (0x248 - 8)
cre_offset_fim += b"\0" * 8 * 4
cre_offset_fim += b"SCRIPT05"
l_offset_fim = MockL({"cre1.cre": cre_offset_fim})
assert roteiros_de_gente(l_offset_fim) == {"script05"}

print("CERTO")
