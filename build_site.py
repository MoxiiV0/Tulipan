from pathlib import Path
import shutil
import pygame
from PIL import Image
import tulip_bouquet as t

root = Path(__file__).resolve().parent
out = root / "site"
out.mkdir(exist_ok=True)
pygame.display.init()
pygame.font.init()
pygame.display.set_mode((1, 1), pygame.HIDDEN)
t.PETAL_COUNT = 0
p = t.Painter(t.WIDTH, t.HEIGHT)
assert (p.cell_w, p.cell_h) == (5, 9)

def image():
    return Image.frombytes("RGB", p.size, pygame.image.tobytes(p.canvas, "RGB"))

# Save only the background, dust and lettering for the browser compositor.
p.mask.fill((0, 0, 0))
_, material, bloom = p.scene.render()
p._draw_rays()
p._draw_dust(material)
image().save(out / "light.webp", lossless=True)
(out / "glyphs.bin").write_bytes(p.atlas.astype("uint8").tobytes())
pygame.quit()

# Share the original geometry, shading and character selection with WebAssembly.
source = (root / "tulip_bouquet.py").read_text(encoding="utf8")
core = source.split("def load_font(")[0].replace("import pygame\n", "")
core = core.replace("np.int64", "np.intp")  # np.bincount uses native 32-bit indices on WASM.
core = core.replace("PETAL_COUNT = 30", "PETAL_COUNT = 0")
core = core.replace("self.kind = np.array(self.kinds)", "self.parts.clear()\n        self.kind = np.array(self.kinds)")
tokens = source[source.index("        flat = [t for group"):source.index("        pixels = self.atlas")]
tokens = tokens.replace("def draw(self) -> pygame.Surface:", "def draw(self):")
(out / "render.py").write_text(core + """
class WebPainter:
    def __init__(self):
        self.scene = Scene(WIDTH, HEIGHT, 5, 9)
        chars = sorted(set("".join(t for group in TOKENS for t in group)))
        self.blank = chars.index(" ")
""" + tokens + """
        return np.dstack((color, char)).astype(np.uint8).tobytes()

artist = WebPainter()
flowers = artist.scene.bouquet
opened = flowers.open.copy()
def pose(amount):
    flowers.open = opened * amount
    return artist.draw()
""", encoding="utf8")
model = {}
exec((out / "render.py").read_text(encoding="utf8"), model)
(out / "start.bin").write_bytes(model["pose"](1))
for name in ("index.html", "worker.js", "recuerdo.webp"):
    shutil.copyfile(root / name, out / name)
for name in ("render.py", "light.webp", "start.bin", "glyphs.bin"):
    shutil.copyfile(out / name, root / name)
