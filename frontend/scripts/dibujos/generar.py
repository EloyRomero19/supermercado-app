"""Genera los dibujos de productos (frontend/public/dibujos/*.svg).

Uso (desde frontend/): python3 -I scripts/dibujos/generar.py

Todos comparten el mismo estilo, que vive aquí y no en cada archivo: ilustración PINTADA, como la de
un libro de cocina, no una pegatina ni un icono.
  - lienzo de 64x64 y SIN contorno negro: cada forma se define por su color, con un borde fino del
    mismo tono más oscuro (edge);
  - luz de arriba a la izquierda: cada forma rellena lleva un degradado de su color (más claro
    hacia la luz, más oscuro al otro lado; radial en lo redondo, lineal en lo plano). Lo pone
    _shape, sin dibujarlo a mano. El brillo es una mancha blanca semitransparente;
  - un grano de papel muy suave encima de todo y una sombra de apoyo debajo del producto;
  - las texturas (agujeros del queso, grasa de la carne, picado…) van recortadas dentro de su
    forma con inside(), y el borde se repasa encima.
Los envases (botellas, botes, latas, bolsas, bricks…) salen de plantillas con parámetros: así un
"bote de miel" y un "bote de aceitunas" son claramente de la misma familia.

Qué dibujo le toca a cada producto lo decide frontend/src/products/drawings.ts.
"""
from pathlib import Path
import random
import re

INK = "#4a3c35"  # detalles a trazo (rabos, cordeles, ojos): un marrón muy oscuro, no negro
OUT = Path(__file__).resolve().parents[2] / "public" / "dibujos"

RED, RED_D, ORANGE, YELLOW = "#e04f3c", "#b53a2c", "#f2994a", "#f6cf4b"
GREEN, GREEN_D, GREEN_L = "#6dae4f", "#3e7d3a", "#b5d76b"
BROWN, BROWN_D, BREAD, CRUST = "#a46a3e", "#6e4428", "#e8b56a", "#c88743"
CREAM, WHITE, PINK, PINK_L = "#f7ecd4", "#ffffff", "#ee9a92", "#f6c9c0"
MEAT, FAT, SALMON, PURPLE = "#c9463d", "#f7e3da", "#f49a72", "#6c3a6f"
FISH, FISH_B, BLUE, BLUE_L = "#a9bccb", "#6f93b8", "#5e93d6", "#bfddf5"
GLASS, SILVER, GREY, BLACK = "#e3f1f6", "#d8dde2", "#c9c4c8", "#3a3438"
CHOC, CARAMEL, LILAC, PINK_P = "#7a4a2e", "#c77b2e", "#c9a7e0", "#f2b7c4"


_ids = [0]


def _next_id(prefix):
    _ids[0] += 1
    return f"{prefix}{_ids[0]}"


def _rgb(color):
    h = color.lstrip("#")
    return [int(h[i:i + 2], 16) for i in (0, 2, 4)]


def _light(color):
    return 0.3 * _rgb(color)[0] / 255 + 0.59 * _rgb(color)[1] / 255 + 0.11 * _rgb(color)[2] / 255 > 0.85


def _scale(color, k, warm=True):
    red, green, blue = _rgb(color)
    return "#%02x%02x%02x" % (min(255, int(red * k)), min(255, int(green * k * (0.97 if warm else 1))), min(255, int(blue * k * (0.92 if warm else 1))))


def shade(color):
    """El color en sombra: más oscuro y un poco más cálido (los claros, menos, o se ensucian)."""
    return _scale(color, 0.9 if _light(color) else 0.76)


def lit(color):
    """El color donde le da la luz: hacia el blanco."""
    red, green, blue = _rgb(color)
    return "#%02x%02x%02x" % tuple(int(v + (255 - v) * 0.35) for v in (red, green, blue))


def bounce(color):
    """Luz rebotada en el borde en sombra: la sombra, un poco aclarada."""
    red, green, blue = _rgb(shade(color))
    return "#%02x%02x%02x" % tuple(int(v + (255 - v) * 0.12) for v in (red, green, blue))


def blush(cx, cy, rx, ry, color, opacity=0.7):
    """Una mancha de color que se funde (el rubor del melocotón, la sombra de un lado, un toque verde
    cerca del rabo). Se usa dentro de inside() para que no se salga de la forma."""
    key = _next_id("b")
    return (f'<defs><radialGradient id="{key}"><stop offset="0" stop-color="{color}" stop-opacity="{opacity}"/>'
            f'<stop offset="1" stop-color="{color}" stop-opacity="0"/></radialGradient></defs>'
            f'<ellipse cx="{cx}" cy="{cy}" rx="{rx}" ry="{ry}" fill="url(#{key})" stroke="none"/>')


def speckle(x0, y0, x1, y1, seed, color, n, rmin=0.4, rmax=0.9, opacity=1):
    """Puntitos al azar con semilla fija (los poros de la naranja, las motas de la pera, la tierra
    de la patata). Dentro de inside() para recortarlos a la forma."""
    rnd = random.Random(seed)
    op = f' fill-opacity="{opacity}"' if opacity < 1 else ""
    return "".join(f'<circle cx="{rnd.uniform(x0, x1):.1f}" cy="{rnd.uniform(y0, y1):.1f}" r="{rnd.uniform(rmin, rmax):.2f}" fill="{color}"{op} stroke="none"/>'
                   for _ in range(n))


def soft(d, color, width=1.6, opacity=0.5):
    """Un trazo difuminado (surcos, gajos, nervios por debajo de la piel)."""
    return f'<path d="{d}" fill="none" stroke="{color}" stroke-width="{width}" stroke-opacity="{opacity}" filter="url(#suave)"/>'


def edge(color):
    """El borde de una forma: su mismo color, bastante más oscuro (en vez de un contorno negro)."""
    return _scale(color, 0.74 if _light(color) else 0.55)


def _shape(tag, attrs, fill, extra, size=0):
    """Una forma rellena. Con color: degradado de luz (radial en lo redondo, lineal en lo plano) y
    borde de su mismo tono, más oscuro. 'stroke="none"': una mancha de color sin borde (la pulpa del
    kiwi, un agujero). fill="none": un trazo suelto (asas, cordeles), del color de los detalles."""
    has_stroke = re.search(r'(^|\s)stroke="', extra)
    if fill == "none":
        return f'<{tag} {attrs} fill="none" {"" if has_stroke else f"stroke={chr(34)}{INK}{chr(34)}"} {extra}/>'
    if not fill.startswith("#") or 'stroke="none"' in extra or "opacity" in extra:
        return f'<{tag} {attrs} fill="{fill}" {extra}/>'
    stroke = "" if has_stroke else f'stroke="{edge(fill)}" stroke-opacity=".85"'
    width = "" if "stroke-width" in extra else f'stroke-width="{1.3 if size >= 9 else 0.9}"'
    if size < 9:
        return f'<{tag} {attrs} fill="{fill}" {stroke} {width} {extra}/>'
    key = _next_id("g")
    if tag == "rect":
        grad = (f'<linearGradient id="{key}" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="{lit(fill)}"/>'
                f'<stop offset=".4" stop-color="{fill}"/><stop offset=".88" stop-color="{shade(fill)}"/>'
                f'<stop offset="1" stop-color="{bounce(fill)}"/></linearGradient>')
    else:
        # El último tramo, algo más claro que la sombra: la luz que rebota en la mesa y vuelve al
        # borde. Es lo que hace que algo parezca redondo de verdad y no un círculo con degradado.
        grad = (f'<radialGradient id="{key}" cx=".38" cy=".32" r=".8"><stop offset="0" stop-color="{lit(fill)}"/>'
                f'<stop offset=".45" stop-color="{fill}"/><stop offset=".84" stop-color="{shade(fill)}"/>'
                f'<stop offset="1" stop-color="{bounce(fill)}"/></radialGradient>')
    return f'<defs>{grad}</defs><{tag} {attrs} fill="url(#{key})" {stroke} {width} {extra}/>'


def _path_size(d):
    """Lo que mide una forma por su lado más corto (para decidir si lleva degradado)."""
    nums = [float(n) for n in re.findall(r"-?\d+\.?\d*", d)]
    xs, ys = nums[0::2], nums[1::2]
    return min(max(xs) - min(xs), max(ys) - min(ys)) if xs and ys else 0


def inside(d, content):
    """Texturas recortadas dentro de una forma (de un trazado): no se salen del contorno."""
    key = _next_id("q")
    return f'<clipPath id="{key}"><path d="{d}"/></clipPath><g clip-path="url(#{key})">{content}</g>'


def outline(d, fill=None):
    """El borde de una forma, repasado encima de su textura (del tono de su relleno)."""
    return f'<path d="{d}" fill="none" stroke="{edge(fill) if fill else INK}" stroke-width="1.6"/>'


def ell(cx, cy, rx, ry):
    """Una elipse como trazado (para recortar texturas dentro de ella)."""
    return f"M{cx - rx} {cy} C{cx - rx} {cy - ry * 1.33} {cx + rx} {cy - ry * 1.33} {cx + rx} {cy} C{cx + rx} {cy + ry * 1.33} {cx - rx} {cy + ry * 1.33} {cx - rx} {cy}Z"


def blob(d, fill, texture=""):
    """Forma con volumen + textura dentro + contorno repasado."""
    return p(d, fill) + (inside(d, texture) + outline(d, fill) if texture else "")


# --- primitivas ---------------------------------------------------------------------------------
def c(cx, cy, r, fill, extra=""):
    return _shape("circle", f'cx="{cx}" cy="{cy}" r="{r}"', fill, extra, 2 * r)


def e(cx, cy, rx, ry, fill, rot=None, extra=""):
    t = f' transform="rotate({rot} {cx} {cy})"' if rot else ""
    return _shape("ellipse", f'cx="{cx}" cy="{cy}" rx="{rx}" ry="{ry}"{t}', fill, extra, 2 * min(rx, ry))


def r(x, y, w, h, rx, fill, extra=""):
    return _shape("rect", f'x="{x}" y="{y}" width="{w}" height="{h}" rx="{rx}"', fill, extra, min(w, h))


def p(d, fill="none", extra=""):
    return _shape("path", f'd="{d}"', fill, extra, _path_size(d))


def line(d, width=1.8, color=INK):
    """Detalles (vetas, rayas, costuras): más finos y suaves que el contorno."""
    # Los detalles del color de trazo por defecto, algo transparentes: toman el tono de lo que tienen debajo
    soft = ' stroke-opacity=".7"' if color == INK else ""
    return f'<path d="{d}" fill="none" stroke="{color}" stroke-width="{width}"{soft}/>'


def dots(points, fill, rad=1.4):
    """Puntitos de color (pepitas, poros, motas)."""
    return "".join(f'<circle cx="{x}" cy="{y}" r="{rad}" fill="{fill}" stroke="none"/>' for x, y in points)


def hl(d):
    """El brillo: una mancha blanca difuminada (un reflejo, no una pegatina)."""
    return f'<path d="{d}" fill="#ffffff" fill-opacity=".55" stroke="none" filter="url(#suave)"/>'


def hl_e(cx, cy, rx, ry, rot=-25):
    return f'<ellipse cx="{cx}" cy="{cy}" rx="{rx}" ry="{ry}" fill="#ffffff" fill-opacity=".55" stroke="none" filter="url(#suave)" transform="rotate({rot} {cx} {cy})"/>'


def leaf(x, y, rot=0, fill=GREEN, size=1.0):
    s = size
    return f'<path d="M0 0 C{4*s} {-6*s} {12*s} {-6*s} {14*s} {-3*s} C{10*s} {1*s} {4*s} {2*s} 0 0Z" fill="{fill}" stroke="{edge(fill)}" stroke-width="1.2" transform="translate({x} {y}) rotate({rot})"/>'


# --- plantillas de envases ----------------------------------------------------------------------
# Lo que hace que un envase parezca de verdad: el tapón con estrías, el texto impreso de la etiqueta
# (líneas, sin letras: nada de marcas), el borde de la lata, las arrugas de la bolsa y los reflejos.
def printed(x, y, w, ink="#3a302b"):
    """Texto impreso de una etiqueta, sugerido: una línea gruesa (el nombre) y dos finas debajo."""
    return (f'<path d="M{x} {y} L{x + w * 0.62:.1f} {y}" stroke="{ink}" stroke-width="1.5" stroke-opacity=".55" fill="none"/>'
            f'<path d="M{x} {y + 2.6} L{x + w * 0.85:.1f} {y + 2.6} M{x} {y + 4.6} L{x + w * 0.5:.1f} {y + 4.6}" '
            f'stroke="{ink}" stroke-width=".7" stroke-opacity=".35" fill="none"/>')


def ridges(x, y, w, h, color="#000000", step=1.6):
    """Estrías de un tapón de rosca."""
    xs = [x + 1 + i * step for i in range(int((w - 1.5) / step))]
    return "".join(f'<path d="M{xx:.1f} {y + 1} L{xx:.1f} {y + h - 1}" stroke="{color}" stroke-width=".6" stroke-opacity=".25"/>' for xx in xs)


def shine(x, y0, y1):
    """El reflejo largo de un envase brillante (cristal, plástico, lata), difuminado."""
    return f'<path d="M{x} {y0} L{x + 1.4} {y0} L{x + 1.4} {y1} L{x} {y1}Z" fill="#ffffff" fill-opacity=".45" stroke="none" filter="url(#suave)"/>'


def crinkles(x0, x1, y):
    """Arrugas del cierre de una bolsa."""
    return "".join(soft(f"M{x} {y} L{x + 1} {y + 6}", "#000000", 0.8, 0.18) for x in range(int(x0), int(x1), 4))


def bottle(body, cap, label, mark=""):
    """Botella de cuello medio (aceite, vinagre, zumo de cristal…)."""
    return (r(25, 4, 14, 7, 2, cap) + ridges(25, 4, 14, 7)
            + p("M26 11 L38 11 L38 16 C38 20 46 23 46 31 L46 55 C46 57 44 58 42 58 L22 58 C20 58 18 57 18 55 L18 31 C18 23 26 20 26 16Z", body)
            + r(18, 34, 28, 15, 0, label) + mark + printed(21, 43.5, 22) + hl("M22 30 C22 26 25 24 27 23 L27 52 L22 52Z") + shine(42, 32, 54))


def wine(body, label, cap):
    """Botella alta de cuello largo (vino, cava, cerveza)."""
    return (r(28, 3, 8, 8, 1.5, cap)
            + p("M28 11 L36 11 L36 22 C36 25 44 27 44 34 L44 56 C44 57.5 43 58 41.5 58 L22.5 58 C21 58 20 57.5 20 56 L20 34 C20 27 28 25 28 22Z", body)
            + r(20, 38, 24, 13, 0, label) + printed(23, 43, 18) + hl("M23.5 33 C23.5 30 25.5 29 27 28 L27 54 L23.5 54Z") + shine(40, 34, 55))


def beer(body, label):
    return (r(28, 5, 8, 5, 1.5, "#e3c15a") + ridges(28, 5, 8, 5, step=1.2)
            + p("M28.5 10 L35.5 10 L35.5 22 C35.5 26 42 28 42 35 L42 56 C42 57.5 41 58 39.5 58 L24.5 58 C23 58 22 57.5 22 56 L22 35 C22 28 28.5 26 28.5 22Z", body)
            + r(22, 38, 20, 12, 0, label) + printed(25, 42.5, 14) + hl("M25 34 C25 31 26.5 30 28 29 L28 54 L25 54Z") + shine(38.5, 36, 55))


def water(body, cap, bubbles=False):
    b = (r(26, 4, 12, 6, 2, cap) + ridges(26, 4, 12, 6)
         + p("M27 10 L37 10 L37 14 C42 16 46 20 46 26 L46 55 C46 57 44 58 42 58 L22 58 C20 58 18 57 18 55 L18 26 C18 20 22 16 27 14Z", body)
         + line("M18 32 L46 32 M18 46 L46 46", 1.6) + r(18, 34, 28, 10, 0, BLUE) + printed(21, 37.5, 20, "#ffffff")
         + soft("M19 50 L45 50 M19 53 L45 53", "#5e93d6", 0.8, 0.4))
    if bubbles:
        b += c(26, 52, 1.6, WHITE, 'stroke-width="1.2"') + c(33, 50, 1.2, WHITE, 'stroke-width="1.2"') + c(39, 53, 1.8, WHITE, 'stroke-width="1.2"') + c(30, 28, 1.4, WHITE, 'stroke-width="1.2"') + c(38, 25, 1.8, WHITE, 'stroke-width="1.2"')
    return b + hl("M21.5 27 C21.5 22 24 19 27 18 L27 30 L21.5 30Z") + shine(42.5, 26, 54)


def brick(label, mark=""):
    """Brick con tejadillo (leche, zumo, caldo, bebidas vegetales)."""
    return (p("M38 22 L46 17 L46 52 L38 57Z", "#e4dee3")
            + p("M28 12 L36 7 L46 17 L38 22Z", "#ece7eb")
            + p("M18 22 L28 12 L38 22Z", WHITE)
            + r(18, 22, 20, 35, 0, WHITE)
            + line("M28 12 L36 7", 2.2, "#d8d2d6")
            + r(18, 31, 20, 17, 0, label) + mark + printed(20.5, 50.5, 15) + hl("M20.5 24 L23.5 24 L23.5 54 L20.5 54Z"))


def jar(content, lid, mark="", label=None):
    b = r(12, 11, 40, 9, 3, lid) + ridges(12, 11, 40, 9) + r(14, 20, 36, 37, 7, GLASS) + r(17, 27, 30, 27, 5, content, 'stroke="none"')
    if label:
        b += r(14, 32, 36, 13, 0, label) + printed(17, 40, 30)
    return b + mark + hl("M18 23 L22 23 L22 50 L18 50Z") + shine(45, 24, 52) + line("M16 21.5 L48 21.5", 0.9, "#ffffff")


def small_jar(content, lid):
    """Bote de especias."""
    return (r(21, 12, 22, 9, 2.5, lid) + ridges(21, 12, 22, 9) + r(22, 21, 20, 34, 4, GLASS) + r(24, 30, 16, 23, 3, content, 'stroke="none"')
            + r(22, 32, 20, 10, 0, WHITE) + printed(24.5, 35.5, 15) + hl("M25 23 L28 23 L28 30 L25 30Z") + shine(38.5, 24, 52))


def can(label, mark="", body=SILVER):
    return (r(16, 14, 32, 42, 5, body) + r(16, 22, 32, 26, 0, label) + mark + printed(20, 42, 24)
            + e(32, 14, 16, 4, body) + e(32, 14, 13, 2.8, "#c2c8ce", None, 'stroke="#9aa1a8" stroke-width=".8"')
            + line("M17 52 L47 52", 0.8, "#9aa1a8") + hl("M19.5 25 L23.5 25 L23.5 45 L19.5 45Z") + shine(43, 18, 52))


def soda(color, mark=""):
    return (r(19, 10, 26, 46, 5, color) + p("M21 10 L23 6 L41 6 L43 10Z", SILVER) + e(32, 7.5, 4, 1.2, "#aeb5bc", None, 'stroke="none"')
            + mark + printed(23, 44, 18, "#ffffff") + line("M20 15 L44 15 M20 51 L44 51", 0.7, "#000000").replace('stroke-width="0.7"', 'stroke-width="0.7" stroke-opacity=".2"')
            + hl("M22.5 14 L26 14 L26 50 L22.5 50Z") + shine(40.5, 16, 50))


def bag(color, window=None, mark="", fold=True):
    """Bolsa o paquete de pie (arroz, harina, legumbres, café…)."""
    b = p("M15 14 L49 14 L51 56 C51 57.5 50 58 48.5 58 L15.5 58 C14 58 13 57.5 13 56Z", color)
    if fold:
        b += r(14, 8, 36, 7, 1.5, color) + line("M18 11.5 L46 11.5", 1.4)
    if window:
        b += r(20, 26, 24, 20, 4, window)
    return b + mark + crinkles(16, 48, 15) + printed(19, 50, 26) + hl("M17 18 L21 18 L20 52 L16.5 52Z")


def box(color, side, mark=""):
    return (p("M46 12 L53 17 L53 58 L46 56Z", side) + r(12, 12, 34, 44, 2, color) + mark + printed(16, 48, 26)
            + hl("M15 15 L19 15 L19 52 L15 52Z"))


def jug(color, cap=WHITE, label=WHITE):
    """Garrafa con asa (detergente, suavizante, friegasuelos, lejía)."""
    return (r(15, 7, 13, 7, 2, cap) + ridges(15, 7, 13, 7)
            + p("M14 18 C14 15 16 14 18 14 L38 14 C44 14 50 19 50 26 L50 55 C50 57 48 58 46 58 L18 58 C16 58 14 57 14 55Z", color)
            + p("M34 20 C40 20 44 23 44 28 C44 31 41 31 39 31 L34 31Z", WHITE)
            + r(18, 36, 24, 16, 2, label) + printed(21, 44, 18) + hl("M17.5 20 L21 20 L21 52 L17.5 52Z") + shine(46, 28, 54))


