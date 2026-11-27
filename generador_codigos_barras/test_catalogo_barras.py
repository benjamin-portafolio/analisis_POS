"""Pruebas de importación, códigos ambiguos, paginación y flujo HTTP."""

import base64
import csv
import io
import json
import tempfile
import threading
import unittest
from pathlib import Path
from urllib.error import HTTPError
from urllib.request import Request, urlopen

import generar_catalogo_barras as app


def sample(rows, delimiter=",", encoding="utf-8-sig"):
    output = io.StringIO(newline="")
    writer = csv.writer(output, delimiter=delimiter)
    writer.writerow(["categoria", "nombre_articulo", "nombre_variante", "tipo_venta", "codigo_barras"])
    writer.writerows(rows)
    return output.getvalue().encode(encoding)


class CatalogTests(unittest.TestCase):
    def test_preserves_identifiers_and_combines_variant(self):
        data = app.read_catalog(sample([
            ["Frutas", "Manzana", "roja", "fraccion", "00123456"],
            ["Verduras", "Papa", "", "fraccion", "123"],
        ]))
        self.assertEqual(data["productos"][0]["nombre"], "Manzana - roja")
        self.assertEqual(data["productos"][0]["codigo"], "00123456")

    def test_excel_encodings_and_separators(self):
        for delimiter, encoding in [(";", "cp1252"), ("\t", "utf-16"), (",", "utf-8-sig")]:
            with self.subTest(encoding=encoding):
                data = app.read_catalog(sample([["Frutas", "Piña, mediana", "", "fraccion", "007"]], delimiter, encoding))
                self.assertEqual(data["productos"][0]["nombre"], "Piña, mediana")
                self.assertEqual(data["productos"][0]["codigo"], "007")

    def test_duplicate_codes_excluded_across_categories_and_sale_types(self):
        data = app.read_catalog(sample([
            ["Verduras", "Papa", "", "fraccion", "123"],
            ["Frutas", "Manzana", "", "unidad", "123"],
            ["Verduras", "Cebolla", "", "fraccion", "124"],
        ]))
        selection = app.select_items(data, {"tipo": "fraccion", "categorias": ["Verduras"]})
        self.assertEqual([p["codigo"] for p in selection], ["124"])
        self.assertEqual(data["resumen"]["codigos_repetidos"], 1)
        self.assertEqual(data["resumen"]["filas_repetidas"], 2)

    def test_missing_scientific_and_invalid_codes_not_rewritten(self):
        values = ["", "1.234E+12", "123.0", "ABC", "9" * 33]
        data = app.read_catalog(sample([["", "Producto " + str(i), "", "unidad", value] for i, value in enumerate(values)]))
        self.assertFalse(data["productos"])
        self.assertEqual([p["codigo"] for p in data["pendientes"]], values)

    def test_unicode_digits_normalized_like_pos(self):
        data = app.read_catalog(sample([["", "Papa", "", "fraccion", "００１２"]]))
        self.assertEqual(data["productos"][0]["codigo"], "0012")
        self.assertEqual(data["productos"][0]["categoria"], "Sin categoría")

    def test_bad_csv_reports_useful_error(self):
        for raw in [b"", b"articulo,codigo\nPapa,123", b"nombre_articulo,codigo_barras\nPapa,123,extra"]:
            with self.subTest(raw=raw), self.assertRaises(ValueError):
                app.read_catalog(raw)

    def test_category_and_names_sorted_accent_insensitive(self):
        data = app.read_catalog(sample([
            ["", "Zanahoria", "", "fraccion", "1"],
            ["Verduras", "Éjote", "", "fraccion", "2"],
            ["verduras", "Apio", "", "fraccion", "3"],
            ["Frutas", "Árbol", "", "unidad", "4"],
        ]))
        self.assertEqual([p["nombre"] for p in data["productos"]], ["Árbol", "Apio", "Éjote", "Zanahoria"])
        self.assertEqual(len({p["categoria"] for p in data["productos"]}), 3)

    def test_text_wrap_preserves_long_words(self):
        app.register_fonts()
        name = "Jitomate " + "extraordinariamentegrande" * 2
        lines = app.wrap_text(name, 70)
        self.assertEqual("".join(lines).replace(" ", ""), name.replace(" ", ""))
        self.assertTrue(all(app.pdfmetrics.stringWidth(line, app.FONT_BOLD, 9.2) <= 70 for line in lines))

    def test_pdf_pagination_repeats_category_and_keeps_cards_whole(self):
        rows = [["Verduras", "Producto largo número " + str(i), "Presentación especial", "fraccion", f"{i:08}"] for i in range(75)]
        data = app.read_catalog(sample(rows))
        pages, _ = app.plan_pages(data["productos"], 3, app.letter)
        self.assertGreater(len(pages), 1)
        seen = []
        for page in pages:
            self.assertEqual(page[0]["kind"], "category")
            self.assertNotEqual(page[-1]["kind"], "category")
            for block in page:
                if block["kind"] == "row":
                    self.assertGreaterEqual(block["y"] - block["height"], app.BOTTOM)
                    seen.extend(card["item"]["codigo"] for card in block["cards"])
        self.assertEqual(seen, [p["codigo"] for p in data["productos"]])
        self.assertIn("continuación", pages[1][0]["text"])
        pdf, count = app.generate_pdf(data["productos"], {"columnas": 3})
        self.assertTrue(pdf.startswith(b"%PDF-"))
        self.assertEqual(count, len(pages))

    def test_long_codes_require_more_room_instead_of_narrow_bars(self):
        data = app.read_catalog(sample([["Frutas", "Piña", "", "fraccion", "12345678901234567890123456789012"]]))
        with self.assertRaisesRegex(ValueError, "menos columnas"):
            app.generate_pdf(data["productos"], {"columnas": 4})
        pdf, pages = app.generate_pdf(data["productos"], {"columnas": 2})
        self.assertTrue(pdf.startswith(b"%PDF-"))
        self.assertEqual(pages, 1)

    def test_no_selection_cannot_create_empty_pdf(self):
        with self.assertRaisesRegex(ValueError, "No hay productos"):
            app.generate_pdf([], {})


class HTTPTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.server = app.CatalogServer(("127.0.0.1", 0), app.Handler)
        cls.thread = threading.Thread(target=cls.server.serve_forever, daemon=True)
        cls.thread.start()
        cls.url = "http://127.0.0.1:" + str(cls.server.server_port)

    @classmethod
    def tearDownClass(cls):
        cls.server.shutdown()
        cls.server.server_close()
        cls.thread.join()

    def test_upload_preview_pdf_and_invalid_request(self):
        raw = sample([["Verduras", "Papa blanca", "", "fraccion", "00001234"]])
        with urlopen(self.url) as response:
            self.assertIn(b"Descargar PDF", response.read())
        with urlopen(Request(self.url + "/api/analizar", raw, {"Content-Type": "text/csv"})) as response:
            self.assertEqual(json.load(response)["resumen"]["listos"], 1)
        with urlopen(self.url + "/codigo.svg?codigo=00001234") as response:
            self.assertIn(b"<svg", response.read())
        payload = json.dumps({"csv": base64.b64encode(raw).decode(), "tipo": "fraccion", "categorias": ["Verduras"]}).encode()
        with urlopen(Request(self.url + "/api/pdf", payload, {"Content-Type": "application/json"})) as response:
            self.assertEqual(response.headers["Content-Type"], "application/pdf")
            self.assertEqual(response.headers["X-Catalogo-Productos"], "1")
            self.assertTrue(response.read().startswith(b"%PDF-"))
        with self.assertRaises(HTTPError) as error:
            urlopen(Request(self.url + "/api/pdf", b"[]"))
        self.assertEqual(error.exception.code, 400)

    def test_initial_csv_is_reloaded_and_never_modified(self):
        with tempfile.TemporaryDirectory() as folder:
            path = Path(folder) / "catalogo.csv"
            raw = sample([["Verduras", "Papa", "", "fraccion", "00123"]])
            path.write_bytes(raw)
            self.server.initial_csv = path
            try:
                with urlopen(self.url + "/api/inicial") as response:
                    self.assertEqual(json.load(response)["productos"][0]["codigo"], "00123")
                self.assertEqual(path.read_bytes(), raw)
                updated = sample([["Verduras", "Papa blanca", "", "fraccion", "00123"]])
                path.write_bytes(updated)
                with urlopen(self.url + "/api/inicial") as response:
                    self.assertEqual(json.load(response)["productos"][0]["nombre"], "Papa blanca")
                self.assertEqual(path.read_bytes(), updated)
            finally:
                self.server.initial_csv = None


if __name__ == "__main__":
    unittest.main()
