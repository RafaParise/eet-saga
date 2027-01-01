"""provar_animais.py: cada lancamento e tirado antes do seguinte, e sem save ou sem bicho nao ha prova (01/01/2027)"""
import collections

import provar_animais as m


def test_tira_os_bichos_entre_os_lancamentos():
    f = [x for _, x in m.fases()]
    lanca = [n for n, x in enumerate(f) if "SPPR402" in x]
    assert len(lanca) == m.VEZES
    for a, b in zip(lanca, lanca[1:] + [len(f)]):
        assert "SaveGame" in f[a + 1] and sum("DestroySelf" in x for x in f[a + 1:b]) >= 7  # 14 niveis de caes de 2


def roda(monkeypatch, tmp_path, contas):
    saves = iter(contas)
    monkeypatch.setattr(m.i.pe, "do_bloco", lambda pasta, n: next(saves))
    monkeypatch.setattr(m, "contar", lambda s: collections.Counter({"dogwasu": s}))
    return m.main([str(tmp_path), str(tmp_path), "--partidas", "1", "--so-ler"])


def test_saidas(monkeypatch, tmp_path):
    assert roda(monkeypatch, tmp_path, [2, 3, 2, 3]) == 0
    assert roda(monkeypatch, tmp_path, [2, 3, 4, 3]) == 1
    assert roda(monkeypatch, tmp_path, [2, None, 3, 3]) == 2
    assert roda(monkeypatch, tmp_path, [2, 0, 3, 3]) == 2