def slim(color, cap):
    """Botella estrecha con tapón abatible (lavavajillas a mano, gel)."""
    return (p("M27 4 L37 4 L37 12 L27 12Z", cap)
            + p("M24 12 L40 12 C44 16 45 22 45 28 L45 55 C45 57 43 58 41 58 L23 58 C21 58 19 57 19 55 L19 28 C19 22 20 16 24 12Z", color)
            + r(19, 34, 26, 14, 0, WHITE) + printed(22, 39, 20) + hl("M22.5 18 L26 18 L26 52 L22.5 52Z") + shine(41.5, 22, 54))


def spray(color, head=WHITE):
    return (p("M21 27 L41 27 L44 55 C44 57 43 58 41 58 L21 58 C19 58 18 57 18 55Z", color)
            + p("M24 27 L24 17 L38 17 C44 17 50 20 52 24 L44 24 L41 27Z", head)
            + p("M30 23 L28 33 L33 33 L34 23", "none")
            + r(21, 38, 20, 13, 0, WHITE) + printed(23.5, 42, 15) + hl("M22 30 L25 30 L25 54 L22 54Z"))


def aerosol(color, cap):
    return (r(27, 6, 10, 7, 2, cap) + r(21, 13, 22, 4, 2, SILVER) + r(20, 17, 24, 39, 4, color)
            + r(20, 30, 24, 13, 0, WHITE) + printed(22.5, 34, 19) + hl("M23 20 L26.5 20 L26.5 52 L23 52Z") + shine(40, 19, 54))


def shampoo(color, cap=WHITE, label=WHITE):
    return (r(24, 8, 16, 9, 3, cap)
            + p("M20 17 L44 17 C46 17 47 18.5 47 20 L46 55 C46 57 44 58 42 58 L22 58 C20 58 18 57 18 55 L17 20 C17 18.5 18 17 20 17Z", color)
            + r(18, 32, 28, 16, 3, label) + printed(21, 37, 22) + hl("M21 21 L24.5 21 L24.5 53 L21 53Z") + shine(42.5, 21, 54))


def tube(color, cap, stripe=None):
    b = (p("M8 22 L12 20 L12 44 L8 42Z", color) + p("M12 20 L44 24 L44 40 L12 44Z", color)
         + r(44, 26, 10, 12, 2, cap))
    if stripe:
        b += p("M18 27.5 L38 29.5 L38 34.5 L18 36.5Z", stripe)
    return b + hl("M14 23 L40 26.5 L40 28.5 L14 26Z")


def roll(color, end, sheet=True):
    b = ""
    if sheet:
        b += p("M14 46 L14 56 L40 56 L40 46Z", color)
    b += (r(12, 18, 32, 30, 0, color) + e(44, 33, 8, 15, end) + e(44, 33, 3, 6, "#cfc8cd")
          + e(12, 33, 8, 15, color) + hl("M14 21 L40 21 L40 24 L14 24Z"))
    return b


def pack(color, mark=""):
    """Paquete blando (toallitas, pañales)."""
    return r(9, 20, 46, 32, 10, color) + mark + printed(16, 44, 32) + hl("M14 24 L19 24 L19 46 L14 46Z")


def glass_drink(color):
    return (p("M17 12 L47 12 L43 56 C43 57 42 58 41 58 L23 58 C22 58 21 57 21 56Z", GLASS)
            + p("M18.8 24 L45.2 24 L43 54 L21 54Z", color, 'stroke="none"')
            + line("M18.8 24 L45.2 24", 1.6) + hl("M21 15 L24.5 15 L25.5 52 L23 52Z"))


def yogurt(label):
    return (r(15, 16, 34, 7, 2.5, "#e9ecef")
            + p("M18 23 L46 23 L42.5 55 C42.3 57 41 58 39 58 L25 58 C23 58 21.7 57 21.5 55Z", WHITE)
            + p("M18.9 31 L45.1 31 L43.5 46 L20.5 46Z", label) + printed(22, 49, 18) + line("M17 19.5 L47 19.5", 0.8, "#ffffff")
            + hl("M21.5 25 L24.5 25 L25.5 54 L23 54Z"))


FISH_BODY = "M6 33 C14 20 32 16 44 26 L56 17 L54 33 L56 49 L44 40 C32 50 14 46 6 33Z"


def fish(body, back=None, extra=""):
    """Un pez entero de perfil: lomo más oscuro, vientre claro, escamas, aletas con radios, la
    branquia y el ojo con su brillo."""
    scales = "".join(f'<path d="M{x} {y} C{x + 2} {y - 2.4} {x + 4} {y - 2.4} {x + 5} {y}" fill="none" stroke="{shade(body)}" stroke-width=".6" stroke-opacity=".7"/>'
                     for y in range(25, 44, 3) for x in range(22 + (y % 2) * 2, 44, 5))
    texture = scales + blush(28, 44, 20, 6, "#ffffff", 0.55)
    if back:
        texture = f'<path d="M10 28 C18 20 32 18 42 25 C32 23 20 24 10 30Z" fill="{back}" stroke="none"/>' + blush(28, 22, 18, 5, back, 0.8) + texture
    fins = (p("M24 22 C28 14 36 13 40 22Z", shade(body), 'stroke-width="1"') + "".join(line(f"M{x} 21 L{x + 2} 15", 0.6, edge(body)) for x in (27, 31, 35))
            + p("M26 44 C28 50 34 50 36 44Z", shade(body), 'stroke-width="1"'))
    tail_rays = "".join(line(f"M46 {y} L55 {y + (y - 33) * 0.9:.1f}", 0.6, edge(body)) for y in (28, 31, 35, 38))
    return (fins + blob(FISH_BODY, body, texture) + tail_rays + extra
            + line("M21 24 C24 29 24 37 21 42", 1.4, edge(body)) + soft("M23 25 C26 30 26 36 23 41", "#c8404a", 1.2, 0.5)
            + c(15, 30, 2.8, "#f4ecd8", 'stroke-width=".8"') + c(15.3, 30.2, 1.8, "#1d1b1c", 'stroke="none"') + c(14.6, 29.4, 0.6, "#ffffff", 'stroke="none"')
            + line("M7 34 C9 35 11 35 12 34", 0.9, edge(body)))


def sausage_log(color, slice_color, fat=None):
    b = (r(6, 22, 40, 20, 10, color) + line("M8 26 L4 22 M8 38 L4 42", 1.8)
         + c(48, 34, 11, slice_color))
    if fat:
        b += dots([(44, 30), (50, 29), (52, 35), (46, 37), (49, 40), (44, 34.5)], fat, 1.6)
    return b + hl("M12 25 L38 25 L38 28 L12 28Z")


DRAWINGS: dict[str, str] = {}


def draw(key, body):
    DRAWINGS[key] = body


# --- frutas y verduras --------------------------------------------------------------------------
# Cada pieza con lo que la hace reconocible de verdad: los poros de los cítricos, los puntitos de la
# manzana, las pepitas de la fresa, la red del melón, la tierra de la patata… Texturas con semilla
# fija (speckle) y recortadas dentro de su forma (blob/inside).
STEM, LEAF, LEAF_D = "#6b4a2e", "#5f9a3c", "#3f7a2c"


def stem(d, width=2.4):
    """Un rabito leñoso: trazo marrón con un filo más claro."""
    return line(d, width, STEM) + line(d, width * 0.35, "#a37a52")


def vein_leaf(x, y, rot, size=1.0, color=LEAF):
    """Una hoja con su nervio central."""
    s = size
    d = f"M0 0 C{4*s} {-6*s} {12*s} {-7*s} {16*s} {-3*s} C{11*s} {2*s} {4*s} {3*s} 0 0Z"
    return (f'<g transform="translate({x} {y}) rotate({rot})">' + p(d, color)
            + f'<path d="M1 -0.5 C{6*s} {-2.5*s} {11*s} {-3.2*s} {15*s} {-3*s}" fill="none" stroke="{lit(color)}" stroke-width=".9"/></g>')


APPLE = "M32 20 C24 12 10 16 10 32 C10 46 20 56 28 55 C30 54.5 34 54.5 36 55 C44 56 54 46 54 32 C54 16 40 12 32 20Z"
draw("manzana", blob(APPLE, "#d0352b",
                     blush(19, 24, 11, 9, "#efc74e", 0.75) + blush(44, 46, 14, 12, "#86191a", 0.55)
                     + "".join(soft(f"M{x} 21 C{x - 3} 32 {x - 2} 44 {x + 1} 54", "#8f1f1b", 1.4, 0.35) for x in (22, 30, 38, 45))
                     + speckle(12, 20, 52, 54, 3, "#f6dfa4", 22, 0.25, 0.5, 0.55)
                     + e(32, 20.5, 5, 2, "#7a1f18", None, 'stroke="none" fill-opacity=".55"'))
     + stem("M32 21 C32 15 33 11 36 8") + vein_leaf(34, 14, -35, 1.05) + hl_e(20, 30, 3, 7, 20) + hl_e(41, 24, 1.6, 1, -20))

ORANGE_D = ell(32, 35, 21, 21)
draw("naranja", blob(ORANGE_D, "#f28a26",
                     speckle(11, 14, 53, 56, 5, "#cf6a14", 120, 0.35, 0.75, 0.8) + speckle(11, 14, 53, 56, 6, "#ffc27a", 60, 0.3, 0.6)
                     + blush(44, 46, 16, 14, "#c45a12", 0.5))
     + c(32, 15, 2.4, "#8a8a3a") + vein_leaf(33, 13, -30, 0.95, LEAF_D) + hl_e(22, 27, 4, 7, 30))

TANG = ell(32, 38, 20, 16)
draw("mandarina", blob(TANG, "#f57d22",
                       speckle(12, 22, 52, 54, 8, "#cc5e10", 100, 0.35, 0.7, 0.8) + speckle(12, 22, 52, 54, 9, "#ffbd73", 50, 0.3, 0.55)
                       + e(32, 23.5, 5, 2, "#b3520f", None, 'stroke="none" fill-opacity=".6"'))
     + c(32, 23, 2, "#8a8a3a") + vein_leaf(33, 22, -40, 1.2) + vein_leaf(31, 22, 200, 0.95, LEAF_D) + hl_e(21, 33, 3, 6, 40))

LEMON = "M7 34 C9 30 12 29 14 28 C18 20 26 18 32 18 C40 18 48 21 51 28 C53 29 56 30 57 34 C56 38 53 39 51 40 C48 47 40 50 32 50 C24 50 17 47 14 40 C12 39 9 38 7 34Z"
draw("limon", blob(LEMON, "#f4d332",
                   speckle(8, 18, 56, 50, 12, "#d4af12", 110, 0.35, 0.7, 0.8) + speckle(8, 18, 56, 50, 13, "#fff2a0", 50, 0.3, 0.55)
                   + blush(52, 36, 8, 8, "#b8c43a", 0.55) + blush(38, 44, 16, 8, "#c99b12", 0.4))
     + vein_leaf(33, 20, -20, 1.1) + hl_e(22, 27, 7, 2.4, -15))

PEACH = ell(32, 36, 20, 19)
draw("melocoton", blob(PEACH, "#f7b26e",
                       blush(41, 40, 16, 15, "#dc4a34", 0.8) + blush(22, 28, 10, 9, "#fbd78e", 0.7)
                       + soft("M31 18 C25 28 26 44 32 54", "#b5452a", 1.8, 0.55)
                       + speckle(13, 18, 51, 54, 15, "#ffe9c8", 40, 0.25, 0.45, 0.6))
     + stem("M32 18 L32 14", 2) + vein_leaf(32, 15, -35, 1.1) + hl_e(23, 29, 3, 5.5, 20))

TOMATO = ell(32, 38, 21, 18.5)
draw("tomate", blob(TOMATO, "#df3b2b",
                    blush(43, 47, 15, 10, "#99190f", 0.55)
                    + "".join(soft(d, "#a5200f", 1.3, 0.4) for d in ["M32 22 C24 26 20 34 21 44", "M32 22 C40 26 44 34 43 44"])
                    + blush(30, 22, 9, 4, "#f07a4a", 0.5))
     # el cáliz: cinco sépalos que se curvan, y el rabo corto y grueso
     + p("M32 21 C27 18 22 16 19 19 C23 20 26 21 29 23 C25 24 21 27 22 30 C26 27 29 25 32 24 C35 25 38 27 42 30 C43 27 39 24 35 23 C38 21 41 20 45 19 C42 16 37 18 32 21Z", "#4f8a34")
     + stem("M32 22 C32 18 33 15 35 13", 2.6).replace(STEM, "#4a7a2c").replace("#a37a52", "#7fae55")
     + hl_e(21, 32, 3.2, 6.5, 25) + hl_e(41, 30, 1.6, 1, -10))

BANANA = "M11 17 C13 38 30 52 52 46 C55 45 55 41 52 40 C34 43 22 31 20 15 C19.5 12 12 13 11 17Z"
draw("platano", blob(BANANA, "#f3cd3a",
                     soft("M15 20 C18 35 30 45 47 44", "#c99a14", 1.6, 0.6) + blush(16, 18, 6, 6, "#a9b83a", 0.7)
                     + speckle(18, 26, 48, 46, 21, "#6e4a20", 12, 0.5, 1.1, 0.8))
     + p("M11 17 L9 12 L13 11 L15 15Z", "#7a5a2a") + c(53.5, 43, 1.8, "#3e2a18", 'stroke="none"')
     + hl("M14 22 C15 30 19 36 24 41 L22 42 C17 37 13.5 30 13 22Z"))

GRAPES = [(21, 25), (32, 23), (43, 25), (26.5, 35), (37.5, 35), (16, 34), (48, 34), (32, 46), (21, 44), (43, 44), (32, 55)]
draw("uvas", stem("M32 20 L32 8 M32 14 L39 9", 2.2) + vein_leaf(33, 12, -10, 1.2)
     + "".join(c(x, y, 6.6, "#7d4a8e") + inside(ell(x, y, 6.6, 6.6), blush(x - 2, y - 2, 6, 6, "#d8c6e6", 0.45))
               + e(x - 2.4, y - 2.6, 1.6, 1, "#ffffff", -30, 'stroke="none" fill-opacity=".7"') for x, y in GRAPES))

PEAR = "M32 13 C26 13 26 23 24 29 C18 35 14 41 16 49 C18 57 46 57 48 49 C50 41 46 35 40 29 C38 23 38 13 32 13Z"
draw("pera", blob(PEAR, "#bcd05a",
                  blush(42, 46, 12, 12, "#e2a943", 0.7) + speckle(15, 13, 49, 56, 25, "#7c6a2a", 70, 0.3, 0.6, 0.75)
                  + blush(32, 16, 6, 6, "#9a8a3a", 0.5))
     + stem("M32 14 C32 10 33 8 35 6") + vein_leaf(34, 9, -30) + hl_e(23, 44, 3, 6, 20))

STRAW = "M32 57 C20 51 11 39 13 29 C14 23 22 21 32 23 C42 21 50 23 51 29 C53 39 44 51 32 57Z"
seeds = "".join(c(x, y, 1.3, "#a51d18", 'stroke="none" fill-opacity=".6"') + e(x, y - 0.2, 0.6, 0.95, "#f4d46a", None, 'stroke="none"')
                for i, y in enumerate(range(28, 56, 4)) for x in [xx + (2 if i % 2 else 0) for xx in range(14, 52, 4)])
draw("fresa", blob(STRAW, "#d8302a", seeds + blush(42, 44, 12, 12, "#8e1410", 0.5))
     + p("M19 25 C21 20 24 18 27 22 C28 17 31 13 32 12 C33 13 36 17 37 22 C40 18 43 20 45 25 C40 24 36 27 32 26 C28 27 24 24 19 25Z", "#4f8a34")
     + stem("M32 13 L33 8", 2).replace(STEM, "#4a7a2c") + hl_e(20, 33, 2.4, 5, 20))

