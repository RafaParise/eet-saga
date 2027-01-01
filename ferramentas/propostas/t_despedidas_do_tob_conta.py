from funcao import conta

# true/false
assert conta("True", "", 0, "") is True
assert conta("FALSE", "", 0, "") is False

# areacheck
assert conta("AreaCheck", "AR2600", 0, "ar2600") is True
assert conta("areacheck", "ar2600", 0, "AR2600") is True
assert conta("areacheck", "AR2601", 0, "ar2600") is False
assert conta("areacheck", "", 0, "ar2600") is False

# global (chapter, global) -> capitulo
assert conta("Global", "chapter,global,5", 5, "") is True
assert conta("Global", "chapter,global,4", 5, "") is False
assert conta("Global", "chapter,global,6", 5, "") is False

# global (sabidos) -> valor exato, um a menos, um a mais
assert conta("Global", "party_in_icewind_dale,global,0", 0, "") is True
assert conta("Global", "party_in_icewind_dale,global,-1", 0, "") is False
assert conta("Global", "party_in_icewind_dale,global,1", 0, "") is False

# globalgt (sabidos) -> maior que
assert conta("GlobalGT", "kickedout,locals,0", 0, "") is False  # 0 > 0 é False
assert conta("GlobalGT", "kickedout,locals,-1", 0, "") is True   # 0 > -1 é True
assert conta("GlobalGT", "kickedout,locals,1", 0, "") is False  # 0 > 1 é False

# globallt (sabidos) -> menor que
assert conta("GlobalLT", "bd_joined,locals,2", 0, "") is True   # 1 < 2 é True
assert conta("GlobalLT", "bd_joined,locals,1", 0, "") is False  # 1 < 1 é False
assert conta("GlobalLT", "bd_joined,locals,0", 0, "") is False  # 1 < 0 é False

# sabidos retorna None -> None
assert conta("Global", "nao_existe,global,0", 0, "") is None
assert conta("GlobalGT", "nao_existe,locals,0", 0, "") is None
assert conta("GlobalLT", "nao_existe,locals,0", 0, "") is None

# args vazio ou errado -> None
assert conta("Global", "", 0, "") is None
assert conta("Global", "a,b", 0, "") is None
assert conta("Global", "a,b,c,d", 0, "") is None
assert conta("Outro", "a,b,c", 0, "") is None

# ValueError no int(p[2], 0) -> propaga
try:
    conta("Global", "chapter,global,nao_numero", 0, "")
    assert False, "deveria ter levantado ValueError"
except ValueError:
    pass

print("CERTO")
