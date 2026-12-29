"""Dibuja los dos mapas de la portada con los datos publicados de cada proyecto.

Uso: python scripts/dibujar_mapas.py RUTA_MAPA_SOCIOECONOMICO RUTA_MAPA_ACCESO
"""
import gzip, json, math, sys
from pathlib import Path
import cairocffi as cairo, mapbox_vector_tile as mvt
from PIL import Image
from pmtiles.reader import MmapSource, Reader

SOCIO, ACCESO = map(Path, sys.argv[1:3])
SALIDA = Path(__file__).resolve().parent.parent / "sitio"
PLUM = ["#f4dacd", "#e6b9b4", "#d18f97", "#b3627c", "#8a3a60", "#561c45"]
AZUL = ["#9c3208", "#e8772e", "#fbc99a", "#5f9fe0", "#1f66b8"]

def merc(lon, lat):
    return (lon + 180) / 360, (1 - math.asinh(math.tan(math.radians(lat))) / math.pi) / 2

class Lienzo:
    def __init__(s, oeste, sur, este, norte, ancho):
        x0, y0 = merc(oeste, norte); x1, y1 = merc(este, sur)
        s.x0, s.y0, s.k = x0, y0, ancho / (x1 - x0)
        s.w, s.h = ancho, round((y1 - y0) * s.k)
        s.sup = cairo.ImageSurface(cairo.FORMAT_ARGB32, s.w, s.h); s.c = cairo.Context(s.sup)
    def poligono(s, anillos, color, borde=0.0):
        c = s.c
        for a in anillos:
            for i, (x, y) in enumerate(a):
                (c.line_to if i else c.move_to)((x - s.x0) * s.k, (y - s.y0) * s.k)
            c.close_path()
        c.set_fill_rule(cairo.FILL_RULE_EVEN_ODD)
        c.set_source_rgb(*(int(color[i:i+2], 16) / 255 for i in (1, 3, 5)))
        if borde:
            c.fill_preserve(); c.set_line_width(borde); c.set_source_rgb(1, 1, 1); c.stroke()
        else: c.fill()
    def guardar(s, nombre):
        im = Image.frombuffer("RGBA", (s.w, s.h), bytes(s.sup.get_data()), "raw", "BGRa", s.sup.get_stride(), 1)
        im.save(SALIDA / "img" / nombre, quality=74, method=6); print(nombre, im.size)

def anillos(g):
    return [a for p in ([g["coordinates"]] if g["type"] == "Polygon" else g["coordinates"]) for a in p]

# Iquique y Alto Hospicio: cuántos de los cuatro servicios quedan cerca
def acceso(caja, ancho, nombre, borde):
    l = Lienzo(*caja, ancho); gente = {}
    for f in json.loads((ACCESO / "sitio/datos/manzanas.geojson").read_text())["features"]:
        p = f["properties"]
        # tramos 0 a 2: dentro del estándar; 3 a 5: más lejos
        v = sum(0 <= p[k] <= 2 for k in ("st", "zt", "bt", "jt")) if p["p"] else None
        gente[p["c"], v] = gente.get((p["c"], v), 0) + (p["p"] or 0)
        l.poligono([[merc(*q[:2]) for q in a] for a in anillos(f["geometry"])], "#e2e2e2" if v is None else AZUL[v], borde)
    l.guardar(nombre)
    return gente

gente = acceso((-70.172, -20.335, -70.052, -20.182), 1100, "iquique.webp", .8)
acceso((-70.127, -20.316, -70.063, -20.281), 1800, "alto-hospicio.webp", 1.5)
for c in (1101, 1107):  # control: tiene que dar 53 % y 36 % con los cuatro
    t = sum(n for (k, v), n in gente.items() if k == c); print(c, [round(100 * gente.get((c, v), 0) / t, 1) for v in range(5)])

# Gran Santiago: índice NSE por manzana
capas = json.loads((SOCIO / "sitio/datos/r13/capas.json").read_text())
cortes = capas["capas"]["nse"]["cortes"]; print("cortes", cortes)
def color(v): return PLUM[sum(v >= c for c in cortes)] if v is not None and v >= 0 else "#e8e4e2"
def gran_santiago(caja, ancho, nombre):
    l = Lienzo(*caja, ancho)
    with open(SOCIO / "sitio/datos/r13/manzanas.pmtiles", "rb") as fh:
        r = Reader(MmapSource(fh)); z = r.header()["max_zoom"]; n = 2 ** z
        (ax, ay), (bx, by) = merc(caja[0], caja[3]), merc(caja[2], caja[1])
        for tx in range(int(ax * n), int(bx * n) + 1):
            for ty in range(int(ay * n), int(by * n) + 1):
                t = r.get(z, tx, ty)
                if not t: continue
                if t[:2] == b"\x1f\x8b": t = gzip.decompress(t)
                for capa in mvt.decode(t, default_options={"y_coord_down": True}).values():
                    e = capa["extent"]
                    for f in capa["features"]:
                        if "Polygon" not in f["geometry"]["type"]: continue
                        an = [[((tx + x / e) / n, (ty + y / e) / n) for x, y in a] for a in anillos(f["geometry"])]
                        l.poligono(an, color(f["properties"].get("nse")))
    l.guardar(nombre)

gran_santiago((-70.80, -33.645, -70.485, -33.325), 1100, "santiago.webp")
gran_santiago((-70.625, -33.517, -70.515, -33.457), 1800, "santiago-oriente.webp")

coms = json.loads((SOCIO / "sitio/datos/r13/comunas.geojson").read_text())["features"]
com = sorted(([f["properties"]["comuna"], f["properties"]["nse"]] for f in coms), key=lambda t: t[1])
print(len(com), com)
