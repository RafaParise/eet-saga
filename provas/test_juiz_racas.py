"""P304: quem domina quem, a leitura dos efeitos e o conserto com o WeiDU de verdade numa copia das magias do jogo."""
import shutil
import struct
import subprocess
from pathlib import Path

import pytest

import juiz_racas as j

COPIA = Path.home() / "Jogos/_prova-poderes"


def test_domina_so_quem_nao_perde_em_nada():
    assert j.vence({"a": 1, "b": 1}, {"a": 1}) == ["b"]
    assert j.vence({"a": 1}, {"a": 1}) is None                      # igual nao domina
    assert j.vence({"a": 2}, {"a": 1, "b": 1}) is None              # perde em b
    assert j.vence({"a": 1}, {"a": 1, "pena": -1}) == ["pena"]      # nao ter a pena tambem e vantagem
    assert j.vence({"a": 2}, {"a": 1, "l": 5}, {"l"}) == ["a"]


def test_dentro_e_fora_da_raca():
    r = j.julgar({"x1": ("X", {"a": 1}), "x2": ("X", {"a": 2}), "y": ("Y", {"b": 1})})
    assert [(d, q, m) for d, q, _, m in r] == [("x1", "x2", True)]


def test_efeitos_e_limite_de_atributo():
    o, aj = {}, [0] * 6
    j.aplicar(o, aj, [(44, 1, 0, "", 0), (219, 5, 3, "", 4), (0, 5, 16, "", 0), (171, 0, 0, "P", 0), (171, 0, 0, "P", 0), (104, 90, 2, "", 0)])
    assert aj[0] == 1 and o == {"CA contra gigantes": 2, "CA natural": 5, "poder P": 2, "experiência": 90}
    with pytest.raises(ValueError):
        j.aplicar({}, aj, [(999, 0, 0, "", 0)])
    j.notas(o, [3] * 6, [18] * 6, aj, False)
    assert o["Força com 18"] == 19
    j.notas(o, [6] * 6, [18] * 6, aj, True)
    assert o["Força com 18"] == 18 and o["Força com 3"] == 6


@pytest.mark.skipif(not shutil.which("weidu") or not (COPIA / "chitin.key").exists(), reason="precisa do WeiDU e do jogo")
def test_o_conserto_deixa_zero_dominada_e_nao_soma_na_segunda_vez(tmp_path, monkeypatch):
    t, reais = tmp_path, {p.name.lower(): p for p in (COPIA / "override").iterdir()}
    for d in ("override", "lang/pt_BR", "m"):
        (t / d).mkdir(parents=True)
    (t / "chitin.key").write_bytes(b"KEY V1  " + struct.pack("<IIII", 0, 0, 24, 24))
    (t / "lang/pt_BR/dialog.tlk").write_bytes(b"TLK V1  \0\0" + struct.pack("<II", 1, 18 + 26) + b"\0" * 26)
    (t / "lang/en_US").symlink_to("pt_BR")
    for n in ("uvs_leve", "sr_hlgho", "uvs_mlua", "uvs_mbos"):
        shutil.copyfile(reais[n + ".spl"], t / f"override/{n}.spl")
    shutil.copyfile(Path(j.__file__).with_name("racas_sem_dominada.tph"), t / "m/a.tph")
    (t / "m.tp2").write_text("BACKUP ~m/backup~\nAUTHOR ~u~\nBEGIN ~a~\nINCLUDE ~m/a.tph~\n")
    (t / "WeiDU.log").touch()
    voltas = []
    for _ in range(2):
        # --force-install desfaz a volta anterior; tirar o registro faz a segunda rodar por cima da primeira
        (t / "WeiDU.log").write_text("")
        r = subprocess.run(["weidu", "m.tp2", "--force-install", "0", "--game", ".", "--use-lang", "pt_BR", "--no-exit-pause", "--noautoupdate", "--skip-at-view"], cwd=t, capture_output=True,
                           text=True, stdin=subprocess.DEVNULL, timeout=60)
        assert r.returncode == 0 and "ERROR" not in r.stdout, r.stdout[-2000:]
        voltas.append({p.stem: p.read_bytes() for p in (t / "override").glob("*.spl")})
    assert voltas[0] == voltas[1]
    import auditar_subracas as aud
    ef = {n: [e[:4] for e in aud.efeitos(b)] for n, b in voltas[0].items()}
    assert ef["uvs_leve"][0] == (6, 1, 0, "") and ef["sr_hlgho"][0] == (49, 1, 0, "") and ef["uvs_mlua"][0] == (171, 0, 0, "UVDLUZ") and ef["uvs_mbos"][0] == (176, 1, 0, "")
    assert len(ef["sr_hlgho"]) == 5 and len(ef["uvs_leve"]) == len(ef["uvs_mlua"]) == 2
    import medir_classes as mc
    Medidor = mc.Medidor

    def com_conserto(jogo):
        m = Medidor(jogo)
        ler = m.l.ler
        m.l.ler = lambda n, tipo: voltas[0].get(n.lower()) if tipo == "spl" and n.lower() in voltas[0] else ler(n, tipo)
        return m
    monkeypatch.setattr(mc, "Medidor", com_conserto)
    racas = j.ler_jogo(COPIA)
    assert len(racas) == 31 and [x[:2] for x in j.julgar(racas) if x[3]] == []
    assert [x[:2] for x in j.julgar(racas, j.SO_LADRAO) if x[3]] == []
