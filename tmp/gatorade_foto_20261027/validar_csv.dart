import 'dart:io';
import 'package:pos_flutter/application/import/articulo_catalog_import_service.dart';
import 'package:pos_flutter/data/local/import/articulo_import_csv.dart';

void main() {
  final content = File('outputs/gatorade_foto_20261027/productos_carga_masiva.csv').readAsStringSync();
  final report = const ArticuloImportCsv().validar(content, catalogo: const ArticuloImportCatalogo());
  if (!report.importable || report.errores.isNotEmpty || report.productos.length != 5 || report.filasValidas != 5) {
    throw StateError('CSV inválido: ${report.errores}');
  }
  final variants = report.productos.expand((p) => p.variantes).toList();
  if (!variants.every((v) => v.precioVentaMinor == 2900 && v.precioCosteMinor == null && !v.seguimientoExistencias && v.codigoBarras != null) || variants.map((v) => v.codigoBarras).toSet().length != 5 || !variants.any((v) => v.codigoBarras == '036731324009')) {
    throw StateError('Valores inesperados o cero inicial perdido');
  }
  print('VALIDADO: 5 productos importables, 5 códigos únicos, venta 29 MXN, coste vacío, sin seguimiento de existencias, cero errores. Catálogo de validación vacío; no verifica duplicados del negocio. Sin escritura en base de datos.');
}
