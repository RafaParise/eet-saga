"""terminais.py: a aba entra na conversa certa, e a frente nova nunca abre no modo sem perguntas."""
import shlex
import subprocess
import sys
import time
from pathlib import Path

import terminais as t

PC = {"maquina": None, "tmux": ["tmux", "-S", "/x/a b.sock"], "sessao": "conversa", "pasta": "/p/EET", "titulo": "uma; duas"}
NB = {"maquina": "notebook", "tmux": ["tmux"], "sessao": "eet", "pasta": "/p/eet", "titulo": ""}


def test_liga():
    assert shlex.split(t.liga(PC)) == ["env", "-u", "TMUX", "tmux", "-S", "/x/a b.sock", "attach", "-t", "conversa"]
    assert shlex.split(t.liga(NB)) == ["ssh", "-t", "notebook", "tmux attach -t eet"]


def test_abas_uma_por_frente_sem_quebrar_o_separador(tmp_path):
    linhas = t.abas([PC, NB], tmp_path).splitlines()
    assert len(linhas) == 2 and all(x.count(";;") == 1 and x.startswith("title: ") and "'" not in x for x in linhas) and "uma  duas" in linhas[0]
    assert t.liga(NB) in (tmp_path / "aba-1.sh").read_text()


def test_frente_nova_nunca_sem_perguntas():
    for m in (None, "notebook"):
        z = shlex.join(t.cria("itens", "/p", "faca 'isto'", m))
        assert "dangerously" not in z and "itens" in z
    assert "--permission-mode auto" in shlex.join(t.cria("itens", "/p", "x", None))


def test_estado_e_resumo():
    rodape = "\n❯ \n  ■ UNIVO │ ctx 7%\n  ⏵⏵ auto mode on (shift+tab to cycle)"
    assert t.estado("● Lendo itens" + rodape + " · esc to interrupt") == "trabalhando"
    assert t.estado("● Fim" + rodape) == "parada"
    assert t.estado(" Trust this folder?\n ❯ No, exit\n enter to confirm · esc to cancel") == "ESPERA VOCE"
    assert t.resumo("● Lendo itens\n✶ Pensando… (3m · 13k tokens)" + rodape) == "● Lendo itens"


def test_a_aba_da_frente_e_o_painel():
    assert t.PAINEL[-1] == "painel" and "-e" in t.PAINEL


def test_painel_entra_e_o_f10_volta(tmp_path):
    """num tmux de brinquedo (31/12: provado nas conversas vivas, o F10 falhou e o numero seguinte caiu na telemetria)"""
    conv, tela = str(tmp_path / "x.sock"), str(tmp_path / "tela")
    tm = lambda s, *a: subprocess.run(["tmux", "-S", s, *a], capture_output=True, text=True).stdout

    def espera(texto):
        for _ in range(60):
            if texto in tm(tela, "capture-pane", "-p"):
                return True
            time.sleep(0.1)
        return False
    prog = f"import sys; sys.path.insert(0, {str(Path(t.__file__).parent)!r}); import terminais as t; from pathlib import Path; t.CASA = Path({str(tmp_path)!r}); t.FORA = {{}}; t.painel()"
    try:
        tm(conv, "-f", "/dev/null", "new-session", "-d", "-s", "conversa", "-x", "100", "-y", "20", "bash -c 'echo DENTRO DA CONVERSA; exec cat'")
        tm(tela, "-f", "/dev/null", "new-session", "-d", "-x", "100", "-y", "20", shlex.join([sys.executable, "-c", prog]))
        assert espera("FRENTES")
        tm(tela, "send-keys", "1", "Enter")
        for _ in range(40):
            if tm(conv, "list-clients"):
                break
            time.sleep(0.1)
        assert tm(conv, "list-clients")
        time.sleep(0.3)
        tm(tela, "send-keys", "F10")
        assert espera("FRENTES") and not tm(conv, "list-clients")
    finally:
        tm(tela, "kill-server")
        tm(conv, "kill-server")
