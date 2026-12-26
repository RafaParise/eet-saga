"""combinacoes_de_mods.py sem jogo: a nossa ordem passa, e cada inversao reprova"""
import combinacoes_de_mods as c

BOA = ["EEFIXPACK", "EET", "C#ENDLESSBG1", "UB", "ARESTORATIONP", "BGGO", "IWD1_EET", "IWD2_EET", "LEUI-BG1EE", "IWDIFICATION", "SUBRACE", "CDTWEAKS", "STRATAGEMS", "HIDDENGAMEPLAYOPTIONS", "IWD_EET_END", "EET_END", "BP-BGT-WORLDMAP"]
LOG = '// Log\n~EET/EET.TP2~ #0 #0 // x\n~UB/SETUP-UB.TP2~ #9 #1 // y\n'


def test_ordem():
    assert c.ordem(LOG) == ["EET", "UB"] and c.pela_ordem(BOA) == []
    for a, b in {(a, b) for _p, a, b in c.ANTES}:
        x = [m for m in BOA if m != a]
        x.insert(x.index(b) + 1, a)
        assert any(f"{a} tem de vir antes de {b}" in r for r in c.pela_ordem(x)), (a, b)
    assert c.pela_ordem([*BOA, "EET_END"]) and c.pela_ordem([*BOA, "ICEWIND_END"])


def test_arquivos():
    def ler(n, t):
        return {"cre": b"DW#TG8", "bcs": b"UBRandomEncountersSunaDel L-SpawnedBogre", "menu": b"dw_difficulty_finetune"}[t]
    assert c.pelos_arquivos(ler, {"bgee.lua": b"x"}) == []
    assert len(c.pelos_arquivos(lambda n, t: b"DW#TG21", {"bgee.lua": b"DW_INSERT"})) == 6


def test_experiencia():
    f = lambda x: lambda _n, _t: b"\0" * 0x14 + x.to_bytes(4, "little")  # noqa: E731
    assert c.xp(f(175), f(1400), ["troll"]) == [("troll", 1400, 175)] and c.xp(f(5), f(5), ["a"]) == []
