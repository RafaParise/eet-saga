"""terminais.py: a aba entra na conversa certa, e a frente nova nunca abre no modo sem perguntas."""
import shlex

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
