import subprocess
import sys
from pathlib import Path

import pytest
import sem_caixa as s


def test_acha_o_nome_em_outra_caixa(tmp_path):
    (tmp_path / "OBBLADE.CHR").write_bytes(b"x")
    assert s.ler(tmp_path / "OBBLADE.chr") == b"x"
    with pytest.raises(FileNotFoundError):
        s.ler(tmp_path / "OUTRO.chr")
    p = tmp_path / "p.py"
    p.write_text("import sys\nfrom pathlib import Path\nprint(Path(sys.argv[1]).read_bytes(), __name__)\n")
    r = subprocess.run([sys.executable, str(Path(s.__file__)), str(p), str(tmp_path / "obblade.chr")], capture_output=True, text=True)
    assert r.stdout.split() == ["b'x'", "__main__"]
