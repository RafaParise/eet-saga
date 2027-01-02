"""python3 -m pytest -q test_foto_da_partida.py"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "entregas-eet"))
import foto_da_partida as f  # noqa: E402


def processo(proc, pid, nome, ambiente, copia):
    d = proc / str(pid)
    d.mkdir(parents=True)
    (d / "comm").write_text(nome + "\n")
    (d / "environ").write_bytes("\0".join(f"{k}={v}" for k, v in ambiente.items()).encode())
    (d / "cwd").symlink_to(f"/jogos/{copia}")


def test_so_o_jogo_escondido_entra_na_lista(tmp_path):
    fundo = {"GAMESCOPE_WAYLAND_DISPLAY": "gamescope-2", "DISPLAY": ":4", "XDG_RUNTIME_DIR": "/run/x", "SEGREDO": "nao"}
    processo(tmp_path, 30, f.JOGO, fundo, "_prova-a")
    processo(tmp_path, 4, f.JOGO, {"DISPLAY": ":0"}, "jogo-do-rafael")  # na tela de verdade
    processo(tmp_path, 5, "bash", fundo, "_prova-a")
    (tmp_path / "99").mkdir()  # processo que acabou no meio
    (tmp_path / "self").mkdir()
    assert f.partidas(tmp_path) == [(30, "_prova-a", {k: fundo[k] for k in f.PRECISA})]


def test_foto_inteira_cortada_e_programa_ausente(tmp_path):
    def grava(corpo):
        return lambda cmd, **k: Path(cmd[2]).write_bytes(corpo)
    assert f.fotografar(7, "a", {}, tmp_path, grava(b"tela" + b"\0\0\0\0IEND\xaeB`\x82"), 0) == tmp_path / "a-7.png"
    assert f.fotografar(7, "a", {}, tmp_path, grava(b"metade da tela"), 0) is None

    def falta(cmd, **k):
        raise FileNotFoundError(cmd[0])
    assert f.fotografar(7, "a", {}, tmp_path, falta, 0) is None
    assert not (tmp_path / "a-7.png").exists()  # a foto velha nao passa por nova


def test_sem_partida_sai_2(monkeypatch, capsys):
    monkeypatch.setattr(f, "partidas", lambda: [])
    assert f.main([]) == 2 and "nenhuma" in capsys.readouterr().out
