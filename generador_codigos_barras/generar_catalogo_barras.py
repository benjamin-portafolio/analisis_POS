#!/usr/bin/env python3
"""Generador local de catálogos de caja: CSV -> vista previa -> PDF.

    python3 generar_catalogo_barras.py --csv "/ruta/catalogo.csv"

Los archivos se leen en memoria. El CSV original nunca se modifica.
"""

from __future__ import annotations

import argparse
import base64
import binascii
import csv
import io
import json
import re
import unicodedata
import webbrowser
from collections import Counter
from functools import lru_cache
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from urllib.parse import parse_qs, urlparse

try:
    import reportlab
    from reportlab.graphics import renderSVG
    from reportlab.graphics.barcode import createBarcodeDrawing
    from reportlab.graphics.barcode.code128 import Code128
    from reportlab.lib import colors
    from reportlab.lib.pagesizes import A4, letter
    from reportlab.lib.units import mm
    from reportlab.pdfbase import pdfmetrics
    from reportlab.pdfbase.ttfonts import TTFont
    from reportlab.pdfgen import canvas
except ImportError:
    raise SystemExit(
        "Falta ReportLab. Instálalo con:\n"
        "  python3 -m pip install -r requirements-catalogo-barras.txt\n"
        "Consulta LEEME-CATALOGO-BARRAS.md si Python requiere un entorno virtual."
    )


BASE_DIR = Path(__file__).resolve().parent
MAX_CSV_BYTES = 5 * 1024 * 1024
MAX_REQUEST_BYTES = 8 * 1024 * 1024
MAX_ROWS = 10000
FONT = "CatalogoVera"
FONT_BOLD = "CatalogoVeraBold"
BAR_HEIGHT = 11 * mm
MIN_MODULE = 0.254 * mm
MARGIN = 10 * mm
GAP = 3 * mm
BOTTOM = 18 * mm
CATEGORY_HEIGHT = 8 * mm


def register_fonts():
    font_dir = Path(reportlab.__file__).resolve().parent / "fonts"
    if FONT not in pdfmetrics.getRegisteredFontNames():
        pdfmetrics.registerFont(TTFont(FONT, str(font_dir / "Vera.ttf")))
        pdfmetrics.registerFont(TTFont(FONT_BOLD, str(font_dir / "VeraBd.ttf")))


def clean(value):
    return " ".join((value or "").split())


def sort_key(value):
    return "".join(
        c for c in unicodedata.normalize("NFD", value.casefold())
        if unicodedata.category(c) != "Mn"
    )


def decode_csv(raw):
    if len(raw) > MAX_CSV_BYTES:
        raise ValueError("El CSV supera el límite de 5 MB.")
    if not raw:
        raise ValueError("El archivo está vacío.")
    encodings = ("utf-16",) if raw.startswith((b"\xff\xfe", b"\xfe\xff")) else (
        "utf-8-sig", "cp1252"
    )
    for encoding in encodings:
        try:
            text = raw.decode(encoding)
            if "\x00" in text:
                raise ValueError("Guarda el catálogo como CSV UTF-8 en Excel o WPS.")
            return text
        except UnicodeError:
            continue
    raise ValueError("No se pudo leer el archivo. Guárdalo como CSV UTF-8.")


