import 'dart:convert';
import 'dart:io';
import 'package:pos_flutter/application/import/articulo_catalog_import_service.dart';
import 'package:pos_flutter/data/local/import/articulo_import_csv.dart';

void main(List<String> args) {
  final reporte = const ArticuloImportCsv().validar(
    File(args.single).readAsStringSync(),
    catalogo: const ArticuloImportCatalogo(),
  );
  if (!reporte.importable || reporte.errores.isNotEmpty) {
    throw StateError(reporte.errores.join('\n'));
  }
  final variantes = reporte.productos.expand((p) => p.variantes).toList();
  if (reporte.productos.length != 34 || reporte.filasValidas != 34 ||
      variantes.length != 34 ||
      variantes.where((v) => v.codigoBarras != null).length != 27 ||
      variantes.any((v) => v.precioVentaMinor <= 0 ||
        v.precioCosteMinor != null || v.seguimientoExistencias)) {
    throw StateError('No se conservaron los datos esperados.');
  }
  print(jsonEncode({
    'importable': reporte.importable,
    'productos': reporte.productos.length,
    'filas_validas': reporte.filasValidas,
    'con_codigo': 27,
    'sin_codigo': 7,
    'errores': reporte.errores.length,
    'escrituras_base_datos': 0,
  }));
}
