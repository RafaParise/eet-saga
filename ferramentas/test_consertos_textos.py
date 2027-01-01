"""consertos_textos.tph com WeiDU de verdade num jogo de mentira: so o numero do texto muda, a diferenca some em cada feitico, e instalar de novo da no mesmo."""
import json
import shutil
import struct
import subprocess
from pathlib import Path

import pytest

import consertos_textos as c
from lojas_itens import Leitor

# a conta vale para a leva de que o conserto saiu, ou a seguinte; numa copia velha o arquivo e outro
COPIA = next((p for n in ("leva20", "leva19") if ((p := Path.home() / f"Jogos/_prova-{n}") / "chitin.key").exists()), Path("sem-copia"))
CASOS = json.loads(c.CASOS.read_text("utf-8"))


@pytest.mark.parametrize("v,certo", [({1: 60, 20: 60}, "1 turno"), ({n: 6 * n for n in range(1, 21)}, "1 rodada/nível"), ({n: 6 * (3 + n) for n in range(5, 21)}, "3 rodadas + 1 rodada/nível"),
                                     ({n: 6 * min(6 + n, 24) for n in range(7, 21)}, "6 rodadas + 1 rodada/nível (máximo de 24 rodadas)"), ({11: 60, 12: 90, 20: 90}, "1 turno; 15 rodadas a partir do nível 12"),
                                     ({1: float("inf")}, "Permanente"), ({1: 0}, "Instantânea"), ({1: 45}, "45 segundos")])
def test_prazo(v, certo):
    assert c.prazo(v) == certo


def test_toda_diferenca_tem_decisao():
    assert CASOS and all(x["destino"] in ("texto", "motivo") and len(x["por"]) > 15 for x in CASOS)
    assert {"spin974", "spin788"} <= {n for x in CASOS if x["destino"] == "texto" for n in x["feiticos"]}


@pytest.mark.skipif(not (COPIA / "chitin.key").exists(), reason="precisa do jogo")
def test_o_texto_passa_a_dizer_o_que_o_arquivo_faz(tmp_path):
    t, l = tmp_path, Leitor(COPIA)
    for d in ("override", "lang/pt_BR", "univo_eet/lib", "data"):
        (t / d).mkdir(parents=True)
    k = bytearray((COPIA / "chitin.key").read_bytes()[:24])
    struct.pack_into("<IIII", k, 8, 0, 0, 24, 24)
    (t / "chitin.key").write_bytes(k)
    shutil.copy(COPIA / "lang/pt_BR/dialog.tlk", t / "lang/pt_BR/dialog.tlk")
    (t / "lang/en_US").symlink_to("pt_BR")
    campos = {}
    for x in CASOS:
        if x["destino"] == "texto":
            campos.setdefault(x["feiticos"][0], set()).add(x["campo"])
    for n in campos:
        if (d := l.ler(n, "spl")):
            (t / f"override/{n}.spl").write_bytes(d)
    antes = {p.stem: p.read_bytes() for p in (t / "override").iterdir()}
    assert len(antes) > 0.9 * len(campos)
    shutil.copy(c.TPH, t / "univo_eet/lib")
    inc = "INCLUDE ~univo_eet/lib/consertos_textos.tph~\n"
    (t / "m.tp2").write_text("BACKUP ~univo_eet/backup~\nAUTHOR ~u~\nBEGIN ~a~\n" + inc + "BEGIN ~b~\n" + inc)
    (t / "WeiDU.log").touch()
    voltas = []
    for v in ("0", "1"):
        r = subprocess.run(["weidu", "m.tp2", "--force-install", v, "--game", ".", "--use-lang", "pt_BR", "--no-exit-pause", "--noautoupdate", "--skip-at-view"],
                           cwd=t, capture_output=True, text=True, stdin=subprocess.DEVNULL, timeout=300)
        assert r.returncode == 0 and "ERROR" not in r.stdout and "WARNING" not in r.stdout, r.stdout[-2500:]
        voltas.append({p.stem: p.read_bytes() for p in (t / "override").iterdir()})
    assert voltas[0] == voltas[1] and voltas[0].keys() == antes.keys()
    novo, ids, erros = Leitor(t), c.t.f.projeteis(l), []
    for n, a in antes.items():
        b = voltas[0][n]
        assert len(a) == len(b) and {i for i, (x, y) in enumerate(zip(a, b)) if x != y} <= set(range(0x50, 0x54)), n
        texto = novo.txt(struct.unpack_from("<i", b, 0x50)[0])
        resta = set(c.t.comparar(l, ids, n, texto) or {}) & campos[n]
        erros += [(n, resta)] if resta or "%uv" in texto else []
    assert not erros, erros
