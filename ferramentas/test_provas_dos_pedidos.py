"""testes do provas_dos_pedidos.py"""
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import provas_dos_pedidos as q  # noqa: E402

EXTRA = json.loads(q.EXTRA.read_text(encoding="utf-8"))


def test_todo_aberto_tem_prova_ou_motivo():
    ab = [p for p in json.loads((q.RAIZ / "memoria/PEDIDOS.json").read_text())["itens"] if p["estado"] not in ("pronto", "fora")]
    assert q.buracos(ab, q.ligacoes(), EXTRA) == []


def test_o_buraco_aparece():
    assert q.buracos([{"id": "P1"}, {"id": "P2"}, {"id": "P3"}], {"P1": ["a"]}, {"P2": {"foto": "x"}}) == ["P3"]


def test_provas_escritas_existem():
    fin = (q.RAIZ / "ferramentas/provar_final.sh").read_text(encoding="utf-8")
    for p, x in EXTRA.items():
        for n in x.get("provas", []):
            pre, _, nome = n.rpartition(":")
            assert nome in q.BATERIAS[pre][0] if pre else q.re.search(rf"(?<![\w-]){nome}(?![\w-])", fin), (p, n)


def test_do_final_le_o_comentario(tmp_path):
    (tmp_path / "medir.py").write_text('"""medir.py - P77: x"""')
    r = q.do_final('    a|b) rj "$n" python3 x ;;  # P5 e P6\n  r leitura python3 $F/medir.py "$JOGO" &', (tmp_path,))
    assert r == {"P5": ["a", "b"], "P6": ["a", "b"], "P77": ["leitura"]}