def read_catalog(raw):
    text = decode_csv(raw)
    header = next((line for line in text.splitlines() if line.strip()), "")
    try:
        dialect = csv.Sniffer().sniff(header, delimiters=",;\t")
    except csv.Error:
        raise ValueError("No se reconoce el CSV. Usa comas, punto y coma o tabuladores.")
    reader = csv.DictReader(io.StringIO(text.lstrip("\ufeff\r\n"), newline=""), dialect=dialect)
    fields = [clean(h).casefold() for h in (reader.fieldnames or [])]
    if len(set(fields)) != len(fields):
        raise ValueError("El CSV contiene encabezados repetidos.")
    required = {"nombre_articulo", "codigo_barras"}
    missing = sorted(required - set(fields))
    if missing:
        raise ValueError("Faltan columnas: " + ", ".join(missing) + ".")
    reader.fieldnames = fields
    rows = []
    try:
        for row in reader:
            if not any(v for v in row.values()):
                continue
            if None in row or any(v is None for v in row.values()):
                raise ValueError(f"Fila {reader.line_num}: la cantidad de columnas no coincide.")
            article = clean(row["nombre_articulo"])
            variant = clean(row.get("nombre_variante"))
            name = article
            if variant and variant.casefold() != article.casefold():
                name += " - " + variant
            code = unicodedata.normalize("NFKC", row["codigo_barras"]).strip()
            rows.append({
                "fila": reader.line_num,
                "nombre": name,
                "categoria": clean(row.get("categoria")) or "Sin categoría",
                "codigo": code,
                "tipo": clean(row.get("tipo_venta")).casefold(),
                "articulo": article,
            })
            if len(rows) > MAX_ROWS:
                raise ValueError("El catálogo supera el límite de 10,000 filas.")
    except csv.Error as error:
        raise ValueError(f"CSV inválido cerca de la fila {reader.line_num}: {error}") from error
    if not rows:
        raise ValueError("El CSV tiene encabezados pero no contiene productos.")

    counts = Counter(row["codigo"] for row in rows if row["codigo"])
    items, issues = [], []
    category_labels = {}
    for row in rows:
        key = sort_key(row["categoria"])
        row["categoria"] = category_labels.setdefault(key, row["categoria"])
        reason = ""
        if not row["articulo"]:
            reason = "Falta el nombre del artículo"
        elif len(row["nombre"]) > 360 or len(row["categoria"]) > 160:
            reason = "Nombre o categoría demasiado largo"
        elif not row["codigo"]:
            reason = "Sin código"
        elif not re.fullmatch(r"[0-9]{1,32}", row["codigo"]):
            reason = "Código inválido: usa de 1 a 32 dígitos, sin decimales ni notación científica"
        elif counts[row["codigo"]] > 1:
            reason = "Código repetido en el CSV"
        if reason:
            issues.append({**row, "motivo": reason})
        else:
            items.append(row)
    items.sort(key=lambda r: (
        r["categoria"] == "Sin categoría", sort_key(r["categoria"]),
        sort_key(r["nombre"]), r["codigo"]
    ))
    return {
        "productos": items,
        "pendientes": issues,
        "resumen": {
            "total": len(rows),
            "listos": len(items),
            "sin_codigo": sum(not r["codigo"] for r in rows),
            "codigos_repetidos": sum(n > 1 for n in counts.values()),
            "filas_repetidas": sum(n for n in counts.values() if n > 1),
            "pendientes": len(issues),
        },
    }


def select_items(catalog, options):
    categories = options.get("categorias")
    if categories is not None and (
        not isinstance(categories, list) or not all(isinstance(c, str) for c in categories)
    ):
        raise ValueError("La selección de categorías no es válida.")
    sale_type = options.get("tipo", "todos")
    if sale_type not in ("todos", "fraccion", "unidad"):
        raise ValueError("El tipo de venta no es válido.")
    return [
        row for row in catalog["productos"]
        if (categories is None or row["categoria"] in categories)
        and (sale_type == "todos" or row["tipo"] == sale_type)
    ]


def page_settings(options):
    columns = options.get("columnas", 3)
    if type(columns) is not int or columns not in (2, 3, 4):
        raise ValueError("Elige 2, 3 o 4 columnas.")
    paper = options.get("papel", "carta")
    if paper not in ("carta", "a4"):
        raise ValueError("Elige papel Carta o A4.")
    return columns, letter if paper == "carta" else A4


def barcode(code, available_width):
    units = Code128(code, barWidth=1, lquiet=10, rquiet=10).width
    module = min(0.33 * mm, available_width / units)
    if module < MIN_MODULE:
        raise ValueError(
            f"El código {code} es demasiado largo para esta cantidad de columnas. "
            "Selecciona menos columnas para conservar su legibilidad."
        )
    return Code128(
        code, barWidth=module, barHeight=BAR_HEIGHT,
        quiet=True, lquiet=10 * module, rquiet=10 * module,
        humanReadable=False,
    )


@lru_cache(maxsize=1024)
def barcode_svg(code):
    if not re.fullmatch(r"[0-9]{1,32}", code):
        raise ValueError("Código de barras inválido.")
    drawing = createBarcodeDrawing(
        "Code128", value=code, barWidth=1, barHeight=35,
        quiet=True, lquiet=10, rquiet=10, humanReadable=False,
    )
    return renderSVG.drawToString(drawing).encode("utf-8")


def wrap_text(text, width, font=FONT_BOLD, size=9.2):
    lines, line = [], ""
    for word in text.split():
        candidate = (line + " " + word).strip()
        if pdfmetrics.stringWidth(candidate, font, size) <= width:
            line = candidate
            continue
        if line:
            lines.append(line)
            line = ""
        for char in word:
            if line and pdfmetrics.stringWidth(line + char, font, size) > width:
                lines.append(line)
                line = ""
            line += char
    if line:
        lines.append(line)
    return lines or [""]


