import 'dart:io';
import 'package:pos_flutter/application/import/articulo_catalog_import_service.dart';
import 'package:pos_flutter/data/local/import/articulo_import_csv.dart';

void main() {
  final content = File('outputs/maizena_dgari_fotos_20261027/productos_carga_masiva.csv').readAsStringSync();
  final report = const ArticuloImportCsv().validar(content, catalogo: const ArticuloImportCatalogo());
  if (!report.importable || report.errores.isNotEmpty || report.productos.length != 19 || report.filasValidas != 19) {
    throw StateError('CSV inválido: ${report.errores}');
  }
  final variants = report.productos.expand((p) => p.variantes).toList();
  if (variants.length != 19 || variants.map((v) => v.codigoBarras).toSet().length != 19 ||
      !variants.every((v) => v.precioCosteMinor == null && !v.seguimientoExistencias && v.codigoBarras != null) ||
      variants.where((v) => v.precioVentaMinor == 1350).length != 5 ||
      variants.where((v) => v.precioVentaMinor == 1190).length != 14) {
    throw StateError('Valores de carga inesperados');
  }
  print('VALIDADO: 19 productos importables, 19 códigos únicos, 5 precios de 13.50 MXN y 14 de 11.90 MXN, coste vacío, sin seguimiento de existencias, cero errores. Catálogo vacío: no verifica duplicados del negocio. Sin escritura en base de datos.');
}