PINE = ell(32, 42, 15, 16)
pine_tex = ("".join(line(f"M{x} 24 L{x + 22} 58", 1, "#8a5a1e") + line(f"M{x + 22} 24 L{x} 58", 1, "#8a5a1e") for x in range(4, 50, 6))
            + "".join(c(x + (3 if (y // 6) % 2 else 0), y, 1, "#5e3a10", 'stroke="none"') for y in range(29, 58, 6) for x in range(16, 50, 6)))
draw("pina", "".join(p(d, col) for d, col in [
        ("M32 28 C28 20 22 14 15 12 C22 17 26 22 29 28Z", LEAF_D), ("M32 28 C36 20 42 14 49 12 C42 17 38 22 35 28Z", LEAF_D),
        ("M32 28 C29 18 27 10 24 3 C30 9 33 18 34 27Z", LEAF), ("M32 28 C35 18 37 10 40 3 C34 9 31 18 30 27Z", LEAF),
        ("M32 28 C31 18 31 10 32 1 C34 10 34 18 33 28Z", "#6fae4a")])
     + blob(PINE, "#e0a83a", pine_tex + blush(40, 50, 10, 10, "#9a6418", 0.5) + blush(24, 34, 8, 8, "#f6d27a", 0.6)))

draw("sandia", p("M5 26 C5 46 18 56 32 56 C46 56 59 46 59 26Z", "#3f7a2c")
     + inside("M5 26 C5 46 18 56 32 56 C46 56 59 46 59 26Z", "".join(soft(f"M{x} 26 C{x + 2} 40 {x + 4} 50 {x + 6} 58", "#264d1a", 2.2, 0.6) for x in range(4, 60, 7)))
     + p("M9 26 C9 43 20 52 32 52 C44 52 55 43 55 26Z", "#e8efc8", 'stroke="none"')
     + blob("M12 26 C12 41 22 49 32 49 C42 49 52 41 52 26Z", "#e5403f", speckle(12, 26, 52, 49, 31, "#ff8a7a", 50, 0.3, 0.6, 0.6))
     + line("M5 26 L59 26", 1.3, "#2d5a1e")
     + "".join(e(x, y, 1.1, 2, "#2a1a14", 15 if x > 32 else -15, 'stroke="none"') + c(x - 0.3, y - 0.8, 0.4, "#ffffff", 'stroke="none" fill-opacity=".6"')
               for x, y in [(22, 32), (32, 37), (42, 32), (27, 42), (37, 42), (32, 29), (17, 30), (47, 30)]))

MELON = "M8 36 C8 26 18 19 32 19 C46 19 56 26 56 36 C56 46 46 53 32 53 C18 53 8 46 8 36Z"
# Melón piel de sapo: verde con vetas alargadas más oscuras, de punta a punta, y motas amarillentas
draw("melon", blob(MELON, "#8fb04a",
                   "".join(soft(d, "#2f5a1e", 2.4, 0.55) for d in ["M10 33 C18 27 26 26 34 27 C42 26 49 28 54 32", "M9 39 C16 36 22 37 28 38 C36 39 46 37 55 40",
                                                                     "M13 46 C20 44 28 46 36 45 C42 44 48 46 52 45", "M14 26 C22 23 30 22 38 23"])
                   + speckle(9, 20, 55, 52, 33, "#e2e08a", 45, 0.3, 0.7, 0.8) + blush(40, 46, 16, 8, "#4d6a24", 0.4))
     + stem("M55 34 C58 33 60 31 61 29", 2) + hl_e(20, 28, 3, 6, 60))

KIWI_IN = ell(36, 36, 17, 17)
seed_ring = "".join(e(36 + 9.5 * cos, 36 + 9.5 * sin, 0.7, 1.4, "#2a1f14", deg + 90, 'stroke="none"')
                    for deg in range(0, 360, 15) for cos, sin in [(__import__("math").cos(__import__("math").radians(deg)), __import__("math").sin(__import__("math").radians(deg)))])
draw("kiwi", blob(ell(20, 30, 13, 15), "#8a6638", speckle(7, 15, 33, 45, 41, "#5e4222", 50, 0.3, 0.7))
     + c(36, 36, 20, "#8a6638") + c(36, 36, 17.5, "#8fbe45", 'stroke="none"')
     + inside(KIWI_IN, "".join(soft(f"M36 36 L{36 + 17 * __import__('math').cos(__import__('math').radians(a)):.1f} {36 + 17 * __import__('math').sin(__import__('math').radians(a)):.1f}", "#d6ec98", 1, 0.6) for a in range(0, 360, 12))
              + blush(36, 36, 17, 17, "#5f9a2a", 0.4))
     + e(36, 36, 5.5, 4.5, "#f3efcf", None, 'stroke="none"') + seed_ring)

AVO = "M32 7 C24 7 22 19 18 27 C12 37 14 57 32 57 C50 57 52 37 46 27 C42 19 40 7 32 7Z"
AVO_IN = "M32 12 C27 12 26 21 22 29 C17 38 19 52 32 52 C45 52 47 38 42 29 C38 21 37 12 32 12Z"
draw("aguacate", blob(AVO, "#3b5a24", speckle(14, 7, 50, 57, 51, "#25381a", 90, 0.4, 0.9))
     + p(AVO_IN, "#dfe28a", 'stroke="none"') + inside(AVO_IN, blush(32, 32, 20, 26, "#98c048", 0.0) + blush(32, 42, 11, 12, "#f1ec9e", 0.8)
                                                     + f'<path d="{AVO_IN}" fill="none" stroke="#8ab33a" stroke-width="4" stroke-opacity=".7" filter="url(#suave)"/>')
     + c(32, 40, 8.5, "#8a5530") + inside(ell(32, 40, 8.5, 8.5), blush(36, 44, 8, 8, "#5a3018", 0.6))
     + hl_e(29, 37, 2, 3.2, 20))

CARROT = "M46 16 C51 20 49 25 45 29 L17 55 C15 57 11 54 13 52 L38 21 C40 17 43 14 46 16Z"
draw("zanahoria", blob(CARROT, "#f07a22",
                       "".join(soft(f"M{x} {y} L{x + 5} {y + 1.5}", "#b8510f", 1.1, 0.7) for x, y in [(36, 26), (31, 32), (27, 37), (22, 43), (18, 48), (40, 22)])
                       + blush(28, 44, 10, 6, "#c45a12", 0.4))
     + line("M24 46 L21 47 M34 34 L37 32", 0.6, "#a8642a")
     + "".join(line(d, 1.3, LEAF_D) for d in ["M45 17 C44 10 46 6 49 3", "M47 18 C52 13 57 13 60 15", "M46 17 C49 11 54 8 57 8"])
     + "".join(c(x, y, 1.6, LEAF, 'stroke="none"') for x, y in [(46, 9), (48, 5), (53, 13), (57, 14), (50, 11), (54, 9)]))

POTATO = "M13 31 C11 21 23 14 34 16 C46 18 54 26 52 38 C50 50 36 54 26 52 C16 50 14 41 13 31Z"
draw("patata", blob(POTATO, "#caa064",
                    speckle(12, 15, 53, 53, 61, "#8f6a3a", 70, 0.3, 0.8, 0.8) + blush(40, 44, 12, 9, "#8f6a3a", 0.45)
                    + blush(24, 24, 9, 6, "#e6c48e", 0.6)
                    + "".join(soft(f"M{x - 2} {y} C{x - 1} {y - 1.5} {x + 1} {y - 1.5} {x + 2} {y}", "#6e4c24", 1.1, 0.8) for x, y in [(24, 28), (39, 25), (44, 39), (30, 44), (20, 40)]))
     + hl_e(22, 23, 2.4, 4.5, 50))

ONION = "M32 11 C34 19 48 25 50 39 C52 51 42 57 32 57 C22 57 12 51 14 39 C16 25 30 19 32 11Z"
draw("cebolla", blob(ONION, "#d38a3e",
                     "".join(soft(d, "#8f5520", 1.1, 0.6) for d in ["M32 17 C26 27 23 41 27 55", "M32 17 C38 27 41 41 37 55",
                                                                      "M32 17 C21 29 18 43 21 52", "M32 17 C43 29 46 43 43 52", "M32 17 L32 56"])
                     + blush(24, 34, 7, 12, "#f0bd7a", 0.6) + blush(42, 46, 10, 10, "#8f4e1a", 0.4))
     + line("M32 12 C31 8 33 5 32 2", 1.6, "#b07a3e")
     + "".join(line(f"M{x} 56 C{x - 1} 58 {x + 1} 60 {x} 62", 0.9, "#a88a6a") for x in (27, 30, 33, 36)))

GARLIC = "M32 10 C34 18 50 26 50 40 C50 51 42 57 32 57 C22 57 14 51 14 40 C14 26 30 18 32 10Z"
draw("ajo", blob(GARLIC, "#f2ece0",
                 "".join(soft(d, "#b9a99a", 1.2, 0.8) for d in ["M32 17 C28 29 27 45 30 57", "M32 17 C36 29 37 45 34 57",
                                                                  "M30 20 C21 30 19 45 23 55", "M34 20 C43 30 45 45 41 55"])
                 + "".join(soft(d, "#9a5a8a", 1.4, 0.45) for d in ["M22 36 C21 42 22 48 24 52", "M41 34 C43 41 42 47 40 52"])
                 + blush(42, 48, 9, 8, "#b8a898", 0.5))
     + line("M32 10 C31 7 33 4 32 2", 1.6, "#d8cdb8")
     + "".join(line(f"M{x} 56 C{x - 1} 58 {x + 1} 60 {x} 62", 0.9, "#b8a88a") for x in (27, 30, 33, 36)))

BACK_LEAF = "M32 12 C38 12 40 16 44 15 C50 15 52 21 51 25 C56 28 56 35 52 38 C55 44 50 50 45 49 C42 55 36 56 32 53 C28 56 22 55 19 49 C14 50 9 44 12 38 C8 35 8 28 13 25 C12 21 14 15 20 15 C24 16 26 12 32 12Z"
FRONT_LEAF = "M32 56 C24 56 16 52 15 44 C14 38 18 34 22 33 C21 29 25 26 29 28 C30 24 34 24 35 28 C39 26 43 29 42 33 C46 34 50 38 49 44 C48 52 40 56 32 56Z"
draw("lechuga", blob(BACK_LEAF, "#4f8f34", "".join(soft(d, "#2f6020", 1.2, 0.6) for d in ["M20 20 C24 26 26 30 28 34", "M44 20 C40 26 38 30 36 34", "M13 30 C18 32 22 34 24 36", "M51 30 C46 32 42 34 40 36"]))
     + blob(FRONT_LEAF, "#8cc152", blush(32, 46, 14, 10, "#c9e08a", 0.7)
            + "".join(line(d, 1.2, "#e4f0c4") for d in ["M32 56 C31 48 31 40 32 30", "M32 46 C27 42 23 40 19 40", "M32 41 C37 37 41 35 45 35",
                                                          "M32 51 C36 48 41 47 46 47", "M32 36 C29 34 26 33 24 32"])))

draw("hojas", "".join(blob(d, col, line(v, 1, "#a8d07a") + soft(sv, "#1f4a14", 1, 0.5)) for d, col, v, sv in [
    ("M30 56 C14 50 8 30 16 12 C30 18 38 38 30 56Z", "#2f6a24", "M30 56 C25 42 20 28 17 15", "M24 36 L16 30 M27 44 L19 41 M21 27 L15 22"),
    ("M34 56 C50 50 56 30 48 12 C34 18 26 38 34 56Z", "#3f7f2c", "M34 56 C39 42 44 28 47 15", "M40 36 L48 30 M37 44 L45 41 M43 27 L49 22")]))

draw("hierbas", line("M32 58 L32 26 M28 58 L22 30 M36 58 L42 30", 1.4, "#4f7a2c")
     + vein_leaf(32, 27, -95, 1.0) + vein_leaf(23, 31, -130, 0.85) + vein_leaf(41, 31, -50, 0.85)
     + vein_leaf(27, 42, -150, 0.75, LEAF_D) + vein_leaf(37, 42, -30, 0.75, LEAF_D) + vein_leaf(31, 35, -110, 0.7, "#7fb85a")
     + r(25, 46, 14, 5, 1.5, "#c8372d") + line("M27 48.5 L37 48.5", 0.8, "#f0a090"))

floret = "".join(c(x, y, rr, "#3f7a2c") + inside(ell(x, y, rr, rr), speckle(x - rr, y - rr, x + rr, y + rr, int(x * 7 + y), "#9cc65a", 14, 0.35, 0.75)
                                                                    + speckle(x - rr, y - rr, x + rr, y + rr, int(x * 3 + y), "#1f4a14", 10, 0.3, 0.6))
                 for x, y, rr in [(20, 26, 8), (44, 26, 8), (32, 20, 9), (26, 31, 8), (38, 31, 8)])
draw("brocoli", blob("M27 34 L24 56 C28 58 36 58 40 56 L37 34Z", "#9cc45a", soft("M31 40 L30 54 M34 40 L35 54", "#5f8a2c", 1, 0.6)) + floret)

curds = "".join(c(x, y, rr, "#f4ecd2") + inside(ell(x, y, rr, rr), blush(x + rr * 0.4, y + rr * 0.4, rr, rr, "#cdbb8a", 0.6)) for x, y, rr in
                [(22, 26, 6), (32, 22, 7), (42, 26, 6), (17, 33, 5), (27, 32, 6), (37, 32, 6), (47, 33, 5), (32, 37, 5)])
draw("coliflor", p("M14 45 C6 43 4 34 8 29 C13 36 19 39 25 41Z", "#4f8a34") + p("M50 45 C58 43 60 34 56 29 C51 36 45 39 39 41Z", "#4f8a34")
     + p("M20 50 C14 48 12 42 14 38 C19 42 24 44 28 45Z", "#6fa848") + p("M44 50 C50 48 52 42 50 38 C45 42 40 44 36 45Z", "#6fa848")
     + curds + p("M27 42 L28 54 L36 54 L37 42", "#c9dc8a"))

PEPPER = "M20 21 C14 23 12 35 16 45 C19 53 24 57 32 55 C40 57 45 53 48 45 C52 35 50 23 44 21 C40 19 36 23 32 22 C28 23 24 19 20 21Z"
for key, color in [("pimiento-rojo", "#d22a22"), ("pimiento-verde", "#3f8a2a")]:
    draw(key, blob(PEPPER, color, "".join(soft(d, shade(shade(color)), 1.8, 0.6) for d in ["M32 24 C31 34 31 44 32 54", "M24 24 C21 34 22 44 25 52", "M40 24 C43 34 42 44 39 52"]))
         + p("M25 22 C27 18 37 18 39 22 C36 24 28 24 25 22Z", "#3f7a2c")
         + line("M32 20 C32 14 34 11 38 9", 3, "#3f7a2c") + line("M32 20 C32 14 34 11 38 9", 1, "#7fae55")
         + hl("M19 28 C18 34 18 40 20 46 L22 46 C21 40 21 34 22 28Z") + hl_e(36, 30, 1.4, 4, 5))

CUKE = "M12 45 C7 41 9 34 15 30 L42 14 C48 10 56 14 54 22 C53 26 50 28 48 30 L21 47 C17 49 14 48 12 45Z"
draw("pepino", blob(CUKE, "#2f6a24", "".join(soft(f"M{x} {y} L{x + 30} {y - 18}", "#6fa848", 1.4, 0.6) for x, y in [(13, 38), (15, 43), (17, 46)])
                    + speckle(10, 12, 56, 48, 71, "#c9e08a", 40, 0.35, 0.7))
     + c(54, 17, 1.6, "#c9b85a", 'stroke="none"') + hl("M17 34 L42 18 L44 20 L19 36Z"))

draw("calabacin", blob(CUKE, "#3f7a2c", "".join(soft(f"M{x} {y} L{x + 32} {y - 19}", "#a8c86a", 1.6, 0.7) for x, y in [(13, 37), (14, 41), (16, 45)])
                       + speckle(10, 12, 56, 48, 73, "#d8e8a8", 50, 0.3, 0.6))
     + r(52, 10, 6, 7, 2, "#a9c06a", 'transform="rotate(35 55 13)"'))

EGGPLANT = "M40 18 C48 22 52 36 46 46 C40 56 24 58 16 50 C10 44 14 36 22 32 C28 29 32 22 40 18Z"
draw("berenjena", blob(EGGPLANT, "#4a1f4f", blush(26, 44, 14, 10, "#7a3a82", 0.6) + blush(44, 34, 8, 12, "#2a0f2e", 0.5))
     + p("M36 22 C34 16 40 12 45 12 C44 15 47 17 50 15 C50 20 46 23 42 23 C41 26 37 26 36 22Z", "#4f8a34")
     + line("M48 14 L54 8", 3, "#4f8a34") + hl("M18 42 C20 38 24 35 28 34 L28 36 C24 37 21 40 20 44Z") + hl_e(40, 26, 1.4, 3, 40))

draw("calabaza", line("M32 20 C31 14 33 10 31 6", 3.2, "#6b4a2e")
     + e(20, 39, 12, 16, "#e8802a") + e(44, 39, 12, 16, "#e8802a") + blob(ell(32, 39, 12, 17), "#f2923a", blush(32, 30, 8, 8, "#ffc27a", 0.6))
     + "".join(soft(d, "#a84f10", 1.4, 0.6) for d in ["M14 30 C12 36 12 42 14 48", "M50 30 C52 36 52 42 50 48"])
     + vein_leaf(34, 17, -20, 1.0))

draw("champinon", blob("M24 36 L22 53 C22 57 42 57 42 53 L40 36Z", "#f1e8d8", soft("M28 40 L27 54 M36 40 L37 54", "#c8b89a", 1, 0.6))
     + e(32, 37, 15, 2.6, "#8a6a4a", None, 'stroke="none"')
     + "".join(line(f"M{x} 36.5 L{x + (32 - x) * 0.2:.1f} 38.5", 0.7, "#5a4030") for x in range(19, 46, 2))
     + blob("M9 35 C9 18 55 18 55 35 C55 38 9 38 9 35Z", "#b98a5e", speckle(10, 19, 54, 36, 81, "#e8d2b4", 30, 0.5, 1.3, 0.8)
            + blush(22, 24, 10, 6, "#d8b88e", 0.6))
     + hl_e(19, 26, 2.5, 4.5, 50))

draw("judias", "".join(blob(f"M{12 + dx} {14 + dy} C{22 + dx} {28 + dy} {32 + dx} {40 + dy} {50 + dx} {50 + dy} C{53 + dx} {51 + dy} {52 + dx} {55 + dy} {49 + dx} {54 + dy} C{30 + dx} {47 + dy} {18 + dx} {33 + dy} {10 + dx} {16 + dy}Z", col,
                            soft(f"M{14 + dx} {19 + dy} C{24 + dx} {32 + dy} {34 + dx} {42 + dy} {48 + dx} {50 + dy}", lit(col), 1, 0.8)
                            + "".join(c(x + dx, y + dy, 1.6, shade(col), 'stroke="none" fill-opacity=".45"') for x, y in [(20, 27), (28, 35), (36, 42), (44, 47)]))
                       for dx, dy, col in [(8, -6, "#3f7a2c"), (-2, 4, "#4f8f34"), (2, -1, "#6fa848")]))

draw("puerro", "".join(p(d, col) for d, col in [("M27 30 L17 5 L29 20Z", "#2f6a24"), ("M37 30 L47 5 L35 20Z", "#3f7f2c"), ("M30 28 L32 3 L34 28Z", "#4f8f34")])
     + blob("M26 26 L38 26 L38 54 C38 57 26 57 26 54Z", "#f3efdc", blush(32, 26, 8, 10, "#b8d07a", 0.9)
            + "".join(soft(f"M{x} 26 L{x} 55", "#cfc6a8", 1, 0.7) for x in (29, 32, 35)))
     + "".join(line(f"M{x} 56 C{x - 1} 58 {x + 1} 60 {x} 62", 0.9, "#c8b89a") for x in (28, 31, 34, 37)))

POD = "M8 40 C16 24 40 16 56 22 C52 36 30 48 8 40Z"
draw("guisantes", blob(POD, "#5f9a3c", blush(32, 36, 20, 8, "#3f7a2c", 0.5))
     + p("M11 39 C20 29 38 23 52 24 C46 33 30 41 11 39Z", "#cfe3a0", 'stroke="none"')
     + "".join(c(x, y, 4.6, "#8cc152") + e(x - 1.4, y - 1.6, 1.3, 0.9, "#ffffff", -30, 'stroke="none" fill-opacity=".6"') for x, y in [(19, 35), (28, 32), (37, 29), (46, 26)])
     + line("M8 40 C24 42 44 34 56 22", 1.6, "#2f6a24"))

# --- carnicería ---------------------------------------------------------------------------------
# Carne cruda: rojo de ternera, rosa de cerdo y pollo; la grasa, crema; vetas finas y onduladas.
BEEF, PORK, CHICKEN, FAT_C = "#b8302c", "#e3988c", "#f4c3b5", "#f4e4d2"


def marbling(lines, color="#efc3b2", width=1.1):
    """Vetas de grasa: trazos finos y ondulados, sin contorno de tinta."""
    return "".join(line(d, width, color) for d in lines)


def mince(x0, y0, x1, y1, seed, tones, n=70):
    """Carne picada: muchos rizos cortos de dos o tres tonos, colocados al azar (con semilla fija,
    así cada vez sale igual)."""
    rnd = random.Random(seed)
    out = ""
    for _ in range(n):
        x, y = rnd.uniform(x0, x1), rnd.uniform(y0, y1)
        dx, dy = rnd.uniform(-2.4, 2.4), rnd.uniform(-1.6, 1.6)
        out += (f'<path d="M{x:.1f} {y:.1f} C{x + dx:.1f} {y - 2:.1f} {x + dx + 1.5:.1f} {y + dy + 1:.1f} {x + 2.6:.1f} {y + dy:.1f}" '
                f'fill="none" stroke="{rnd.choice(tones)}" stroke-width="1.3"/>')
    return out


STEAK = "M9 34 C7 22 19 13 34 14 C48 15 57 24 55 35 C53 46 42 52 28 51 C17 50 10 44 9 34Z"
draw("filete", blob(STEAK, BEEF,
                    # la tapa de grasa por el borde de arriba, y las vetas
                    p("M2 31 C4 12 30 4 56 12 L54 21 C34 15 17 20 14 35Z", FAT_C, 'stroke="none"')
                    + line("M14 35 C17 20 34 15 54 21", 1.3, "#d9b49a")
                    + marbling(["M17 30 C21 27 25 33 30 29 C34 26 38 31 45 27", "M15 40 C20 37 25 43 31 40 C36 37 41 43 48 38",
                                "M25 35 C28 34 31 37 35 35", "M33 46 C36 44 40 47 43 45"]))
     + hl_e(26, 20, 6, 1.4, -14))

CHOP = "M12 31 C10 19 25 12 38 15 C51 18 57 29 53 40 C49 50 32 54 22 50 C14 47 12 40 12 31Z"
# el hueso asoma por detrás, como el mango de la chuleta; la carne con su ribete de grasa (un trazo
# grueso recortado por dentro)
draw("chuleta", p("M42 22 L53 11 C54 7 59 7 59 11 C63 11 63 16 59 16 L48 28Z", "#f2e8d6")
     + blob(CHOP, PORK, f'<path d="{CHOP}" fill="none" stroke="{FAT_C}" stroke-width="8"/>'
            + marbling(["M20 30 C25 27 30 32 36 29", "M19 39 C24 37 30 41 37 38", "M28 46 C31 44 35 47 39 45"], "#f6d2c8"))
     + hl_e(28, 20, 6, 1.4, -12))

draw("muslo", p("M14 47 C6 39 10 23 24 17 C36 13 46 21 44 31 C42 38 35 40 29 44 C25 48 20 51 14 47Z", "#f0b9a4")
     + inside("M14 47 C6 39 10 23 24 17 C36 13 46 21 44 31 C42 38 35 40 29 44 C25 48 20 51 14 47Z",
              dots([(18, 30), (23, 25), (28, 30), (21, 37), (33, 26), (26, 40), (36, 33)], "#e39a86", 1.1))
     + outline("M14 47 C6 39 10 23 24 17 C36 13 46 21 44 31 C42 38 35 40 29 44 C25 48 20 51 14 47Z")
     + p("M35 39 L39 35 L48 44 C50 40 56 42 54 46 C58 46 58 52 53 51 C53 56 47 56 47 52 C43 54 41 48 44 48Z", "#f3ead8")
     + hl_e(20, 26, 3, 6, 40))

draw("pollo", e(32, 51, 25, 5, "#f6f1ea") + e(32, 36, 22, 14, "#f2c7a8")
     + p("M12 32 C6 30 4 24 8 21 C11 19 14 24 16 28", "#f2c7a8") + p("M52 32 C58 30 60 24 56 21 C53 19 50 24 48 28", "#f2c7a8")
     + c(8, 20, 2.8, "#f3ead8") + c(56, 20, 2.8, "#f3ead8")
     + inside(ell(32, 36, 22, 14), dots([(20, 34), (26, 30), (34, 29), (41, 32), (24, 40), (38, 39), (31, 43)], "#e2a88a", 1))
     + line("M22 33 C28 28 36 28 42 33", 1.6, "#d29b7c") + hl_e(23, 30, 6, 2.5, -15))

BREAST = "M10 40 C8 28 20 18 36 18 C50 18 58 28 54 38 C50 48 34 52 22 50 C14 49 11 45 10 40Z"
draw("pechuga", blob(BREAST, CHICKEN,
                     # las fibras siguen la forma; debajo asoma el solomillo
                     marbling(["M16 32 C24 25 36 23 48 26", "M14 39 C24 33 38 31 52 34", "M18 45 C28 40 40 39 50 41"], "#e8a797", 1)
                     + p("M18 46 C26 41 40 40 50 43 C42 49 28 50 18 46Z", "#eeb0a0", 'stroke="none"'))
     + line("M18 46 C26 41 40 40 50 43", 1.4, "#d68f7f") + hl_e(26, 24, 7, 2, -12))

draw("carne-picada",
     # bandeja de corcho blanco, carne picada con su textura y el film que la cubre
     r(5, 21, 54, 32, 7, "#f4f2f1") + r(9, 25, 46, 24, 5, "#e4e0e2", 'stroke-width="1.4"')
     + blob("M11 41 C10 31 20 27 32 28 C44 27 54 31 53 41 C52 48 12 48 11 41Z", "#c4444a",
            mince(10, 26, 54, 48, 7, ["#e2797a", "#9c2c33", "#e9a5a0"], 90))
     + hl("M12 27 L52 27 L51 29.5 L12 30.5Z") + line("M14 46 L22 30", 1.6, "#ffffff"))

RACK = "M8 27 C8 21 13 19 20 19 L50 19 C56 19 58 23 57 29 L55 44 C54 50 50 52 44 52 L16 52 C11 52 8 48 8 43Z"
draw("costillas",
     # los extremos de los huesos asoman por arriba y por abajo
     "".join(e(x, 18, 3.6, 3, "#f2e8d6", None, 'stroke-width="1.8"') + e(x - 1, 53, 3.3, 2.7, "#f2e8d6", None, 'stroke-width="1.8"')
             for x in (16, 26, 36, 47))
     + blob(RACK, "#c4513f",
            "".join(line(f"M{x} 20 L{x - 1} 52", 3, "#e9a596") for x in (16, 26, 36, 47))
            + "".join(line(f"M{x} 20 L{x - 1} 52", 1.2, "#8f3226") for x in (21, 31, 41.5))
            + marbling(["M10 32 C14 30 17 34 20 32", "M30 41 C33 39 36 43 40 41", "M45 30 C48 28 51 32 54 30"], "#f2c9bd"))
     + hl("M12 23 L52 23 L51 25.5 L12 26Z"))

PATTY_B, PATTY_F = ell(37, 33, 17, 8), ell(28, 41, 18, 9)
draw("hamburguesa", r(5, 22, 54, 31, 3, "#f6f1ea")
     + blob(PATTY_B, "#c4444a", mince(18, 24, 56, 42, 11, ["#e2797a", "#9c2c33"], 50))
     + blob(PATTY_F, "#c4444a", mince(8, 31, 48, 51, 12, ["#e2797a", "#9c2c33", "#e9a5a0"], 60))
     + hl_e(22, 36, 6, 1.6, -6))

# --- pescadería ---------------------------------------------------------------------------------
draw("pescado", fish("#a9bccb", "#6f8aa0"))
draw("pescado-azul", fish("#c9d5de", "#3f6a96", soft("M12 31 L44 31", "#7fa8cf", 1.4, 0.7)))
SALMON_D = "M9 40 C13 24 34 18 55 22 C57 30 51 44 30 48 C20 50 11 46 9 40Z"
draw("salmon", blob(SALMON_D, "#f2875a", "".join(line(d, 1.4, "#fde4d6") for d in ["M14 42 C17 36 21 31 26 27", "M20 45 C24 38 29 32 35 26", "M27 46 C31 39 37 32 43 25", "M35 45 C39 38 44 31 50 25"])
                         + "".join(line(d, 0.7, "#fde4d6") for d in ["M17 44 C20 38 24 33 30 28", "M31 46 C35 39 41 32 47 25"])
                         + blush(40, 42, 14, 6, "#d8603a", 0.5) + f'<path d="M9 40 C11 46 20 50 30 48 C51 44 57 30 55 22" fill="none" stroke="#9aa4ac" stroke-width="2.4"/>')
     + hl_e(30, 27, 8, 1.6, -22))
SHELL = "M12 52 C8 38 20 16 34 12 C44 10 52 18 48 28 C42 42 28 54 12 52Z"
draw("mejillon", blob(SHELL, "#2e2a44", "".join(soft(f"M{14 + i} {50 - i * 0.6} C{12 + i * 0.6} {38 - i} {22 + i * 0.4} {20 + i * 0.3} {34 - i * 0.2} {15 + i * 0.4}", "#6a6488", 1, 0.6) for i in range(0, 18, 4)))
     + p("M16 48 C14 38 23 22 33 18 C40 16 45 21 43 28 C38 38 28 47 16 48Z", "#e8e2ec", 'stroke="none"')
     + blob("M19 45 C18 37 25 25 33 22 C38 21 41 24 39 30 C35 38 28 44 19 45Z", "#f29a4a", blush(26, 38, 8, 6, "#d8702a", 0.6)
            + soft("M21 42 C25 35 30 29 36 24", "#c8602a", 1.2, 0.7))
     + line("M16 48 C14 38 23 22 33 18", 1, "#a8a2b8"))
TENTACLES = ["M20 32 C15 41 9 43 7 50 C13 51 19 45 25 37Z", "M27 35 C25 45 20 51 21 58 C27 55 30 47 32 37Z",
             "M37 35 C39 45 44 51 43 58 C37 55 34 47 32 37Z", "M44 32 C49 41 55 43 57 50 C51 51 45 45 39 37Z"]
SUCKERS = [[(16, 44), (12, 47), (20, 40)], [(25, 47), (23, 52), (27, 42)], [(39, 47), (41, 52), (37, 42)], [(48, 44), (52, 47), (44, 40)]]
draw("pulpo", "".join(blob(d, "#c8566e", "".join(c(x, y, 1.3, "#f6d2d8", 'stroke="#a84058" stroke-width=".5"') for x, y in s)) for d, s in zip(TENTACLES, SUCKERS))
     + blob(ell(32, 24, 15, 14), "#c8566e", blush(26, 18, 8, 6, "#e88aa0", 0.6) + speckle(17, 10, 47, 38, 401, "#8a2a40", 25, 0.4, 0.9))
     + "".join(e(x, 27, 2.2, 1.6, "#e8a0b0", None, 'stroke="#8a2a40" stroke-width=".6"') + e(x, 27, 1.4, 0.5, "#2a1a1e", None, 'stroke="none"') for x in (26, 38))
     + hl_e(25, 17, 4, 2.2, -20))
# --- charcutería y quesos (también aquí: lo que se reconoce por su corte) -------------------------
CURED, CURED_FAT, RIND = "#a3262a", "#f6e6d8", "#c98546"
CHEESE, HOLE = "#f5c94a", "#d89a24"


def deli_slice(cx, cy, rx, ry, rot, meat, rim, veins, specks=None):
    """Una loncha de fiambre: borde más claro (la grasa o la piel), carne dentro y vetas."""
    t = f'transform="rotate({rot} {cx} {cy})"'
    body = e(cx, cy, rx, ry, rim, rot) + e(cx, cy, rx - 2.6, ry - 2.6, meat, None, f'stroke="none" {t}')
    body += f'<g {t}>' + "".join(line(f"M{cx - rx + 6} {cy + dy} C{cx - 4} {cy + dy - 3} {cx + 4} {cy + dy + 3} {cx + rx - 6} {cy + dy}", 1, veins) for dy in (-3, 2.5)) + "</g>"
    if specks:
        body += dots(specks, "#8a6a5a", 0.7)
    return body


draw("lonchas", deli_slice(24, 27, 18, 12, -12, "#ee9d98", "#f8d2c8", "#f6bcb4")
     + deli_slice(31, 34, 18, 12, -4, "#ee9d98", "#f8d2c8", "#f6bcb4")
     + deli_slice(38, 42, 18, 12, 6, "#ee9d98", "#f8d2c8", "#f6bcb4") + hl_e(33, 38, 7, 1.6, 2))
draw("lonchas-pavo", deli_slice(24, 27, 18, 12, -12, "#f1cdb9", "#f8e5d8", "#f7dccd")
     + deli_slice(31, 34, 18, 12, -4, "#f1cdb9", "#f8e5d8", "#f7dccd")
     + deli_slice(38, 42, 18, 12, 6, "#f1cdb9", "#f8e5d8", "#f7dccd", [(32, 40), (40, 44), (45, 39), (35, 46)])
     + hl_e(33, 38, 7, 1.6, 2))


def cheese_slice(x, y, rot, holes=()):
    """Una loncha de queso: cuadrada, de esquinas apenas redondeadas, con sus agujeros."""
    t = f'transform="rotate({rot} {x + 15} {y + 15})"'
    body = r(x, y, 30, 30, 2.5, CHEESE, t)
    for hx, hy, hr in holes:
        body += f'<g {t}>' + c(x + hx, y + hy, hr, HOLE, 'stroke="none"') + c(x + hx - hr * 0.25, y + hy - hr * 0.3, hr * 0.6, "#e8b23a", 'stroke="none"') + "</g>"
    return body


draw("lonchas-queso", cheese_slice(10, 22, -16) + cheese_slice(16, 18, -5)
     + cheese_slice(22, 14, 7, [(7, 8, 2.6), (21, 6, 1.8), (17, 18, 3.2), (6, 22, 1.6), (25, 24, 2.2), (12, 27, 1.2)])
     + hl("M26 16 L46 19 L45.5 21 L25.5 18Z"))

LEG = "M12 47 C6 37 12 23 26 19 C34 17 42 18 47 15 L51 12 C53 11 55 13 54 15 L51 19 C53 30 47 44 35 50 C26 55 16 54 12 47Z"
draw("jamon", blob(LEG, RIND, line("M20 24 C30 21 40 21 48 17", 1.2, "#e3a96a") + line("M30 46 C38 42 44 36 48 28", 1.2, "#a86a32"))
     # la pezuña, la cuerda y el corte: carne curada con su grasa alrededor y sus vetas
     + p("M50 12 L54 6 L60 8 L56 14Z", BLACK) + line("M45 13 L50 19 M47 12 L52 18", 2.6, INK) + line("M45 13 L50 19 M47 12 L52 18", 1.2, "#efe2c4")
     + e(20, 41, 11, 8.5, CURED_FAT, -35) + e(20, 41, 8.3, 6, CURED, None, 'stroke="none" transform="rotate(-35 20 41)"')
     + marbling(["M14 44 C17 41 20 44 24 40", "M17 38 C20 36 22 39 25 37"], "#f3cfc4", 0.9) + hl_e(30, 24, 8, 2.2, -22))

WEDGE_TOP, WEDGE_FRONT = "M6 38 L44 18 L58 28Z", "M6 38 L58 28 L58 46 L6 54Z"
draw("queso",
     blob(WEDGE_FRONT, "#f2c23e",
          "".join(c(x, y, rr, HOLE, 'stroke="none"') + c(x - rr * 0.25, y - rr * 0.3, rr * 0.55, "#e4ad32", 'stroke="none"')
                  for x, y, rr in [(18, 46, 2.6), (30, 42.5, 3.2), (44, 41, 2.4), (37, 49, 1.8), (25, 53, 2.4), (52, 36, 1.8)])
          + p("M53 28 L58 28 L58 46 L53 46.8Z", "#d98b2b", 'stroke="none"'))
     + blob(WEDGE_TOP, "#f8d96a", e(28, 30, 2.6, 1.3, HOLE, None, 'stroke="none"') + e(41, 25, 2, 1, HOLE, None, 'stroke="none"')
            + p("M44 18 L58 28 L53.5 28.8 L41 20Z", "#e09a35", 'stroke="none"'))
     + hl("M12 36 L40 21 L42 22 L14 37Z"))

FRESH_SIDE = "M10 30 L10 46 C10 50 20 53 32 53 C44 53 54 50 54 46 L54 30Z"
weave = "".join(line(f"M{x} {y} L{x + 2.5} {y + 3}" if (x // 4 + y // 5) % 2 else f"M{x + 2.5} {y} L{x} {y + 3}", 1, "#d8d0c3")
                for x in range(11, 54, 4) for y in (33, 38, 43, 48))
draw("queso-fresco", blob(FRESH_SIDE, "#fbf9f4", weave) + e(32, 30, 22, 7, "#fffdf8")
     + inside(ell(32, 30, 22, 7), dots([(22, 29), (29, 31), (37, 28), (43, 31), (31, 27)], "#ebe4d8", 0.8))
     + hl("M14 34 L17 34 L17 47 L14 46Z"))

draw("mozzarella", e(32, 54, 18, 3.5, "#f3eee6") + c(32, 38, 18, "#fdfcf9")
     + p("M27 21 C26 15 34 12 37 17 C36 21 30 22 27 21Z", "#fdfcf9")
     + line("M20 44 C26 48 38 48 44 44 M24 30 C28 27 33 27 37 29", 1.2, "#ddd5cd") + hl_e(24, 31, 4.5, 7.5, 30))

CHORIZO = "M12 45 C8 27 20 12 34 12 C48 12 58 25 54 43 L46 41 C49 29 42 20 34 20 C25 20 18 29 20 44Z"
draw("chorizo",
     blob(CHORIZO, "#b33a2a",
          dots([(16, 32), (22, 22), (30, 16), (40, 15), (48, 21), (52, 31), (18, 40), (50, 38), (27, 18), (44, 17)], "#f2d6c4", 1.1)
          + dots([(19, 27), (25, 17), (36, 14), (46, 18), (51, 26), (16, 37), (52, 35)], "#7f2318", 0.9)
          + line("M15 33 C17 24 24 16 34 15 C44 15 51 23 52 32", 1, "#d9654f"))
     + line("M16 45 L15 52 M50 42 L52 49", 2.8, INK) + line("M16 45 L15 52 M50 42 L52 49", 1.3, "#efe2c4")
     + hl("M17 28 C20 20 26 16 33 15.5 L33 17 C27 18 22 22 19 29Z"))

FUET = "M12 26 L46 26 C50 26 52 29 52 32.5 C52 36 50 39 46 39 L12 39 C8 39 6 36 6 32.5 C6 29 8 26 12 26Z"
draw("fuet", '<g transform="rotate(-18 32 32)">'
     + blob(FUET, "#ede6dc",
            "".join(e(x, y, rx, 1.6, "#d9d0c4", None, 'stroke="none"') for x, y, rx in [(16, 30, 3), (26, 35, 4), (36, 29, 3.5), (43, 35, 2.5)])
            + "".join(line(f"M{x} 26 L{x + 6} 39", 0.7, "#c9bfb2") for x in range(8, 50, 5)))
     + e(50.5, 32.5, 3.4, 6.2, "#b34f47") + dots([(50, 30), (51.5, 33), (49.5, 35.5)], "#f3dcd2", 0.9)
     + line("M6 32.5 L1 29 M6 32.5 L1 36", 1.4) + "</g>")

LOMO = "M10 21 L40 21 C46 21 48 26 48 31 C48 36 46 41 40 41 L10 41 C6 41 4 36 4 31 C4 26 6 21 10 21Z"
draw("lomo-embuchado",
     blob(LOMO, "#8e2f25", "".join(line(f"M{x} 21 L{x + 10} 41", 0.9, "#e9d5b8") + line(f"M{x + 10} 21 L{x} 41", 0.9, "#e9d5b8") for x in range(2, 48, 8)))
     + e(51, 40, 8, 9.5, CURED_FAT) + e(51, 40, 6.2, 7.6, "#a3262a", None, 'stroke="none"')
     + e(42, 47, 8, 9.5, CURED_FAT) + e(42, 47, 6.2, 7.6, "#a3262a", None, 'stroke="none"')
     + marbling(["M38 46 C40 44 43 48 46 45", "M47 39 C49 37 52 41 55 38"], "#f0c7bd", 0.9) + hl("M10 24 L38 24 L38 26.5 L10 26.5Z"))

BACON = "M7 {a} C15 {b} 22 {c} 30 {a} C38 {b} 45 {c} 57 {d} L57 {e} C45 {f} 38 {g} 30 {h} C22 {f} 15 {g} 7 {h}Z"
for dy in (0, 18):
    d = BACON.format(a=17 + dy, b=11 + dy, c=23 + dy, d=15 + dy, e=28 + dy, f=36 + dy, g=24 + dy, h=30 + dy)
    mid = f"M7 {23.5 + dy} C15 {17.5 + dy} 22 {29.5 + dy} 30 {23.5 + dy} C38 {17.5 + dy} 45 {29.5 + dy} 57 {21.5 + dy}"
    DRAWINGS.setdefault("bacon", "")
    DRAWINGS["bacon"] += blob(d, "#c9554b", f'<path d="{mid}" fill="none" stroke="#f5dfcf" stroke-width="4"/>'
                              + f'<path d="{mid}" fill="none" stroke="#f0b4a6" stroke-width="1" transform="translate(0 -4.5)"/>')

LINK = "M8 22 C8 17 12 15 18 16 L44 19 C52 20 56 23 55 28 C54 33 49 33 43 32 L17 29 C11 28 8 27 8 22Z"
draw("salchichas", blob(LINK, "#e8967a", line("M12 19 L44 22", 1.6, "#f6c3ae"))
     + f'<g transform="translate(0 16)">' + blob(LINK, "#e8967a", line("M12 19 L44 22", 1.6, "#f6c3ae")) + "</g>"
     + p("M55 27 C59 30 59 37 55 41", "none") + line("M8 22 L5 21 M8 38 L5 37", 1.6))

# --- lácteos y huevos ---------------------------------------------------------------------------
draw("leche", brick(BLUE, p("M28 35 C25 39 24 42 24 43.5 C24 46 26 47 28 47 C30 47 32 46 32 43.5 C32 42 31 39 28 35Z", WHITE)))
draw("bebida-vegetal", brick("#d9b57a", leaf(22, 43, -40, GREEN_D, 1.0)))
draw("bebida-soja", brick(GREEN_L, e(28, 40, 3.5, 5, "#f3e3a8")))
draw("nata", brick("#f3e0a0", p("M23 44 C23 37 33 37 33 44Z", WHITE)))
draw("caldo", brick("#e9a23b", line("M23 36 C25 34 27 38 29 36 M27 36 C29 34 31 38 33 36", 1.4)))
draw("zumo-naranja", brick(ORANGE, c(28, 40, 5.5, "#f8c070")))
draw("zumo-pina", brick(YELLOW, e(28, 41, 4, 5.5, "#e9b43f")))
def egg(x, y, seed):
    return (e(x, y, 7.5, 9.5, "#e8c49a") + inside(ell(x, y, 7.5, 9.5), blush(x + 3, y + 4, 6, 7, "#b8845a", 0.5) + speckle(x - 8, y - 10, x + 8, y + 10, seed, "#a8724a", 10, 0.3, 0.6, 0.8))
            + hl_e(x - 2.5, y - 4, 1.6, 2.8, -20))
CARTON = "M6 34 L58 34 L54 54 L10 54Z"
draw("huevos", egg(20, 30, 411) + egg(32, 28, 412) + egg(44, 30, 413)
     + blob(CARTON, "#c8bcae", "".join(soft(f"M{x} 34 C{x - 2} 42 {x - 1} 48 {x} 54", "#8a7e70", 1.2, 0.6) for x in (19, 32, 45))
            + speckle(6, 34, 58, 54, 414, "#a89c8e", 50, 0.3, 0.7))
     + p("M6 34 L58 34 L57.4 37 L6.6 37Z", "#d8ccbe", 'stroke="none"'))
draw("yogur", yogurt("#c9a7e0"))
draw("yogur-fresa", yogurt(PINK) + c(32, 38.5, 3.5, RED, 'stroke-width="1.6"'))
draw("natillas", yogurt(YELLOW) + c(32, 38.5, 3.5, "#e0b35a", 'stroke-width="1.6"'))
draw("kefir", beer(WHITE, "#c9a7e0").replace("#e3c15a", BLUE))
draw("flan", e(32, 53, 24, 5, WHITE) + p("M16 51 L22 25 L42 25 L48 51Z", "#f2c35a") + e(32, 25, 10, 3.2, CARAMEL)
     + p("M24 26 C23 32 26 32 26 27 M38 26 C38 34 41 33 40 27", CARAMEL, 'stroke-width="1.4"') + hl("M24 32 L27 32 L24 48 L21 48Z"))
draw("mantequilla", p("M8 33 L33 23 L55 31 L30 41Z", "#f7e08a") + p("M8 33 L30 41 L30 52 L8 44Z", "#f2d46b") + p("M30 41 L55 31 L55 42 L30 52Z", "#e9c657")
     + p("M36 38.5 L55 31 L55 42 L36 49.5Z", WHITE))

# --- panadería y bollería -----------------------------------------------------------------------
BAGUETTE = "M8 47 C5 41 40 14 50 14 C58 14 58 22 56 25 C50 33 18 54 13 53 C10 52 9 50 8 47Z"
draw("baguette", blob(BAGUETTE, "#d6913e", blush(30, 30, 20, 8, "#f2c27a", 0.6) + speckle(6, 14, 58, 54, 421, "#ffffff", 40, 0.3, 0.8, 0.6)
                          + "".join(p(f"M{x} {y} C{x + 3} {y - 4} {x + 7} {y - 5} {x + 9} {y - 3} C{x + 6} {y - 1} {x + 3} {y + 1} {x} {y}Z", "#f2d29a", 'stroke="#a8601e" stroke-width=".9"')
                                    for x, y in [(15, 46), (24, 39), (33, 32), (42, 25)]))
     + hl("M14 44 C22 36 36 26 46 19 L47 20.5 C37 28 23 38 15 46Z"))
draw("pan-molde", blob("M12 53 L12 31 C8 25 13 14 32 14 C51 14 56 25 52 31 L52 53Z", "#c8782a", blush(32, 18, 18, 5, "#e8a05a", 0.6))
     + p("M15 51 L15 32 C12 27 16 18 32 18 C48 18 52 27 49 32 L49 51Z", "#f6e8c8", 'stroke="none"')
     + inside("M15 51 L15 32 C12 27 16 18 32 18 C48 18 52 27 49 32 L49 51Z", speckle(15, 18, 49, 51, 431, "#e0c898", 90, 0.4, 1.1) + speckle(15, 18, 49, 51, 432, "#ffffff", 40, 0.4, 0.9)))
CROISSANT = "M6 44 C8 34 16 26 26 24 C30 18 34 18 38 24 C48 26 56 34 58 44 C52 46 46 42 42 40 C40 44 36 46 32 46 C28 46 24 44 22 40 C18 42 12 46 6 44Z"
draw("croissant", blob(CROISSANT, "#d88a32", "".join(soft(d, "#8a4a14", 1.6, 0.7) for d in ["M22 40 C22 32 26 26 30 24", "M42 40 C42 32 38 26 34 24", "M14 42 C16 36 20 30 26 26", "M50 42 C48 36 44 30 38 26"])
                            + blush(32, 30, 12, 8, "#f6c27a", 0.7) + speckle(6, 18, 58, 46, 441, "#fff0c8", 25, 0.3, 0.6))
     + hl_e(30, 27, 5, 1.6, -5))
draw("magdalena", blob("M15 37 L49 37 L45 56 L19 56Z", "#f2ece0", "".join(line(f"M{x} 37 L{x + (32 - x) * 0.12:.1f} 56", 0.8, "#c8bca8") for x in range(17, 49, 3)))
     + blob("M12 38 C10 26 20 16 32 16 C44 16 54 26 52 38 C46 40 18 40 12 38Z", "#e09a3a", blush(30, 22, 14, 7, "#f6c87a", 0.7) + speckle(11, 16, 53, 40, 451, "#ffffff", 50, 0.4, 0.9, 0.9)))
draw("bizcocho", p("M9 29 C13 19 51 19 55 29Z", CRUST) + r(9, 29, 46, 22, 2, "#f1c76e")
     + dots([(18, 37), (28, 42), (40, 36), (48, 44), (22, 46)], "#e0ad4f", 1.4) + hl("M13 31 L17 31 L17 48 L13 48Z"))
draw("tortilla-trigo", c(27, 31, 19, "#f3ddaa") + c(37, 37, 19, "#f0d59c")
     + dots([(30, 30), (42, 34), (36, 44), (45, 44), (27, 40), (39, 27)], "#cf9d5a", 1.8))
draw("tostadas", p("M14 55 L14 27 C9 25 9 14 19 12 C25 10 29 14 32 14 C35 14 39 10 45 12 C55 14 55 25 50 27 L50 55Z", CRUST)
     + p("M18 51 L18 25 C15 23 15 17 21 16 C26 15 29 18 32 18 C35 18 38 15 43 16 C49 17 49 23 46 25 L46 51Z", "#ecc27e", 'stroke="none"'))
draw("picos", "".join(r(x, 10, 8, 44, 4, BREAD, f'transform="rotate({rot} {x + 4} 32)"') for x, rot in [(16, -14), (28, 0), (40, 14)])
     + dots([(31, 18), (33, 28), (31, 38), (33, 47)], "#c88743", 1.2))

# --- despensa -----------------------------------------------------------------------------------
draw("aceite", bottle("#cfc24a", GREEN_D, CREAM, e(32, 41.5, 4, 5, GREEN, -20)))
draw("aceite-girasol", bottle("#f2d24c", YELLOW, WHITE, c(32, 41.5, 4.5, "#f6cf4b") + c(32, 41.5, 2, BROWN, 'stroke="none"')))
draw("vinagre", bottle("#7a3b2f", BLACK, CREAM))
draw("aceitunas", jar(GREEN_L, GREEN_D, "".join(e(x, y, 4, 3, "#8c9a3c") for x, y in [(23, 34), (32, 38), (41, 34), (26, 46), (38, 46)])))
draw("pepinillos", jar("#c7d98a", RED_D, "".join(r(x, 30, 6, 20, 3, "#7ba34a") for x in (21, 29, 37))))
draw("mermelada", jar(RED, RED_D, label=CREAM))
draw("miel", jar("#f2b53a", CARAMEL, p("M14 20 C14 26 18 26 18 22 C18 28 22 28 22 21Z", "#f2b53a"), CREAM))
draw("crema-cacao", jar(CHOC, RED, label=WHITE))
draw("esparragos", jar("#eef0d6", GREEN_D, "".join(r(x, 26, 5, 27, 2.5, "#f6f1dc") for x in (20, 27, 34, 41))))
draw("maiz", can(YELLOW, dots([(26, 33), (30, 36), (34, 33), (38, 36), (28, 40), (36, 40), (32, 30)], "#e9a92b", 2)))
draw("tomate-lata", can(RED, c(32, 35, 6.5, "#f07a62") + p("M29 29 L32 27 L35 29", GREEN)))
draw("lata-atun", r(9, 30, 46, 16, 6, SILVER) + r(9, 34, 46, 9, 0, BLUE) + e(32, 30, 23, 6, SILVER) + e(32, 30, 18, 3.5, "#c3cad0")
     + hl("M13 33 L17 33 L17 44 L13 44Z"))
draw("lata-sardinas", r(7, 20, 50, 28, 9, SILVER) + r(11, 24, 42, 20, 6, FISH_B) + p("M18 34 C22 29 32 28 40 33 L46 29 L45 34 L46 39 L40 35 C32 40 22 39 18 34Z", WHITE)
     + p("M50 20 C56 14 60 18 56 22", "none"))
draw("arroz", bag(WHITE, GLASS, dots([(25, 33), (31, 30), (37, 35), (28, 39), (35, 41), (40, 30), (24, 41)], "#e0d8c8", 1.5)
                                     .replace('r="1.5"', 'r="1.6"')) + r(20, 48, 24, 4, 1, RED, 'stroke="none"'))
draw("harina", bag("#f4efe6", None, r(20, 26, 24, 18, 2, WHITE) + line("M32 41 L32 29 M32 32 L28 29 M32 32 L36 29 M32 37 L28 34 M32 37 L36 34", 1.6, CARAMEL)))
draw("azucar", bag(WHITE, None, r(23, 30, 8, 8, 1.5, "#f2f2f2") + r(33, 30, 8, 8, 1.5, "#f2f2f2") + r(28, 39, 8, 8, 1.5, "#f2f2f2")
                   + r(18, 50, 28, 3, 1, BLUE, 'stroke="none"')))
draw("sal", r(22, 10, 20, 12, 5, SILVER) + dots([(28, 14), (32, 16), (36, 14)], INK, 1) + r(20, 22, 24, 34, 5, GLASS)
     + r(22, 30, 20, 23, 3, WHITE, 'stroke="none"') + hl("M23 25 L26 25 L26 52 L23 52Z"))
draw("legumbres", bag("#d9b98a", GLASS, "".join(e(x, y, 3.2, 2.4, "#b06a4a", None, 'stroke-width="1.2"') for x, y in [(25, 32), (32, 36), (39, 31), (27, 40), (36, 42), (32, 29)])))
draw("garbanzos", bag("#e8c27a", GLASS, "".join(c(x, y, 3, "#e9c88d", 'stroke-width="1.2"') for x, y in [(25, 32), (32, 36), (39, 31), (27, 40), (36, 42), (32, 29)])))
draw("lentejas", bag("#c99a5a", GLASS, "".join(e(x, y, 2.6, 1.8, "#8a6a3a", None, 'stroke-width="1"') for x, y in [(25, 32), (31, 35), (37, 31), (27, 40), (35, 41), (32, 29), (40, 38), (23, 37)])))
draw("cuscus", bag("#f2d58a", GLASS, dots([(24 + (i % 6) * 3.5, 30 + (i // 6) * 3.5) for i in range(24)], "#e3b54f", 1.1)))
draw("espaguetis", r(25, 6, 14, 52, 3, "#f3d58a") + line("M28 8 L28 56 M31 8 L31 56 M34 8 L34 56 M37 8 L37 56", 1.2, "#d9b25a")
     + r(22, 26, 20, 12, 2, BLUE) + hl("M26.5 40 L28 40 L28 54 L26.5 54Z"))
draw("macarrones", "".join(r(x, y, 8, 22, 4, "#f3d58a", f'transform="rotate({rot} {x + 4} {y + 11})"') + e(x + 4, y + 2, 3, 1.6, "#d9b25a", rot)
                           for x, y, rot in [(14, 18, -30), (28, 14, 10), (40, 22, 35), (22, 32, 60), (34, 34, -20)]))
draw("lasana", "".join(p(f"M10 {y} C16 {y-3} 20 {y+3} 26 {y} C32 {y-3} 36 {y+3} 42 {y} C48 {y-3} 52 {y+3} 54 {y} L54 {y+8} L10 {y+8}Z", "#f3d58a")
                       for y in (18, 30, 42)))
draw("tomate-frito", brick(RED, c(28, 40, 5.5, "#f07a62") + p("M25.5 35.5 L28 34 L30.5 35.5", GREEN)))
draw("especias-rojo", small_jar("#c8442c", RED))
draw("especias-verde", small_jar("#7f9a4a", GREEN_D))
draw("especias-marron", small_jar("#a0703e", BROWN_D))
draw("especias-negro", small_jar("#3a3438", BLACK))
draw("ketchup", p("M26 17 L30 5 L34 5 L38 17Z", RED_D) + p("M19 23 C19 17 45 17 45 23 L47 53 C47 57 17 57 17 53Z", RED)
     + r(19, 32, 26, 12, 2, WHITE) + c(32, 38, 3.5, RED, 'stroke-width="1.4"') + hl("M21.5 24 L24.5 24 L23.5 51 L20.5 51Z"))
draw("mayonesa", p("M26 17 L30 5 L34 5 L38 17Z", BLUE) + p("M19 23 C19 17 45 17 45 23 L47 53 C47 57 17 57 17 53Z", "#f6ecc4")
     + r(19, 32, 26, 12, 2, BLUE) + hl("M21.5 24 L24.5 24 L23.5 51 L20.5 51Z"))
draw("mostaza", p("M26 17 L30 5 L34 5 L38 17Z", RED) + p("M19 23 C19 17 45 17 45 23 L47 53 C47 57 17 57 17 53Z", YELLOW)
     + r(19, 32, 26, 12, 2, WHITE) + hl("M21.5 24 L24.5 24 L23.5 51 L20.5 51Z"))
draw("almendras", "".join(e(x, y, 7, 11, "#c68a55", rot) + line(f"M{x} {y - 6} C{x - 2} {y - 2} {x - 2} {y + 2} {x} {y + 6}", 1.2, "#a06a3a")
                          for x, y, rot in [(22, 30, -25), (40, 28, 20), (31, 44, 70)]))
draw("nueces", c(32, 34, 19, "#c9965e") + line("M32 15 C29 22 35 28 31 34 C27 40 34 46 32 53", 2)
     + line("M22 24 C25 27 22 31 25 34 M42 24 C39 27 42 31 39 34 M21 42 C24 40 26 44 28 41 M43 42 C40 40 38 44 36 41", 1.4, "#9c6a3a"))
draw("patatas-fritas", p("M14 8 L50 8 L47 34 L50 58 L14 58 L17 34Z", YELLOW) + line("M14 13 L50 13 M14 53 L50 53", 1.6, RED)
     + e(26, 33, 7, 5, "#f8e7a0", -15) + e(37, 37, 7, 5, "#f8e7a0", 20) + e(32, 27, 6, 4, "#f8e7a0", 5))
draw("frutos-secos", e(22, 38, 8, 12, "#c68a55", -25) + c(40, 34, 13, "#c9965e") + line("M40 21 C38 26 42 30 39 34 C36 38 41 42 40 47", 1.6)
     + c(24, 22, 6, "#e3c08a"))
draw("levadura", r(14, 18, 36, 28, 3, "#f2d58a") + line("M14 22 L50 22 M14 42 L50 42", 1.4, "#c99a3a") + c(32, 32, 5.5, WHITE))

# --- desayuno y dulces --------------------------------------------------------------------------
draw("cafe", bag(BROWN_D, None, e(32, 36, 7, 10, "#b07a4a", 20) + line("M30 27 C35 32 29 40 34 45", 1.6), fold=True))
draw("capsulas", "".join(p(f"M{x} {y} L{x + 16} {y} L{x + 13} {y + 15} L{x + 3} {y + 15}Z", col) + e(x + 8, y, 8, 2.4, SILVER)
                         for x, y, col in [(10, 30, "#b5423a"), (36, 30, "#5e93d6"), (23, 14, "#c9a23a")]))
draw("cafe-soluble", jar(CHOC, RED, label=CREAM))
draw("te", p("M14 28 L46 28 L42 51 C41 55 19 55 18 51Z", WHITE) + p("M45 32 C54 32 54 44 43 44", "none")
     + e(30, 28, 16, 3, "#c98a45") + line("M38 28 L46 14", 1.4) + r(43, 8, 9, 9, 1.5, GREEN, 'transform="rotate(25 47 12)"'))
draw("manzanilla", p("M14 28 L46 28 L42 51 C41 55 19 55 18 51Z", WHITE) + p("M45 32 C54 32 54 44 43 44", "none")
     + e(30, 28, 16, 3, "#f0d47a") + line("M38 28 L46 14", 1.4) + r(43, 8, 9, 9, 1.5, YELLOW, 'transform="rotate(25 47 12)"'))
draw("cereales", box("#f2a83b", "#d98b26", c(29, 38, 11, WHITE) + p("M19 38 L39 38 C39 46 19 46 19 38Z", BLUE_L)
                     + dots([(24, 36), (29, 35), (34, 36), (27, 33), (32, 33)], "#d98b26", 2)))
def cookie(x, y, rr, seed):
    return blob(ell(x, y, rr, rr * 0.92), "#d9a15a", speckle(x - rr, y - rr, x + rr, y + rr, seed, "#b87a3a", 25, 0.3, 0.7)
                + "".join(e(x + dx, y + dy, 2, 1.6, "#4a2614", 0, 'stroke="none"') for dx, dy in [(-5, -4), (4, -6), (6, 3), (-3, 5), (0, 0), (-8, 2)][:int(rr / 2)]))
draw("galletas", cookie(25, 38, 14, 461) + cookie(41, 30, 14, 462))
draw("chocolate", r(15, 10, 34, 46, 3, "#5a3220") + "".join(r(x, y, 9.4, 9.4, 1.2, "#6e3e28", 'stroke="#3e2014" stroke-width=".8"') for x in (18.3, 29.3) for y in (13, 23.6))
     + p("M14 33 L50 31 L50 57 L14 57Z", "#c8372d") + p("M14 33 L50 31 L50 35 L14 37Z", "#d8dde2", 'stroke="none"')
     + printed(19, 44, 26, "#ffffff") + hl("M17 13 L19 13 L19 30 L17 30Z"))
draw("turron", p("M8 30 L32 22 L56 28 L32 36Z", "#f0dcb2") + p("M8 30 L32 36 L32 50 L8 44Z", "#e9d3a8") + p("M32 36 L56 28 L56 42 L32 50Z", "#dcc296")
     + "".join(e(x, y, 2.5, 1.5, "#c68a55", rot) for x, y, rot in [(16, 39, 20), (24, 43, -10), (42, 40, 15), (50, 36, -20), (28, 28, 0)]))
draw("cacao", can("#7a4a2e", c(32, 35, 6, "#c9965e"), "#c77b2e"))

# --- congelados ---------------------------------------------------------------------------------
draw("helado", p("M21 34 L32 59 L43 34Z", BREAD) + line("M25 39 L37 51 M29 35 L40 46 M39 39 L27 51 M35 35 L24 46")
     + p("M19 35 C14 33 14 26 19 24 C18 17 25 12 32 14 C39 12 46 17 45 24 C50 26 50 33 45 35Z", PINK_L)
     + line("M24 29 C27 26 31 27 33 24") + c(32, 9, 2.8, RED) + line("M32 9 C33 6 35 5 37 5"))
draw("hielo", r(10, 26, 24, 24, 5, BLUE_L, 'transform="rotate(-12 22 38)"') + r(30, 14, 24, 24, 5, "#d5ebfa", 'transform="rotate(10 42 26)"')
     + hl("M15 31 L22 30 L21 33 L15.5 34Z") + hl("M35 19 L42 20 L41.5 23 L35 22Z"))
draw("pizza", p("M32 57 L9 15 C21 8 43 8 55 15Z", "#f2c35a") + p("M9 15 C21 8 43 8 55 15 L52 21 C40 15 24 15 12 21Z", CRUST)
     + c(30, 27, 4.5, RED) + c(39, 33, 4, RED) + c(29, 40, 4, RED) + dots([(23, 25), (35, 22), (33, 48)], GREEN_D, 1.4))
draw("fritas", "".join(r(x, y, 6, 26, 1.5, YELLOW, f'transform="rotate({rot} {x + 3} {y + 13})"') for x, y, rot in
                       [(18, 10, -12), (25, 6, -4), (32, 8, 6), (39, 11, 14), (29, 12, 0)])
     + p("M15 30 L49 30 L45 57 L19 57Z", RED) + p("M24 30 C24 38 40 38 40 30", "none", f'stroke="{WHITE}" stroke-width="2"'))
draw("croquetas", "".join(r(x, y, 26, 12, 6, "#d9953f", f'transform="rotate({rot} {x + 13} {y + 6})"') + dots([(x + 7, y + 4), (x + 14, y + 7), (x + 20, y + 4)], "#a8652a", 1.2)
                          for x, y, rot in [(8, 36, -8), (30, 38, 10), (19, 21, 4)]))
draw("varitas", "".join(r(x, y, 34, 9, 3, "#e3a44a", f'transform="rotate({rot} {x + 17} {y + 4.5})"') + dots([(x + 8, y + 4), (x + 18, y + 5), (x + 27, y + 4)], "#b0702a", 1.1)
                        for x, y, rot in [(12, 18, -6), (16, 30, 0), (12, 42, 6)]))
draw("congelado", bag(BLUE_L, None, line("M32 24 L32 44 M23 29 L41 39 M23 39 L41 29", 2, WHITE)
                      + dots([(22, 48), (28, 50), (36, 49), (42, 47)], GREEN, 2.2) + dots([(25, 46), (39, 51)], ORANGE, 2.2)))
draw("lasana-bandeja", r(8, 22, 48, 30, 4, SILVER) + r(11, 25, 42, 24, 2, "#e2a24a")
     + line("M11 33 L53 33 M11 41 L53 41", 2, RED) + dots([(18, 28), (30, 29), (44, 27)], "#c87a2a", 1.8))
draw("empanado", r(8, 26, 48, 24, 8, "#d9953f") + r(8, 18, 48, 22, 8, "#e3a44a") + p("M14 38 C20 35 26 40 32 37 C38 34 44 39 50 36 L50 40 L14 41Z", "#f7d768", 'stroke-width="1.6"')
     + dots([(18, 24), (28, 27), (40, 23), (46, 30), (22, 31), (36, 30)], "#a8652a", 1.4))

# --- bebidas ------------------------------------------------------------------------------------
draw("agua", water(BLUE_L, BLUE))
draw("agua-gas", water(BLUE_L, GREEN_D, bubbles=True))
draw("isotonica", water("#8fd0e6", WHITE))
draw("cola", soda("#b5302a", p("M19 32 C26 28 36 38 45 32 L45 36 C36 42 26 32 19 36Z", WHITE)))
draw("refresco-limon", soda(YELLOW, c(32, 33, 6, "#f8e27a") + leaf(33, 27, -40, GREEN)))
draw("tonica", soda("#e8eef0", r(19, 26, 26, 14, 0, BLUE) + dots([(26, 46), (34, 48), (38, 44)], BLUE_L, 1.8)))
draw("cerveza", beer("#8a4e22", CREAM))
draw("cerveza-sin", beer("#8a4e22", BLUE_L))
draw("vino-tinto", wine("#5a2233", CREAM, RED_D))
draw("vino-blanco", wine("#bfd38a", CREAM, "#e3c15a"))
draw("cava", wine("#3b5b3a", CREAM, "#e3c15a").replace(r(28, 3, 8, 8, 1.5, "#e3c15a"), p("M27 3 L37 3 L37 20 L27 20Z", "#e3c15a")))
draw("horchata", glass_drink("#f4ecd9"))
draw("gazpacho", glass_drink("#e0603f") + leaf(44, 12, 210, GREEN, 0.9))

# --- limpieza -----------------------------------------------------------------------------------
draw("detergente", jug(BLUE))
draw("suavizante", jug("#e9a3c9"))
draw("friegasuelos", jug("#f2c94c"))
draw("lejia", jug(WHITE, RED, BLUE_L))
draw("lavavajillas", slim(GREEN, WHITE))
draw("limpiacristales", spray(BLUE_L))
draw("multiusos", spray(GREEN_L))
draw("quitagrasas", spray(ORANGE))
draw("ambientador", aerosol(LILAC, WHITE))
draw("estropajo", r(10, 30, 44, 20, 4, YELLOW) + r(10, 22, 44, 9, 2, GREEN_D) + dots([(18, 38), (26, 43), (34, 37), (42, 43), (48, 37), (22, 46)], "#e3b23a", 1.6))
draw("bayeta", p("M10 18 L50 14 L54 50 L14 54Z", BLUE) + line("M18 22 L46 19 M19 30 L47 27 M20 38 L48 35 M21 46 L49 43", 1.4, "#8bb6e6"))
draw("bolsas-basura", r(10, 18, 34, 30, 0, BLACK) + e(44, 33, 8, 15, "#5a5257") + e(44, 33, 3, 6, "#2a2428") + e(10, 33, 8, 15, BLACK)
     + p("M12 48 L12 58 L36 58 L40 48Z", BLACK))
draw("papel-cocina", roll(WHITE, "#f4f1f3"))
draw("papel-higienico", r(16, 14, 32, 40, 0, WHITE) + e(32, 14, 16, 5, "#f4f1f3") + e(32, 14, 6, 2, "#cfc8cd") + e(32, 54, 16, 5, WHITE)
     + line("M16 54 L16 14 M48 14 L48 54") + line("M16 28 L48 28 M16 42 L48 42", 1.2, "#d6d0d4") + hl("M19 18 L22 18 L22 52 L19 52Z"))
draw("aluminio", roll(SILVER, "#e9ecef"))
draw("film", roll("#e3f1f6", "#f2f9fc"))
draw("pastillas", box("#5e93d6", "#3f74b8", "".join(r(x, y, 10, 8, 2, WHITE) for x, y in [(17, 22), (30, 22), (17, 34), (30, 34)])))

# --- higiene y cuidado personal -----------------------------------------------------------------
draw("cepillo", p("M8 53 L40 21 L45 26 L13 58Z", BLUE) + p("M40 21 L48 13 L53 18 L45 26Z", WHITE) + line("M45 10 L54 19 M43 12 L52 21 M41 14 L50 23", 1.6))
draw("pasta-dientes", tube(WHITE, BLUE, RED))
draw("protector-solar", tube(ORANGE, WHITE, YELLOW))
draw("champu", shampoo("#7fb6d9"))
draw("gel", shampoo("#9dd3b0", GREEN_D))
draw("enjuague", r(23, 5, 18, 10, 3, WHITE) + p("M20 15 L44 15 L46 55 C46 57 44 58 42 58 L22 58 C20 58 18 57 18 55Z", "#5fb8a8")
     + r(18, 32, 28, 14, 2, WHITE) + hl("M21.5 19 L25 19 L25 53 L21.5 53Z"))
draw("crema", r(12, 32, 40, 22, 7, WHITE) + r(10, 24, 44, 10, 3, LILAC) + r(12, 38, 40, 9, 0, "#efe3f6") + hl("M16 36 L19 36 L19 51 L16 51Z"))
draw("jabon", r(27, 16, 10, 10, 1.5, WHITE) + p("M30 16 L30 10 L46 10 L46 14", "none") + r(17, 26, 30, 31, 7, PINK_P)
     + r(17, 36, 30, 12, 0, WHITE) + hl("M20.5 30 L24 30 L24 53 L20.5 53Z"))
draw("desodorante", r(21, 7, 22, 12, 5, WHITE) + r(21, 18, 22, 39, 6, "#a8c6e8") + r(21, 30, 22, 12, 0, WHITE) + hl("M24 21 L27.5 21 L27.5 53 L24 53Z"))
draw("maquinilla", p("M18 58 L34 26 L39 28.5 L23 60Z", "#5e93d6") + r(26, 12, 28, 12, 3, "#e9ecef", 'transform="rotate(25 40 18)"')
     + line("M30 14 L52 24", 1.6, "#8a8f95"))
draw("panuelos", r(9, 30, 46, 24, 3, BLUE_L) + p("M24 30 C22 19 29 14 34 19 C39 12 47 21 40 30Z", WHITE) + e(32, 30, 11, 2.5, "#9fc6e6", None, 'stroke-width="1.6"'))
draw("algodon", "".join(c(x, y, 10, WHITE) for x, y in [(22, 40), (42, 40), (32, 26)]) + dots([(19, 36), (38, 36), (29, 22)], "#e9e4e7", 2.2))
draw("bastoncillos", "".join(line(f"M{x1} {y1} L{x2} {y2}", 2.6, INK) + line(f"M{x1} {y1} L{x2} {y2}", 1.2, WHITE)
                             + e(x1, y1, 3.6, 5, WHITE, rot) + e(x2, y2, 3.6, 5, WHITE, rot)
                             for x1, y1, x2, y2, rot in [(14, 14, 48, 50, -43), (24, 10, 52, 40, -43)]))
draw("caja-higiene", box(PINK_P, "#e293a6", c(29, 32, 7, WHITE) + c(29, 32, 2.5, PINK_P, 'stroke="none"')))

# --- bebé y mascotas ----------------------------------------------------------------------------
draw("panal", p("M9 20 L55 20 L51 34 C47 50 17 50 13 34Z", WHITE) + r(7, 18, 11, 8, 2, BLUE_L) + r(46, 18, 11, 8, 2, BLUE_L)
     + line("M20 30 C26 34 38 34 44 30", 1.4, "#d6d0d4"))
draw("biberon", p("M26 17 C26 8 38 8 38 17Z", "#f2d6a8") + r(21, 16, 22, 7, 2, BLUE) + r(22, 23, 20, 33, 6, WHITE)
     + r(24, 33, 16, 20, 4, "#f6efe0", 'stroke="none"') + line("M36 30 L40 30 M36 37 L40 37 M36 44 L40 44", 1.3))
draw("potito", r(18, 14, 28, 8, 2.5, BLUE) + r(19, 22, 26, 34, 6, GLASS) + r(21, 28, 22, 26, 4, ORANGE, 'stroke="none"') + r(19, 34, 26, 11, 0, WHITE))
draw("toallitas", pack(BLUE_L, e(32, 30, 13, 6, WHITE) + p("M24 30 C26 24 38 24 40 30Z", "#f4f1f3")))
draw("comida-perro", bag("#b5734a", None, r(20, 27, 24, 18, 3, WHITE) + p("M25 33 C22 31 22 36 25 35 L39 37 C42 38 42 33 39 34Z", "#e3c08a")))
draw("comida-gato", bag(LILAC, None, r(20, 27, 24, 18, 3, WHITE) + p("M24 36 C27 31 34 31 37 35 L41 32 L40 36 L41 40 L37 37 C34 41 27 41 24 36Z", FISH_B)))
draw("arena", bag(GREY, None, r(20, 27, 24, 18, 3, WHITE) + c(32, 38, 3.5, "#9a9196", 'stroke="none"')
                  + dots([(27, 33), (31, 31.5), (35.5, 32), (38.5, 34.5)], "#9a9196", 1.8)))
draw("hueso", p("M18 26 C12 20 18 12 24 18 C26 12 34 14 32 22 L42 32 C48 30 52 38 46 40 C52 42 50 50 44 46 C42 52 34 50 36 44 L26 34 C20 36 14 30 18 26Z", CREAM))

# --- productos añadidos en V11 -----------------------------------------------------------------
import math as _m


def ring(cx, cy, rr, n, fn):
    """Coloca n cosas en círculo (semillas, gajos…) llamando a fn(x, y, ángulo)."""
    return "".join(fn(cx + rr * _m.cos(_m.radians(a)), cy + rr * _m.sin(_m.radians(a)), a) for a in [i * 360 / n for i in range(n)])


def glossy(x, y, rr):
    """Reflejo pequeño y nítido de algo brillante (una cereza, un arándano)."""
    return e(x - rr * 0.35, y - rr * 0.4, rr * 0.28, rr * 0.18, "#ffffff", -30, 'stroke="none" fill-opacity=".75"')


def berry(x, y, rr, color, bloom=None):
    b = c(x, y, rr, color)
    if bloom:
        b += inside(ell(x, y, rr, rr), blush(x, y, rr, rr, bloom, 0.45))
    return b + glossy(x, y, rr)


# Frutas y verduras
draw("cerezas", stem("M22 36 C24 24 30 14 36 9 M41 38 C40 26 38 16 36 9", 1.8) + vein_leaf(36, 10, -20, 1.1)
     + berry(21, 44, 9.5, "#a8141e") + inside(ell(21, 44, 9.5, 9.5), blush(26, 49, 8, 7, "#5a0810", 0.6))
     + berry(41, 46, 9.5, "#b81822") + inside(ell(41, 46, 9.5, 9.5), blush(46, 51, 8, 7, "#5a0810", 0.6)))

MANGO = "M14 40 C12 26 22 14 36 14 C48 14 54 24 52 36 C50 48 40 56 28 55 C20 54 15 48 14 40Z"
draw("mango", blob(MANGO, "#f2b23a", blush(42, 22, 14, 12, "#d9452f", 0.75) + blush(20, 48, 12, 10, "#8fb04a", 0.7)
                   + speckle(14, 14, 52, 55, 101, "#fff1b8", 30, 0.25, 0.5, 0.7))
     + stem("M37 15 C38 12 40 10 42 9", 2) + hl_e(24, 26, 3, 7, 30))

ARILS = [(36, 42), (41, 39), (46, 42), (50, 46), (38, 47), (43, 46), (48, 50), (41, 51), (35, 52), (46, 54)]
draw("granada", blob(ell(25, 33, 17, 16), "#b52a2a", blush(18, 26, 8, 7, "#e8704a", 0.6) + blush(32, 42, 12, 10, "#6e1214", 0.5))
     + p("M21 17 L23 12 L25 16 L27 11 L29 17Z", "#8e2020") + hl_e(17, 28, 2.4, 5, 30)
     + p("M28 44 C28 36 36 32 44 33 C52 34 58 40 57 47 C56 55 48 59 40 58 C32 57 28 51 28 44Z", "#b52a2a")
     + p("M31 44 C31 38 37 35 44 36 C51 37 55 42 54 47 C53 53 47 56 40 55 C34 54 31 50 31 44Z", "#f4dccb", 'stroke="none"')
     + "".join(e(x, y, 2.2, 2.6, "#c8102e", None, 'stroke="#8a0a1e" stroke-width=".5"') + c(x - 0.7, y - 0.9, 0.55, "#ffffff", 'stroke="none" fill-opacity=".8"')
               for x, y in ARILS))

FIG = "M20 22 C16 26 10 36 12 44 C14 52 22 56 28 54 C34 52 36 44 32 34 C30 28 26 24 24 20Z"
draw("higos", blob(FIG, "#5a2a4a", blush(18, 30, 6, 8, "#8a6a7a", 0.5) + speckle(10, 20, 36, 56, 111, "#c8b0b8", 20, 0.3, 0.6, 0.7))
     + stem("M22 21 L22 16", 2) + hl_e(17, 40, 1.6, 4, 15)
     + p("M38 26 C34 30 30 40 32 48 C34 56 42 59 48 57 C55 55 58 46 54 36 C52 30 46 26 42 24Z", "#5a2a4a")
     + p("M40 30 C37 34 34 42 36 48 C38 54 44 56 48 54 C53 52 55 45 52 38 C50 33 46 30 43 29Z", "#e7b25e", 'stroke="none"')
     + p("M42 33 C40 37 38 43 40 48 C42 52 46 53 48 51 C51 49 52 44 50 39 C48 35 46 33 44 33Z", "#c8324a", 'stroke="none"')
     + speckle(39, 34, 51, 52, 113, "#f6e0b0", 30, 0.3, 0.55))

draw("ciruelas", "".join(c(x, y, 12, "#5a1f3e") + inside(ell(x, y, 12, 12), blush(x, y, 12, 12, "#c8a8c8", 0.4) + blush(x + 4, y + 5, 8, 7, "#2a0a1e", 0.5)
                                                                  + soft(f"M{x - 1} {y - 11} C{x - 5} {y - 3} {x - 5} {y + 5} {x - 1} {y + 11}", "#2a0a1e", 1.2, 0.5))
                         + hl_e(x - 5, y - 3, 1.6, 3.5, 20) for x, y in [(23, 40), (42, 42)])
     + stem("M23 28 L24 22", 1.8) + stem("M42 30 L44 24", 1.8) + vein_leaf(44, 25, -40, 0.9))

def blueberry(x, y):
    return (berry(x, y, 5.6, "#3a4580", "#b8c4e0") + ring(x, y, 1.3, 5, lambda a, b, _: c(a, b, 0.6, "#1e2448", 'stroke="none"')))
draw("arandanos", "".join(blueberry(x, y) for x, y in [(18, 46), (29, 48), (40, 47), (50, 45), (23, 37), (35, 38), (46, 36), (29, 28), (40, 28)]))

def raspberry(cx, cy):
    return (e(cx, cy, 10, 11, "#c8264a") + inside(ell(cx, cy, 10, 11), "".join(c(cx + dx, cy + dy, 2.4, "#d8365a", 'stroke="#9a1438" stroke-width=".6"') + c(cx + dx - 0.8, cy + dy - 0.8, 0.7, "#ffffff", 'stroke="none" fill-opacity=".55"')
                                                                         for dx in range(-9, 10, 4) for dy in range(-10, 12, 4)))
            + outline(ell(cx, cy, 10, 11), "#c8264a"))
draw("frambuesas", raspberry(22, 40) + raspberry(42, 42) + p("M38 30 L42 25 L46 30 L42 32Z", "#4f8a34"))

draw("coco", blob(ell(24, 34, 17, 17), "#6e4426", "".join(soft(f"M{x} 18 C{x - 6} 30 {x - 4} 42 {x} 51", "#3e2412", 1, 0.7) for x in range(14, 38, 3))
                  + speckle(7, 17, 41, 51, 121, "#a87a52", 40, 0.3, 0.7))
     + c(20, 24, 1.4, "#2a160a", 'stroke="none"') + c(26, 23, 1.4, "#2a160a", 'stroke="none"') + c(23, 28, 1.4, "#2a160a", 'stroke="none"')
     + blob(ell(42, 44, 15, 12), "#6e4426", speckle(27, 32, 57, 56, 123, "#a87a52", 25, 0.3, 0.6))
     + e(42, 42, 12.5, 9, "#fbf8f0", None, 'stroke="#d8d0c0" stroke-width=".8"') + e(42, 42, 9, 6, "#efe9dc", None, 'stroke="none"'))

draw("lima", blob(ell(32, 36, 19, 17), "#6fae32", speckle(13, 19, 51, 53, 131, "#3f7a1a", 110, 0.35, 0.7, 0.75)
                  + speckle(13, 19, 51, 53, 132, "#c8e88a", 40, 0.3, 0.55) + blush(42, 46, 12, 10, "#3f6a1a", 0.5))
     + c(51, 34, 1.6, "#a8b85a") + vein_leaf(31, 20, -30, 1.0) + hl_e(22, 29, 3, 6, 30))

draw("caqui", blob("M12 36 C12 26 20 22 32 22 C44 22 52 26 52 36 C52 48 44 54 32 54 C20 54 12 48 12 36Z", "#f0782a",
                   blush(42, 46, 14, 9, "#c4501a", 0.55) + blush(22, 30, 9, 6, "#ffae6a", 0.6))
     + p("M32 26 C26 20 18 20 16 24 C22 25 26 26 30 27 C25 30 22 34 25 36 C28 32 30 30 32 29 C34 30 36 32 39 36 C42 34 39 30 34 27 C38 26 42 25 48 24 C46 20 38 20 32 26Z", "#6a7a34")
     + stem("M32 26 L32 21", 2.2) + hl_e(20, 34, 2.6, 5, 30))

def bract(x, y, w, h, rot, col):
    return f'<g transform="rotate({rot} {x} {y})">' + p(f"M{x - w} {y} C{x - w} {y - h} {x + w} {y - h} {x + w} {y} C{x + w * 0.4} {y + 2} {x - w * 0.4} {y + 2} {x - w} {y}Z", col) + "</g>"
draw("alcachofa", line("M32 50 L32 61", 4, "#6f8f4a")
     + "".join(bract(x, y, w, h, rot, col) for x, y, w, h, rot, col in [
        (20, 44, 7, 14, -35, "#5f7f3a"), (44, 44, 7, 14, 35, "#5f7f3a"), (32, 50, 9, 14, 0, "#6f8f4a"),
        (24, 38, 7, 15, -20, "#7a9a4a"), (40, 38, 7, 15, 20, "#7a9a4a"), (32, 42, 8, 16, 0, "#86a654"),
        (27, 30, 6, 14, -10, "#8a6a8a"), (37, 30, 6, 14, 10, "#8a6a8a"), (32, 32, 6, 15, 0, "#94b462")]))

def spear(x0, y0, x1, y1):
    return (line(f"M{x0} {y0} L{x1} {y1}", 4.6, "#4f8a34") + line(f"M{x0} {y0} L{x1} {y1}", 1.4, "#9cc45a")
            + e(x1, y1 - 1, 3, 4.5, "#5f7a3a", None, f'transform="rotate({_m.degrees(_m.atan2(x1 - x0, y0 - y1)):.0f} {x1} {y1})"')
            + "".join(line(f"M{x0 + (x1 - x0) * t - 1.5:.1f} {y0 + (y1 - y0) * t:.1f} L{x0 + (x1 - x0) * t + 1:.1f} {y0 + (y1 - y0) * t - 1.5:.1f}", 0.9, "#3f6a2a") for t in (0.3, 0.5, 0.7)))
draw("esparragos-verdes", "".join(spear(x0, 58, x1, y1) for x0, x1, y1 in [(24, 18, 10), (28, 26, 7), (32, 33, 8), (36, 40, 10), (40, 47, 13)])
     + r(22, 42, 21, 4, 1.5, "#8a4a9a"))

YAM = "M8 38 C10 30 20 26 32 27 C44 28 54 32 57 37 C54 44 44 48 32 47 C20 46 10 44 8 38Z"
draw("boniato", blob(YAM, "#a8443a", speckle(8, 26, 57, 48, 141, "#6e2a22", 40, 0.3, 0.7) + soft("M14 36 C24 33 40 34 52 37", "#d07060", 1.2, 0.5)
                     + "".join(soft(f"M{x} {y} L{x + 2} {y + 1.5}", "#5a1e18", 0.9, 0.8) for x, y in [(20, 32), (33, 41), (44, 33), (26, 42)]))
     + e(55.5, 37, 2.2, 3.6, "#f39a4a", None, 'stroke="#c86a2a" stroke-width=".8"') + line("M8 38 L3 39 M8 38 L4 35", 0.9, "#8a5a4a"))

draw("remolacha", "".join(line(f"M32 26 C{x} {y + 8} {x} {y + 4} {x} {y}", 1.6, "#b8204a") + vein_leaf(x, y, rot, 0.95, "#4f7a34") for x, y, rot in [(22, 12, -120), (32, 8, -90), (42, 12, -60)])
     + blob(ell(32, 40, 15, 14), "#7a1438", blush(26, 34, 8, 7, "#c8406a", 0.6) + soft("M20 42 C26 46 38 46 44 42", "#4a0a22", 1.2, 0.6))
     + line("M32 54 C33 57 31 60 33 62", 1.2, "#7a1438") + hl_e(24, 34, 2, 4, 30))

def radish(x, y, rot):
    return (f'<g transform="rotate({rot} {x} {y})">' + blob(ell(x, y, 8, 8.5), "#d8304a", blush(x, y + 6, 6, 4, "#ffffff", 0.75))
            + line(f"M{x} {y + 8} L{x} {y + 14}", 1, "#e8d0c8") + "</g>")
draw("rabanos", "".join(line(f"M{x} {y - 6} C{x} {y - 14} {lx} 14 {lx} 8", 1.6, "#4f8a34") + vein_leaf(lx, 9, -90 + (lx - 32), 0.9) for x, y, lx in [(20, 40, 24), (32, 38, 32), (44, 40, 40)])
     + radish(20, 42, -20) + radish(44, 42, 20) + radish(32, 40, 0))

draw("apio", "".join(blob(f"M{x - 3} 58 L{x + 3} 58 L{x + 2 + tilt} 18 L{x - 2 + tilt} 18Z", col, soft(f"M{x - 1} 56 L{x - 1 + tilt} 20 M{x + 1} 56 L{x + 1 + tilt} 20", "#6f9a3a", 0.8, 0.6))
                     for x, tilt, col in [(24, -6, "#b8d47a"), (40, 6, "#b8d47a"), (29, -2, "#c8e08a"), (35, 2, "#c8e08a"), (32, 0, "#d4e89a")])
     + "".join(vein_leaf(x, y, rot, 0.75, "#4f8a34") for x, y, rot in [(18, 19, -130), (26, 16, -100), (32, 16, -90), (38, 16, -80), (46, 19, -50)]))

GINGER = "M8 40 C8 34 14 32 18 34 C18 28 24 26 27 30 C30 24 38 24 40 30 C44 26 52 28 52 34 C57 34 58 42 52 44 C48 48 40 47 36 45 C30 49 20 49 14 46 C10 46 8 44 8 40Z"
draw("jengibre", blob(GINGER, "#d4ae74", "".join(soft(d, "#9a7444", 1, 0.8) for d in ["M15 36 L17 44", "M24 31 L26 46", "M34 29 L35 45", "M45 31 L44 44"])
                      + speckle(8, 24, 58, 49, 151, "#a8804a", 30, 0.3, 0.6))
     + e(52.5, 31, 2, 2.6, "#efd8a8", None, 'stroke="#b89a64" stroke-width=".8"') + hl_e(20, 37, 4, 1.5, -10))

def rocket(x, y, rot, col):
    d = "M0 0 C2 -4 1 -8 4 -10 C5 -7 7 -9 8 -12 C10 -9 12 -11 14 -14 C15 -10 17 -10 20 -13 C20 -7 16 -2 10 0 C6 1 3 1 0 0Z"
    return f'<g transform="translate({x} {y}) rotate({rot})">' + p(d, col) + '<path d="M0 0 C6 -3 12 -7 19 -12" fill="none" stroke="#a8d07a" stroke-width=".8"/></g>'
draw("rucula", rocket(14, 50, -20, "#3f7a2c") + rocket(18, 54, -50, "#2f6a24") + rocket(28, 56, -80, "#4f8a34") + rocket(36, 54, -110, "#3f7a2c") + rocket(46, 52, -140, "#2f6a24"))

# Carnicería
draw("morcilla", blob("M10 22 L44 22 C50 22 52 27 52 32 C52 37 50 42 44 42 L10 42 C6 42 4 37 4 32 C4 27 6 22 10 22Z", "#3a1a1e",
                      speckle(5, 22, 52, 42, 161, "#5a2a2e", 30, 0.5, 1.1) + soft("M8 27 L46 27", "#8a5a5e", 1.4, 0.5))
     + "".join(e(x, y, 7.5, 9, "#2a1214") + inside(ell(x, y, 6.5, 8), speckle(x - 7, y - 9, x + 7, y + 9, int(x), "#e8dcc8", 22, 0.4, 0.8) + speckle(x - 7, y - 9, x + 7, y + 9, int(x) + 1, "#6a2a2a", 10, 0.6, 1))
               for x, y in [(50, 46), (40, 50)])
     + line("M4 32 L1 29 M4 32 L1 35", 1.2))

SECRETO = "M8 40 C10 28 22 18 36 18 C48 18 56 24 56 30 C54 34 46 36 38 40 C30 44 22 50 14 50 C10 50 7 46 8 40Z"
draw("secreto", blob(SECRETO, "#c4504a", "".join(line(d, 1.6, "#f6dcd0") for d in ["M12 42 C22 34 34 26 52 26", "M14 47 C24 40 36 32 54 30",
                                                                                     "M16 36 C24 30 34 24 46 22", "M24 44 C30 40 38 36 44 34"])
                     + "".join(line(d, 0.8, "#f6dcd0") for d in ["M20 38 L26 36", "M30 34 L36 30", "M38 28 L44 27"]))
     + hl_e(26, 26, 7, 1.4, -25))

ENTRECOT = "M8 34 C8 22 20 15 34 16 C48 17 56 25 55 35 C54 46 44 52 30 51 C17 50 8 44 8 34Z"
draw("entrecot", blob(ENTRECOT, "#b02a28", p("M42 12 C56 14 62 30 58 42 L52 40 C55 30 51 20 40 18Z", FAT_C, 'stroke="none"')
                      + line("M40 18 C51 20 55 30 52 40", 1.3, "#d9b49a")
                      + e(30, 32, 5, 3.5, "#f2dccb", -15, 'stroke="none"') + marbling(["M14 30 C18 28 22 31 26 29", "M16 41 C21 39 26 43 32 40 C36 38 40 42 44 40"]))
     + hl_e(22, 22, 6, 1.4, -14))

PIECE = "M0 0 C0 -6 6 -9 12 -8 C18 -7 21 -2 20 3 C19 8 13 10 7 9 C2 8 0 5 0 0Z"
draw("conejo", r(5, 26, 54, 28, 7, "#f4f2f1") + r(9, 30, 46, 20, 5, "#e4e0e2", 'stroke-width="1.2"')
     + "".join(f'<g transform="translate({x} {y}) rotate({rot})">' + p(PIECE, "#f2c4b4") + soft("M3 0 C7 -3 12 -3 16 0", "#d89a8a", 1, 0.7) + "</g>"
               + e(x + 21, y, 2.2, 1.6, "#f6eee0", rot) for x, y, rot in [(12, 42, -10), (28, 46, 5), (34, 37, -5)])
     + hl("M12 30 L52 30 L51 32 L12 33Z"))

draw("pinchos-morunos", line("M6 50 L58 14", 1.8, "#c8a878") + line("M56 15.5 L60 13", 1.4, "#7a6a5a")
     + "".join(f'<g transform="rotate(-34 {x} {y})">' + r(x - 5.5, y - 5.5, 11, 11, 3, "#c4582a") + inside(f"M{x - 5.5} {y - 5.5} L{x + 5.5} {y - 5.5} L{x + 5.5} {y + 5.5} L{x - 5.5} {y + 5.5}Z",
               speckle(x - 6, y - 6, x + 6, y + 6, int(x * 3), "#7a2a10", 12, 0.3, 0.7) + speckle(x - 6, y - 6, x + 6, y + 6, int(x * 5), "#e8a04a", 8, 0.3, 0.6)) + "</g>"
               for x, y in [(16, 43), (27, 35.5), (38, 28), (49, 20.5)]))

# Pescadería
def prawn(dx, dy, rot, k=1.0):
    body = "M44 16 C57 22 57 44 41 50 C31 54 19 50 15 42 L23 38 C27 44 35 44 39 40 C45 34 43 26 37 24Z"
    return (f'<g transform="translate({dx} {dy}) rotate({rot} 32 34) scale({k})">' + blob(body, "#f07850", "".join(soft(d, "#b8381e", 2, 0.7) for d in ["M50 22 L42 28", "M53 31 L44 34", "M52 40 L42 40", "M46 47 L38 44", "M38 50 L32 46"]))
            + p("M15 42 L6 39 L9 49 L17 47Z", "#e85f3e") + line("M44 16 C40 8 30 6 22 8 M46 17 C46 10 40 4 34 3", 1, "#b8381e")
            + c(43, 21, 1.4, "#1d1b1c", 'stroke="none"') + "</g>")
draw("langostinos", prawn(14, -2, 0, 0.62) + prawn(-2, 22, -8, 0.62))
draw("gamba", prawn(0, 0, 0, 1.0))  # la de pescadería, una sola y grande

SEPIA = "M12 32 C12 22 22 16 36 16 C48 16 56 22 56 32 C56 42 48 48 36 48 C22 48 12 42 12 32Z"
draw("sepia", "".join(line(f"M14 {y} C9 {y + d} 6 {y + d * 2} 3 {y + d * 2.5}", 1.6, "#c8a898") for y, d in [(28, -2), (31, -1), (34, 1), (37, 2)])
     + blob(SEPIA, "#c8b4a4", speckle(12, 16, 56, 48, 171, "#7a5a4a", 60, 0.5, 1.4, 0.7) + blush(40, 26, 12, 6, "#e8dcd0", 0.6))
     + f'<path d="{SEPIA}" fill="none" stroke="#f0e6dc" stroke-width="3" stroke-opacity=".7"/>' + c(18, 29, 2, "#2a1e18", 'stroke="none"') + c(17.4, 28.4, 0.6, "#ffffff", 'stroke="none"'))

CLAM = "M0 8 C-2 -2 6 -10 14 -10 C22 -10 30 -2 28 8 C24 12 4 12 0 8Z"
def clam(x, y, rot, col):
    return (f'<g transform="translate({x} {y}) rotate({rot})">' + blob(CLAM, col, "".join(soft(f"M{-1 + i} {8 - i * 0.2} C{2 + i} {-6 + i * 1.6} {26 - i} {-6 + i * 1.6} {29 - i} {8 - i * 0.2}", shade(shade(col)), 0.9, 0.6) for i in range(0, 12, 3))
                                                                         + "".join(soft(f"M14 9 L{x2} -6", shade(col), 0.7, 0.4) for x2 in (4, 9, 14, 19, 24)))
            + "</g>")
draw("almejas", clam(6, 46, -8, "#d8c4a4") + clam(30, 48, 6, "#c8b090") + clam(18, 34, -2, "#e4d2b4"))

draw("trucha", fish("#b8bfa8", "#7a8a6a", inside("M6 33 C14 20 32 16 44 26 L56 17 L54 33 L56 49 L44 40 C32 50 14 46 6 33Z",
                                                  blush(28, 34, 18, 4, "#e08a8a", 0.8) + speckle(10, 20, 44, 38, 181, "#3a3a2a", 30, 0.4, 0.9))))

draw("rape", blob("M6 30 C6 24 16 22 26 22 L46 26 L58 18 L56 32 L58 46 L46 38 L26 42 C16 42 6 38 6 30Z", "#f4ece4",
                  blush(30, 23, 20, 3, "#7a6a64", 0.7) + blush(30, 41, 20, 3, "#7a6a64", 0.6) + soft("M10 32 L46 32", "#d8c8c0", 1.4, 0.7))
     + e(6.5, 30, 3, 6, "#f8e8e0", None, 'stroke="#d8b8b0" stroke-width=".8"') + c(6.5, 30, 1.2, "#e8d0c8", 'stroke="none"'))

SWORD = ell(32, 36, 22, 18)
draw("emperador", blob(SWORD, "#f2dcd0", "".join(f'<path d="M32 36 C{32 + 8 * _m.cos(_m.radians(a))} {36 + 8 * _m.sin(_m.radians(a))} {32 + 16 * _m.cos(_m.radians(a + 30))} {36 + 13 * _m.sin(_m.radians(a + 30))} {32 + 22 * _m.cos(_m.radians(a + 45))} {36 + 18 * _m.sin(_m.radians(a + 45))}" fill="none" stroke="#d8b0a4" stroke-width="1"/>' for a in range(0, 360, 45))
                       + e(32, 36, 4, 3, "#c88a84", None, 'stroke="none"') + f'<path d="{SWORD}" fill="none" stroke="#5a5a64" stroke-width="3.5"/>')
     + hl_e(22, 28, 6, 1.6, -20))

# Charcutería y quesos
draw("queso-cabra", blob("M6 26 L40 26 C40 26 40 46 40 46 L6 46 C3 46 2 41 2 36 C2 31 3 26 6 26Z", "#f8f6ee",
                         speckle(2, 26, 40, 46, 191, "#e0dcd0", 40, 0.4, 0.9) + soft("M6 30 L38 30", "#ffffff", 1.6, 0.8))
     + e(40, 36, 6, 10, "#fbf8f0", None, 'stroke="#d8d2c4" stroke-width="1.2"') + e(40, 36, 4.6, 8.4, "#f2ecda", None, 'stroke="none"')
     + blob("M46 34 L56 34 C58 34 60 40 60 44 C60 48 58 54 56 54 L46 54 C44 54 42 48 42 44 C42 40 44 34 46 34Z", "#f8f6ee")
     + e(51, 44, 4.4, 9.5, "#f2ecda", None, 'stroke="#d8d2c4" stroke-width="1"'))

BRIE_T, BRIE_F = "M6 38 L46 20 L58 30Z", "M6 38 L58 30 L58 44 L6 50Z"
draw("brie", blob(BRIE_F, "#f6e6a8", blush(20, 46, 14, 4, "#efd27a", 0.6) + p("M54 30 L58 30 L58 44 L54 44.6Z", "#f8f4ea", 'stroke="none"'))
     + blob(BRIE_T, "#fbf8f0", speckle(6, 20, 58, 38, 201, "#e2dccc", 30, 0.4, 0.9)) + line("M6 49.5 L58 43.5", 2.4, "#f8f4ea"))

BLUE_F = "M6 38 L58 28 L58 46 L6 54Z"
draw("queso-azul", blob(BLUE_F, "#f2ead2", "".join(soft(d, "#3e5a7a", 1.6, 0.85) for d in ["M12 44 C16 42 18 46 22 44 C25 42 26 47 30 45",
                                                                                         "M32 40 C35 38 37 42 41 39 C44 37 46 41 50 38", "M18 50 C21 49 23 52 27 50", "M40 47 C43 45 46 48 50 46"])
                         + speckle(6, 28, 58, 54, 211, "#5a7a9a", 25, 0.4, 0.9) + p("M53 28 L58 28 L58 46 L53 46.8Z", "#d8c8a0", 'stroke="none"'))
     + blob("M6 38 L44 18 L58 28Z", "#f6eedc", "".join(soft(d, "#3e5a7a", 1.2, 0.7) for d in ["M22 30 C26 28 28 31 32 28", "M38 24 C41 22 43 25 46 23"])))

SOBRA = "M14 20 C22 14 42 14 50 20 C56 26 56 44 50 50 C42 56 22 56 14 50 C8 44 8 26 14 20Z"
draw("sobrasada", line("M32 15 L32 6 M32 8 C28 6 28 3 32 3 C36 3 36 6 32 8", 1.4, "#e8dcc0")
     + blob(SOBRA, "#d0502a", speckle(9, 16, 55, 54, 221, "#f2c8a8", 50, 0.4, 0.9) + speckle(9, 16, 55, 54, 222, "#8a2a10", 30, 0.3, 0.7)
            + "".join(soft(f"M{x} 16 C{x - 4} 30 {x - 4} 40 {x} 54", "#f0d8c0", 1, 0.5) for x in (22, 32, 42)))
     + hl_e(20, 28, 3, 7, 15))

def salami_slice(x, y):
    """Una rodaja de salami: carne roja con la grasa en puntos blancos y granos de pimienta."""
    return (e(x, y, 8, 9, "#a8302a") + inside(ell(x, y, 7, 8), "".join(c(x + dx, y + dy, rr, "#f4ece0", 'stroke="none"') for dx, dy, rr in [(-3, -3, 1.3), (2, -4, 1), (3, 2, 1.4), (-2, 3, 1), (0, 0, 0.8), (-4, 1, 0.7), (4, -1, 0.7)])
                                                    + speckle(x - 7, y - 8, x + 7, y + 8, int(y), "#2a1a14", 6, 0.4, 0.6))
            + f'<ellipse cx="{x}" cy="{y}" rx="8" ry="9" fill="none" stroke="#e8dcc0" stroke-width="1.4"/>')


draw("salami", '<g transform="rotate(-10 32 32)">' + blob("M10 22 L40 22 C46 22 48 27 48 32 C48 37 46 42 40 42 L10 42 C6 42 4 37 4 32 C4 27 6 22 10 22Z", "#8a2a24",
                                                         speckle(4, 22, 48, 42, 231, "#e8d8c8", 30, 0.5, 1) + "".join(line(f"M{x} 22 L{x + 4} 42", 0.7, "#e8dcc0") for x in range(6, 46, 6)))
     + "</g>" + salami_slice(44, 46) + salami_slice(54, 42))


def morta_slice(cx, cy, rot):
    t = f'transform="rotate({rot} {cx} {cy})"'
    return (e(cx, cy, 19, 14, "#f0b4ae", rot) + inside(f"M{cx - 19} {cy} C{cx - 19} {cy - 19} {cx + 19} {cy - 19} {cx + 19} {cy} C{cx + 19} {cy + 19} {cx - 19} {cy + 19} {cx - 19} {cy}Z",
            f'<g {t}>' + "".join(r(cx + dx, cy + dy, 3, 3, 0.6, "#fbf2ea", 'stroke="none"') for dx, dy in [(-12, -5), (-4, -8), (6, -6), (10, 2), (-8, 3), (0, 4), (-14, 1)])
            + "".join(c(cx + dx, cy + dy, 1.2, "#6f9a3c", 'stroke="none"') for dx, dy in [(-7, -2), (4, 0), (12, -2), (-2, 8)]) + "</g>"))
draw("mortadela", morta_slice(28, 30, -8) + morta_slice(36, 40, 6) + hl_e(32, 36, 7, 1.4, 4))

# Lácteos y huevos
def clay_pot(x):
    return (blob(f"M{x - 11} 30 L{x + 11} 30 L{x + 9} 52 C{x + 9} 55 {x - 9} 55 {x - 9} 52Z", "#b8603a", soft(f"M{x - 10} 36 L{x + 10} 36", "#7a3a1e", 1, 0.5))
            + e(x, 30, 11, 3.6, "#f8f4ea") + e(x, 30, 8.5, 2.4, "#efe8d6", None, 'stroke="none"'))
draw("cuajada", clay_pot(21) + clay_pot(43))

draw("batido", line("M38 14 L44 3 L48 3", 1.8, "#e8e4e8") + brick("#7a4a2e", c(28, 39.5, 5, "#c8956a") + p("M25 39.5 C25 36 31 36 31 39.5Z", "#f2e6d6", 'stroke="none"')))

draw("requeson", e(32, 52, 19, 4, "#e9e6e8") + p("M13 26 L51 26 L48 52 L16 52Z", "#ffffff")
     + e(32, 26, 19, 5.5, "#f4f2ee") + inside(ell(32, 26, 17, 4.5), speckle(15, 21, 49, 31, 241, "#e2ddd2", 40, 0.5, 1) + speckle(15, 21, 49, 31, 242, "#ffffff", 20, 0.4, 0.8))
     + r(16, 34, 32, 9, 0, "#6f9ac8") + printed(19, 37, 26, "#ffffff") + hl("M16 30 L19 30 L19 48 L17 48Z"))

def quail(x, y):
    return (e(x, y, 4.6, 6, "#efe2c8") + inside(ell(x, y, 4.6, 6), speckle(x - 5, y - 6, x + 5, y + 6, int(x * 7), "#3a2a1e", 9, 0.4, 1.1) + speckle(x - 5, y - 6, x + 5, y + 6, int(x * 9), "#8a6a4a", 5, 0.5, 1.2)))
draw("huevos-codorniz", p("M6 34 L58 34 L54 52 L10 52Z", "#cfc0d8") + line("M17 34 L17 52 M27 34 L27 52 M37 34 L37 52 M47 34 L47 52", 1, "#a898b0")
     + "".join(quail(x, 30) for x in (12, 22, 32, 42, 52)) + p("M6 34 L58 34 L57 38 L7 38Z", "#ded2e6"))

# Panadería y bollería
def sesame(x0, x1, y0, y1, seed):
    rnd = random.Random(seed)
    return "".join(e(rnd.uniform(x0, x1), rnd.uniform(y0, y1), 1.1, 0.6, "#fbf2d8", rnd.uniform(-60, 60), 'stroke="#d8c29a" stroke-width=".4"') for _ in range(18))
draw("pan-hamburguesa", blob("M8 44 C8 40 12 38 32 38 C52 38 56 40 56 44 C56 50 50 52 32 52 C14 52 8 50 8 44Z", "#d99a4a")
     + e(32, 44, 22, 3, "#f4dcae", None, 'stroke="none"')
     + blob("M8 36 C8 22 20 14 32 14 C44 14 56 22 56 36 C56 38 8 38 8 36Z", "#c8782a", sesame(14, 50, 17, 32, 251) + blush(32, 20, 16, 6, "#e8a05a", 0.6))
     + hl_e(22, 22, 6, 2, -20))

NAPO = "M8 26 C8 22 10 20 14 20 L50 20 C54 20 56 22 56 26 L56 42 C56 46 54 48 50 48 L14 48 C10 48 8 46 8 42Z"
draw("napolitana", blob(NAPO, "#d8903a", "".join(soft(f"M8 {y} L56 {y}", "#a8601e", 1, 0.6) for y in (26, 32, 38, 44)) + blush(32, 24, 22, 5, "#f2c27a", 0.7))
     + e(8, 34, 3, 6, "#4a2614", None, 'stroke="none"') + e(56, 34, 3, 6, "#4a2614", None, 'stroke="none"')
     + line("M14 23 L50 23", 2, "#f8e0b0") + hl("M14 22 L48 22 L48 24 L14 24Z"))

spiral = "M32 36 C34 36 35 34 34 32 C32 29 28 30 27 33 C25 38 30 42 35 41 C42 39 43 31 39 27 C33 21 23 24 21 31 C18 40 25 48 34 48 C46 47 51 36 48 27"
draw("ensaimada", blob(ell(32, 36, 24, 18), "#e0a050", "") + f'<path d="{spiral}" fill="none" stroke="#a8601e" stroke-width="2.2" stroke-opacity=".7"/>'
     + inside(ell(32, 36, 24, 18), speckle(8, 18, 56, 54, 261, "#ffffff", 120, 0.35, 0.9, 0.85)) + hl_e(20, 30, 5, 2, -20))

def donut(x, y):
    return (blob(ell(x, y, 13, 10), "#c8823a") + p(ell(x, y - 1, 11.5, 8.2), "#f6ecda", 'stroke="none"')
            + inside(ell(x, y - 1, 11.5, 8.2), speckle(x - 12, y - 9, x + 12, y + 8, int(x), "#ffffff", 40, 0.3, 0.7))
            + e(x, y - 1, 3.6, 2.6, "#c8823a", None, 'stroke="#8a5222" stroke-width="1"'))
draw("rosquillas", donut(22, 40) + donut(42, 34) + hl_e(17, 37, 3, 1.2, -10))

draw("pan-centeno", blob("M8 40 C8 26 20 18 32 18 C44 18 56 26 56 40 C56 50 46 54 32 54 C18 54 8 50 8 40Z", "#6a4428",
                         speckle(8, 18, 56, 54, 271, "#e8dcc8", 70, 0.3, 1, 0.75) + blush(28, 26, 14, 6, "#a8784a", 0.5))
     + line("M20 30 L44 42 M44 30 L20 42", 2.6, "#e8d8b8") + line("M20 30 L44 42 M44 30 L20 42", 1, "#4a2a18"))

# Despensa
draw("salsa-soja", bottle("#2a1610", "#c8372d", "#f2e8d8", c(32, 39, 3.5, "#c8372d")))
draw("piquillo", jar("#c8302a", "#c8372d", "".join(soft(f"M{x} 30 C{x + 3} 38 {x - 2} 46 {x + 2} 52", "#8a1a14", 1.4, 0.6) for x in (22, 30, 38, 44)), "#f4ecd8"))

draw("anchoas", r(6, 26, 52, 24, 9, "#d8dde2") + r(9, 29, 46, 18, 7, "#e8d8a8", 'stroke="none"')
     + "".join(line(f"M12 {y} C24 {y - 2} 40 {y + 2} 52 {y}", 3.2, "#8a5a3a") + line(f"M12 {y - 0.8} C24 {y - 2.8} 40 {y + 1.2} 52 {y - 0.8}", 1, "#c89a6a") for y in (33, 38, 43))
     + p("M6 26 C14 14 50 12 58 22", "#d8dde2") + hl("M10 28 L54 28 L54 29.5 L10 29.5Z"))

def cockle(x, y):
    return e(x, y, 4.5, 3.6, "#e8d4b0") + "".join(soft(f"M{x + dx} {y - 3} L{x + dx * 1.2} {y + 3}", "#a88a5a", 0.7, 0.8) for dx in (-3, -1.5, 0, 1.5, 3))
draw("berberechos", e(32, 46, 24, 9, "#c8ced4") + e(32, 42, 24, 9, "#d8dde2") + e(32, 42, 21, 7.5, "#e8dcc0", None, 'stroke="none"')
     + "".join(cockle(x, y) for x, y in [(20, 41), (30, 39), (40, 41), (25, 45), (36, 45), (46, 44)])
     + p("M10 38 C14 22 50 20 56 34", "#d8dde2") + e(33, 26, 3, 1.6, "#b0b6bc", None, 'stroke="none"'))

def pista(x, y, rot):
    return (f'<g transform="rotate({rot} {x} {y})">' + e(x, y, 6.5, 4.6, "#e8d6b0") + e(x + 1, y - 0.5, 4.5, 2.6, "#8ab04a", None, 'stroke="#5a7a2a" stroke-width=".6"')
            + e(x + 1.5, y - 0.8, 2.2, 1.2, "#b8d47a", None, 'stroke="none"') + "</g>")
draw("pistachos", "".join(pista(x, y, rot) for x, y, rot in [(18, 46, -20), (30, 48, 10), (42, 46, -10), (24, 38, 25), (37, 38, -25), (31, 30, 5), (48, 38, 30)]))

def peanut(x, y, rot):
    d = "M-8 0 C-8 -5 -3 -6 0 -3 C3 -6 8 -5 8 0 C8 5 3 6 0 3 C-3 6 -8 5 -8 0Z"
    return (f'<g transform="translate({x} {y}) rotate({rot}) scale(1.15)">' + p(d, "#d8b07a")
            + inside(d, "".join(line(f"M{dx} -6 L{dx} 6", 0.5, "#a8804a") for dx in range(-7, 8, 2)) + "".join(line(f"M-8 {dy} L8 {dy}", 0.5, "#a8804a") for dy in (-2.5, 0, 2.5)))
            + outline(d, "#d8b07a") + "</g>")
draw("cacahuetes", "".join(peanut(x, y, rot) for x, y, rot in [(20, 46, -15), (38, 48, 10), (28, 38, 20), (44, 38, -20), (34, 28, 5)]))

draw("leche-condensada", can("#f4ecd8", c(32, 33, 5.5, "#ffffff") + p("M32 27 C29 31 28 33 28 34.5 C28 37 36 37 36 34.5 C36 33 35 31 32 27Z", "#e8dcc0", 'stroke="none"'), SILVER))

def cinnamon(x0, y0, x1, y1):
    return (line(f"M{x0} {y0} L{x1} {y1}", 7, "#8a4a22") + line(f"M{x0} {y0} L{x1} {y1}", 4.2, "#b8703a") + line(f"M{x0} {y0 - 1.5} L{x1} {y1 - 1.5}", 1, "#d8985a")
            + e(x0, y0, 2.4, 3.5, "#5a2a12", _m.degrees(_m.atan2(y1 - y0, x1 - x0)), 'stroke="none"'))
draw("canela", cinnamon(10, 46, 50, 22) + cinnamon(14, 52, 54, 30) + cinnamon(8, 38, 46, 16) + r(24, 30, 6, 12, 1, "#c8372d", 'transform="rotate(-30 27 36)"'))

def raisin(x, y, seed):
    rnd = random.Random(seed)
    rx, ry = rnd.uniform(3, 4), rnd.uniform(2.4, 3.2)
    return e(x, y, rx, ry, "#4a2234", rnd.uniform(-40, 40)) + soft(f"M{x - rx + 1} {y} C{x - 1} {y - 1.5} {x + 1} {y + 1.5} {x + rx - 1} {y}", "#8a4a62", 0.8, 0.8)
draw("pasas", "".join(raisin(x, y, i) for i, (x, y) in enumerate([(18, 48), (26, 50), (34, 49), (42, 48), (50, 47), (22, 43), (30, 44), (38, 43), (46, 42), (26, 37), (34, 37), (42, 37), (30, 31), (38, 31), (34, 26)])))

# Desayuno y dulces
def gummy(x, y, col, kind):
    if kind == "oso":
        return (c(x, y - 5, 4, col) + c(x - 3.2, y - 8.5, 1.6, col) + c(x + 3.2, y - 8.5, 1.6, col) + e(x, y + 3, 4.6, 5.6, col)
                + c(x - 4.5, y + 1, 1.6, col) + c(x + 4.5, y + 1, 1.6, col) + e(x - 1.4, y - 6.5, 1, 0.6, "#ffffff", -20, 'stroke="none" fill-opacity=".7"'))
    return e(x, y, 7, 4.5, col) + e(x, y, 2.6, 1.4, "#efeae2", None, 'stroke="none"') + speckle(x - 7, y - 4, x + 7, y + 4, int(x + y), "#ffffff", 12, 0.3, 0.6)
draw("gominolas", gummy(18, 42, "#e8463a", "oso") + gummy(34, 38, "#7fbf3a", "oso") + gummy(48, 44, "#f2b23a", "oso")
     + gummy(26, 52, "#f07ab0", "aro") + gummy(44, 54, "#f2d24c", "aro") + gummy(32, 24, "#e8463a", "aro"))

def bar(y, rot):
    d = "M8 0 L52 0 C55 0 56 2 56 4 L56 10 C56 12 55 14 52 14 L8 14 C5 14 4 12 4 10 L4 4 C4 2 5 0 8 0Z"
    return (f'<g transform="translate(2 {y}) rotate({rot} 30 7)">' + blob(d, "#d8a85a", speckle(4, 0, 56, 14, int(y * 3), "#f6e2b0", 40, 0.6, 1.4) + speckle(4, 0, 56, 14, int(y * 5), "#8a5a22", 20, 0.4, 0.9))
            + f'<path d="M8 3 C14 7 18 1 24 5 C30 9 34 2 40 6 C46 10 50 3 54 6" fill="none" stroke="#4a2614" stroke-width="1.6"/></g>')
draw("barritas", bar(36, -6) + bar(20, 4))

def rice_cake(y):
    return (e(32, y + 4, 22, 6, "#d8b884") + e(32, y, 22, 6, "#f2e2c0") + inside(ell(32, y, 22, 6), speckle(10, y - 6, 54, y + 6, y * 7, "#d8c09a", 50, 0.4, 1.1) + speckle(10, y - 6, 54, y + 6, y * 3, "#ffffff", 30, 0.4, 1)))
draw("tortitas-arroz", rice_cake(48) + rice_cake(38) + rice_cake(28))

draw("crema-cacahuete", jar("#b8783a", "#c8372d", inside("M17 32 L47 32 L47 45 L17 45Z", "".join(c(x, 38.5, 2.4, "#d8a868", 'stroke="#8a5a2a" stroke-width=".5"') for x in (24, 32, 40))), "#f4ecd8"))

def bonbon(x, y, kind):
    cup = "".join(line(f"M{x - 6 + i * 1.5} {y + 1} L{x - 6.5 + i * 1.6} {y + 6}", 0.6, "#4a2a18") for i in range(9))
    top = {"leche": "#8a5a32", "negro": "#3a2014", "blanco": "#f4ecd8"}[kind]
    return e(x, y + 3.5, 7, 3.5, "#5a3a26") + cup + c(x, y - 1, 5.6, top) + soft(f"M{x - 3} {y - 2} C{x - 1} {y - 4} {x + 1} {y} {x + 3} {y - 2}", lit(top), 1, 0.9)
draw("bombones", r(4, 22, 56, 34, 4, "#7a1e2a") + r(7, 25, 50, 28, 3, "#efe2c8", 'stroke="none"')
     + "".join(bonbon(x, y, k) for (x, y), k in zip([(16, 32), (32, 32), (48, 32), (16, 46), (32, 46), (48, 46)], ["leche", "negro", "blanco", "negro", "blanco", "leche"])))

# Congelados
def calamar(x, y):
    return (blob(ell(x, y, 10, 8), "#e0a84a", speckle(x - 10, y - 8, x + 10, y + 8, int(x * y), "#a8682a", 25, 0.4, 1) + speckle(x - 10, y - 8, x + 10, y + 8, int(x + y), "#f8d890", 15, 0.4, 0.9))
            + e(x, y, 4.6, 3.2, "#efeae2", None, 'stroke="#c88a3a" stroke-width="1"'))
draw("calamares-romana", calamar(20, 44) + calamar(42, 46) + calamar(31, 32) + calamar(46, 28))

def nugget(x, y, seed):
    rnd = random.Random(seed)
    pts = [(x + rnd.uniform(9, 11) * _m.cos(_m.radians(a)), y + rnd.uniform(6, 8) * _m.sin(_m.radians(a))) for a in range(0, 360, 45)]
    d = "M" + " C".join(f"{px:.1f} {py:.1f} {px:.1f} {py:.1f} {qx:.1f} {qy:.1f}" for (px, py), (qx, qy) in zip(pts, pts[1:] + pts[:1])) + "Z"
    d = f"M{pts[0][0]:.1f} {pts[0][1]:.1f} " + d[1:].split(" ", 2)[2]
    return blob(d, "#d89a3a", speckle(x - 11, y - 8, x + 11, y + 8, seed, "#a8601a", 30, 0.4, 1) + speckle(x - 11, y - 8, x + 11, y + 8, seed + 1, "#f6d088", 20, 0.4, 0.9))
draw("nuggets", nugget(20, 44, 301) + nugget(42, 46, 302) + nugget(31, 32, 303) + nugget(48, 30, 304))

def empanadilla(x, y, rot):
    d = "M-14 4 C-14 -8 14 -8 14 4 C8 6 -8 6 -14 4Z"
    crimp = "".join(c(-13 + i * 2.6, 4.6 - (0.8 if 2 < i < 8 else 0), 1.2, "#c8823a", 'stroke="none"') for i in range(11))
    return f'<g transform="translate({x} {y}) rotate({rot}) scale(1.3)">' + blob(d, "#e8b060", blush(0, -4, 10, 3, "#f8d8a0", 0.7) + speckle(-14, -8, 14, 6, int(x), "#b8782a", 12, 0.3, 0.6)) + crimp + "</g>"
draw("empanadillas", empanadilla(22, 44, -10) + empanadilla(42, 34, 12))

def churro(x0, y0, x1, y1):
    return (line(f"M{x0} {y0} L{x1} {y1}", 7, "#a8682a") + line(f"M{x0} {y0} L{x1} {y1}", 5, "#e0a050")
            + line(f"M{x0} {y0 - 1.6} L{x1} {y1 - 1.6}", 0.9, "#a8682a") + line(f"M{x0} {y0 + 1.6} L{x1} {y1 + 1.6}", 0.9, "#a8682a")
            + speckle(min(x0, x1), min(y0, y1) - 3, max(x0, x1), max(y0, y1) + 3, int(x0 + y1), "#ffffff", 25, 0.3, 0.6))
draw("churros", churro(8, 46, 54, 30) + churro(10, 36, 52, 20) + churro(12, 54, 56, 42))

# Bebidas
draw("zumo-manzana", brick("#8fb04a", c(28, 39.5, 5, "#d0352b") + line("M28 34.5 L29 32", 1, "#6b4a2e")))
draw("te-frio", bottle("#a8622a", "#f2d24c", "#f4ecd8", e(32, 41.5, 4, 3, "#f2d24c") + e(32, 41.5, 2.6, 1.8, "#fff2a0", None, 'stroke="none"')))
draw("bebida-energetica", soda("#1e2a5a", p("M33 22 L27 33 L32 33 L29 44 L37 30 L32 30 L35 22Z", "#f2d24c", 'stroke-width="1"')))
draw("sidra", wine("#5a8a3a", "#f4ecd8", "#e8c85a"))

draw("sangria", p("M16 14 L44 14 L46 18 C52 18 56 22 56 30 C56 38 52 42 46 42 L44 56 C44 57 43 58 42 58 L20 58 C19 58 18 57 18 56Z", GLASS)
     + p("M18.6 24 L44.8 24 L43 55 L20 55Z", "#8a1a2a", 'stroke="none"') + inside("M18.6 24 L44.8 24 L43 55 L20 55Z", blush(26, 32, 10, 12, "#c8304a", 0.6))
     + c(28, 34, 5, "#f28a26", 'stroke-width="1"') + c(28, 34, 3.5, "#ffc27a", 'stroke="none"') + c(37, 44, 4.5, "#f4d332", 'stroke-width="1"')
     + p("M46 22 C50 22 52 26 52 30 C52 34 50 37 46 37", "none") + line("M18.6 24 L44.8 24", 1.2, "#5a0a14") + shine(21, 16, 54))

# Limpieza
GLOVE = "M10 58 L10 40 C10 36 8 30 8 24 C8 21 12 21 12 24 L12 32 L12 14 C12 11 16 11 16 14 L16 30 L16 10 C16 7 20 7 20 10 L20 30 L20 12 C20 9 24 9 24 12 L24 32 L24 18 C24 15 28 15 28 18 L28 40 C28 46 26 50 26 58Z"
draw("guantes", f'<g transform="translate(22 0) rotate(12 18 34)">' + blob(GLOVE, "#e8c42a", soft("M14 50 L24 50", "#a8880a", 1, 0.6)) + "</g>"
     + f'<g transform="translate(4 2) rotate(-8 18 34)">' + blob(GLOVE, "#f2d24c", soft("M14 50 L24 50", "#a8880a", 1, 0.6) + blush(14, 20, 4, 10, "#fff2a0", 0.7)) + "</g>")

draw("servilletas", "".join(p(f"M8 {y + 4} L32 {y} L56 {y + 4} L32 {y + 8}Z", col) for y, col in [(44, "#e8e4ea"), (40, "#f2eff4"), (36, "#ffffff")])
     + p("M8 40 L32 36 L56 40 L32 44Z", "#ffffff") + p("M8 40 L32 44 L32 46 L8 42Z", "#e8e4ea", 'stroke="none"')
     + line("M20 38 L44 42", 0.7, "#cfc8d4") + line("M32 36 L32 44", 0.6, "#d8d2dc"))

draw("fregona", line("M32 4 L32 30", 3.4, "#5e93d6") + line("M32 4 L32 30", 1, "#bfddf5") + r(27, 28, 10, 6, 2, "#d8dde2")
     + "".join(line(f"M{32 + dx * 0.3:.1f} 34 C{32 + dx * 0.6:.1f} 42 {32 + dx:.1f} 50 {32 + dx * 1.15:.1f} 58", 2.4, col)
               for dx, col in zip(range(-18, 19, 3), ["#f2eef4", "#e2dce6"] * 7)))

# Higiene y cuidado personal
draw("acondicionador", shampoo("#e8a0b8", "#7a3a52"))
draw("hilo-dental", e(32, 46, 16, 6, "#c8d8e8") + r(16, 26, 32, 20, 0, "#e8f0f8") + e(32, 26, 16, 6, "#ffffff")
     + e(32, 26, 6, 2.2, "#bfddf5", None, 'stroke="none"') + line("M38 26 C44 20 50 18 56 18", 0.8, "#f4f4f4").replace('stroke="#f4f4f4"', 'stroke="#9aa8b8"')
     + r(16, 33, 32, 7, 0, "#5e93d6") + shine(44, 28, 44))
draw("crema-manos", tube("#f4ecd8", "#d8a868", "#e8a0b8"))

# Bebé y mascotas
draw("papilla", box("#f2d24c", "#d8b42a", e(29, 30, 10, 4, "#ffffff") + p("M19 30 C19 37 39 37 39 30", "#ffffff") + e(29, 30, 8, 2.8, "#f2e2b0", None, 'stroke="none"')
                    + line("M36 26 L46 18", 1.6, "#d8dde2")))

# --- genéricos ----------------------------------------------------------------------------------
draw("bolsa", p("M14 24 L50 24 L47 57 L17 57Z", "#f2d6a8") + p("M24 24 C24 12 40 12 40 24", "none")
     + leaf(30, 22, -60, GREEN, 1.1) + p("M36 24 L38 12 L41 13 L39 24Z", "#f2d24c"))


# Grano de papel: ruido muy suave que oscurece apenas unos puntitos, solo dentro del dibujo. Quita el
# aspecto de vector perfecto (lo que más delata un icono generado).
GRAIN = ('<filter id="grano" x="0" y="0" width="100%" height="100%">'
         '<feTurbulence type="fractalNoise" baseFrequency="0.95" numOctaves="2" seed="7" result="n"/>'
         '<feColorMatrix in="n" type="matrix" values="0 0 0 0 0.16  0 0 0 0 0.12  0 0 0 0 0.1  0 0 0 0.42 -0.15" result="d"/>'
         '<feComposite in="d" in2="SourceGraphic" operator="in" result="t"/>'
         '<feMerge><feMergeNode in="SourceGraphic"/><feMergeNode in="t"/></feMerge></filter>'
         '<filter id="difusa" x="-20%" y="-200%" width="140%" height="500%"><feGaussianBlur stdDeviation="1.6"/></filter>'
         '<filter id="suave" x="-50%" y="-50%" width="200%" height="200%"><feGaussianBlur stdDeviation="0.7"/></filter>')
# Sombra de apoyo: el producto descansa sobre algo en vez de flotar
CONTACT = ('<ellipse cx="32" cy="58.5" rx="21" ry="2.8" fill="#3a2a20" fill-opacity=".14" filter="url(#difusa)"/>'
           '<ellipse cx="32" cy="58" rx="12" ry="1.4" fill="#3a2a20" fill-opacity=".14" filter="url(#difusa)"/>')


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    for old in OUT.glob("*.svg"):
        old.unlink()
    for key, body in DRAWINGS.items():
        svg = (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 64 64"><defs>{GRAIN}</defs>{CONTACT}'
               f'<g filter="url(#grano)" stroke-linecap="round" stroke-linejoin="round">{body}</g></svg>\n')
        (OUT / f"{key}.svg").write_text(svg)
    print(f"{len(DRAWINGS)} dibujos en {OUT}")


if __name__ == "__main__":
    main()