def plan_pages(items, columns, page_size):
    """Plan compartido para paginar sin cortar tarjetas ni dejar títulos solos."""
    register_fonts()
    page_width, page_height = page_size
    card_width = (page_width - 2 * MARGIN - (columns - 1) * GAP) / columns
    text_width = card_width - 6 * mm
    top = page_height - 28 * mm
    pages, blocks = [], []
    y = top
    groups = {}
    for item in items:
        groups.setdefault(item["categoria"], []).append(item)
    for category, products in groups.items():
        chunks = []
        for start in range(0, len(products), columns):
            cards = []
            for item in products[start:start + columns]:
                lines = wrap_text(item["nombre"], text_width)
                symbol = barcode(item["codigo"], text_width)
                cards.append({"item": item, "lines": lines, "symbol": symbol})
            height = max(27 * mm, 30 + BAR_HEIGHT + max(len(c["lines"]) for c in cards) * 11)
            if CATEGORY_HEIGHT + height > top - BOTTOM:
                raise ValueError("Un nombre es demasiado largo para la hoja. Acórtalo en el CSV.")
            chunks.append((cards, height))
        if y - CATEGORY_HEIGHT - chunks[0][1] < BOTTOM:
            if blocks:
                pages.append(blocks)
            blocks, y = [], top
        blocks.append({"kind": "category", "text": category, "y": y})
        y -= CATEGORY_HEIGHT
        for cards, height in chunks:
            if y - height < BOTTOM:
                pages.append(blocks)
                blocks, y = [], top
                blocks.append({"kind": "category", "text": category + " (continuación)", "y": y})
                y -= CATEGORY_HEIGHT
            blocks.append({"kind": "row", "cards": cards, "y": y, "height": height})
            y -= height
        y -= 3 * mm
    if blocks:
        pages.append(blocks)
    return pages, card_width


def generate_pdf(items, options):
    if not items:
        raise ValueError("No hay productos con código válido para esta selección.")
    columns, page_size = page_settings(options)
    pages, card_width = plan_pages(items, columns, page_size)
    output = io.BytesIO()
    pdf = canvas.Canvas(output, pagesize=page_size, pageCompression=1)
    pdf.setTitle("Catálogo de caja")
    pdf.setAuthor("Generador de catálogo POS")
    width, height = page_size
    for number, blocks in enumerate(pages, 1):
        pdf.setFillColor(colors.black)
        pdf.setFont(FONT_BOLD, 14)
        pdf.drawString(MARGIN, height - 14 * mm, "Catálogo de caja")
        pdf.setFont(FONT, 8)
        pdf.drawString(MARGIN, height - 20 * mm, f"{len(items)} productos · Consulta por categoría")
        pdf.setStrokeColor(colors.HexColor("#CBD0CE"))
        pdf.line(MARGIN, height - 23 * mm, width - MARGIN, height - 23 * mm)
        for block in blocks:
            if block["kind"] == "category":
                y = block["y"]
                pdf.setFillColor(colors.HexColor("#E9EEEB"))
                pdf.rect(MARGIN, y - 6.5 * mm, width - 2 * MARGIN, 6.5 * mm, fill=1, stroke=0)
                pdf.setFillColor(colors.black)
                heading_size = 10
                while pdfmetrics.stringWidth(block["text"], FONT_BOLD, heading_size) > width - 2 * MARGIN - 6 * mm:
                    heading_size -= 0.5
                pdf.setFont(FONT_BOLD, heading_size)
                pdf.drawString(MARGIN + 3 * mm, y - 4.6 * mm, block["text"])
                continue
            bottom = block["y"] - block["height"]
            for column, card in enumerate(block["cards"]):
                x = MARGIN + column * (card_width + GAP)
                pdf.setStrokeColor(colors.HexColor("#D8DEDA"))
                pdf.setLineWidth(0.4)
                pdf.roundRect(x, bottom + 1 * mm, card_width, block["height"] - 2 * mm, 2 * mm, fill=0)
                pdf.setFillColor(colors.black)
                pdf.setFont(FONT_BOLD, 9.2)
                for line_index, line in enumerate(card["lines"]):
                    pdf.drawCentredString(x + card_width / 2, block["y"] - 13 - line_index * 11, line)
                symbol = card["symbol"]
                symbol.drawOn(pdf, x + (card_width - symbol.width) / 2, bottom + 16)
                pdf.setFont(FONT, 7.2)
                pdf.drawCentredString(x + card_width / 2, bottom + 6, card["item"]["codigo"])
        pdf.setFillColor(colors.HexColor("#4F5A54"))
        pdf.setFont(FONT, 7)
        pdf.drawString(MARGIN, 9 * mm, "Imprimir a tamaño real (100%).")
        pdf.drawRightString(width - MARGIN, 9 * mm, f"Página {number} de {len(pages)}")
        pdf.showPage()
    pdf.save()
    return output.getvalue(), len(pages)


class CatalogServer(ThreadingHTTPServer):
    daemon_threads = True
    initial_csv = None


