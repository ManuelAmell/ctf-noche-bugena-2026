import re
from pathlib import Path

base = Path(__file__).parent / "jugador" / "k01-notaria-siriri"

def load_envelope(path):
    text = path.read_text(encoding="utf-8")
    head, content = text.split("Contenido:", 1)
    size = int(re.search(r"Tamaño:\s*(\d+)", head).group(1))
    hexs = re.sub(r"[^0-9a-fA-F]", "", content).lower()
    return bytes.fromhex(hexs[: size * 2])

c1 = load_envelope(base / "sobre-1-aviso.txt")
c2 = load_envelope(base / "sobre-2-testamento.txt")
p1 = (base / "aviso-cartelera.txt").read_bytes()
keystream = bytes(a ^ b for a, b in zip(c1, p1))
p2 = bytes(a ^ b for a, b in zip(c2, keystream[: len(c2)]))
print(p2.decode("utf-8"))
