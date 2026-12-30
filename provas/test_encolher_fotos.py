"""encolher_fotos.py: encolhe sem mudar pixel, modo, nome nem data; pula a recente; foto quebrada fica como estava."""
import os, random, time
from PIL import Image
import encolher_fotos as e


def foto(p, modo="RGBA"):
    r = random.Random(1); i = Image.new(modo, (400, 300))
    i.putdata([tuple([x // 9, y // 7, (x * y) % 11 + r.randrange(2)] + [255 - (x > 390)] * (modo == "RGBA")) for y in range(300) for x in range(400)])
    i.save(p, compress_level=0); os.utime(p, (time.time() - 3600,) * 2); return i.tobytes()


def test_mesmo_pixel_modo_e_data(tmp_path):
    for m in ("RGBA", "RGB"):
        p = tmp_path / f"{m}.png"; d = foto(p, m); t = p.stat(); a, b, erro = e.encolhe(p)
        assert not erro and b < a * 0.95 and p.stat().st_size == b and p.stat().st_mtime_ns == t.st_mtime_ns
        with Image.open(p) as i:
            assert i.mode == m and i.tobytes() == d


def test_simular_nao_mexe_e_nao_deixa_sobra(tmp_path):
    p = tmp_path / "a.png"; foto(p); antes = p.read_bytes(); a, b, _ = e.encolhe(p, False)
    assert b < a and p.read_bytes() == antes and [x.name for x in tmp_path.iterdir()] == ["a.png"]


def test_quebrada_fica_e_recente_nao_entra(tmp_path):
    q = tmp_path / "q.png"; d = b"\x89PNG nada" * 30000; q.write_bytes(d); assert e.encolhe(q)[2] and q.read_bytes() == d
    r = tmp_path / "r.png"; foto(r); os.utime(r); v = tmp_path / "v.png"; foto(v)
    os.utime(q, (1, 1)); assert e.lista([tmp_path], 10) == sorted([q, v], key=lambda f: -f.stat().st_size)


def test_fora_fica_de_fora(tmp_path):
    for d in ("p310", "p3100"):
        (tmp_path / d).mkdir(); foto(tmp_path / d / "a.png")
    assert e.lista([tmp_path], 10, [tmp_path / "p310"]) == [tmp_path / "p3100/a.png"]