class Handler(BaseHTTPRequestHandler):
    server_version = "CatalogoPOS/1.0"

    def send_data(self, content, content_type, status=200, extra_headers=None):
        self.send_response(status)
        self.send_header("Content-Type", content_type)
        self.send_header("Content-Length", str(len(content)))
        self.send_header("Cache-Control", "no-store")
        self.send_header("X-Content-Type-Options", "nosniff")
        for name, value in (extra_headers or {}).items():
            self.send_header(name, value)
        self.end_headers()
        try:
            self.wfile.write(content)
        except (BrokenPipeError, ConnectionResetError):
            pass

    def send_json(self, value, status=200):
        self.send_data(json.dumps(value, ensure_ascii=False).encode("utf-8"), "application/json; charset=utf-8", status)

    def do_GET(self):
        parsed = urlparse(self.path)
        try:
            if parsed.path == "/":
                self.send_data((BASE_DIR / "catalogo_barras.html").read_bytes(), "text/html; charset=utf-8")
            elif parsed.path == "/api/inicial":
                if self.server.initial_csv is None:
                    self.send_json({"archivo": None})
                else:
                    raw = self.server.initial_csv.read_bytes()
                    catalog = read_catalog(raw)
                    self.send_json({
                        **catalog, "archivo": self.server.initial_csv.name,
                        "csv": base64.b64encode(raw).decode("ascii"),
                    })
            elif parsed.path == "/codigo.svg":
                code = parse_qs(parsed.query).get("codigo", [""])[0]
                self.send_data(barcode_svg(code), "image/svg+xml")
            elif parsed.path == "/favicon.ico":
                self.send_data(b"", "image/x-icon", 204)
            else:
                self.send_json({"error": "Ruta no encontrada."}, 404)
        except (ValueError, OSError) as error:
            self.send_json({"error": str(error)}, 400)

    def do_POST(self):
        path = urlparse(self.path).path
        if path not in ("/api/analizar", "/api/pdf"):
            self.send_json({"error": "Ruta no encontrada."}, 404)
            return
        try:
            length = int(self.headers.get("Content-Length", "0"))
            if not 0 < length <= MAX_REQUEST_BYTES:
                raise ValueError("El archivo o la solicitud excede el tamaño permitido.")
            body = self.rfile.read(length)
            if path == "/api/analizar":
                self.send_json(read_catalog(body))
                return
            request = json.loads(body)
            if not isinstance(request, dict) or not isinstance(request.get("csv"), str):
                raise ValueError("Falta el CSV del catálogo.")
            raw = base64.b64decode(request["csv"], validate=True)
            catalog = read_catalog(raw)
            items = select_items(catalog, request)
            document, pages = generate_pdf(items, request)
            self.send_data(document, "application/pdf", extra_headers={
                "Content-Disposition": 'attachment; filename="catalogo_caja.pdf"',
                "X-Catalogo-Paginas": str(pages),
                "X-Catalogo-Productos": str(len(items)),
            })
        except (ValueError, binascii.Error, UnicodeError) as error:
            self.send_json({"error": str(error)}, 400)

    def log_message(self, fmt, *args):
        # Las imágenes de cada producto no necesitan una línea de log.
        if not self.path.startswith("/codigo.svg"):
            super().log_message(fmt, *args)


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--csv", type=Path, help="CSV que se carga al abrir o recargar la página")
    parser.add_argument("--puerto", type=int, default=8001, help="Puerto local (predeterminado: 8001)")
    parser.add_argument("--host", default="127.0.0.1", help="Dirección de escucha (predeterminada: 127.0.0.1)")
    parser.add_argument("--abrir", action="store_true", help="Abrir la interfaz en el navegador predeterminado")
    args = parser.parse_args()
    if args.csv:
        args.csv = args.csv.expanduser().resolve()
        if not args.csv.is_file():
            parser.error(f"No existe el CSV: {args.csv}")
    register_fonts()
    try:
        server = CatalogServer((args.host, args.puerto), Handler)
    except OSError as error:
        raise SystemExit(f"No se pudo iniciar el servidor: {error}\nPrueba con --puerto 8002.")
    server.initial_csv = args.csv
    display_host = "127.0.0.1" if args.host == "0.0.0.0" else args.host
    url = f"http://{display_host}:{server.server_port}"
    print(f"\nCatálogo de caja: {url}", flush=True)
    if args.csv:
        print(f"CSV inicial: {args.csv}\nRecarga la página después de guardar cambios en ese archivo.", flush=True)
    print("Detener: Ctrl+C.\n", flush=True)
    try:
        if args.abrir:
            try:
                if not webbrowser.open(url):
                    print("Abre la dirección anterior en tu navegador.", flush=True)
            except webbrowser.Error:
                print("No se pudo abrir el navegador. Abre la dirección anterior manualmente.", flush=True)
        server.serve_forever()
    except KeyboardInterrupt:
        print("\nServidor detenido.")
    finally:
        server.server_close()


if __name__ == "__main__":
    main()
