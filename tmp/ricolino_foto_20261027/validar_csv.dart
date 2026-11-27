import 'dart:io';
import 'package:pos_flutter/application/import/articulo_catalog_import_service.dart';
import 'package:pos_flutter/data/local/import/articulo_import_csv.dart';

void main() {
  final content=File('outputs/ricolino_foto_20261027/productos_carga_masiva.csv').readAsStringSync();
  final report=const ArticuloImportCsv().validar(content,catalogo:const ArticuloImportCatalogo());
  if(!report.importable || report.errores.isNotEmpty || report.productos.length!=14 || report.filasValidas!=14) {
    throw StateError('CSV inválido: ${report.errores}');
  }
  final variants=report.productos.expand((p)=>p.variantes).toList();
  if(!variants.every((v)=>v.precioVentaMinor==1800 && v.precioCosteMinor==null && !v.seguimientoExistencias && v.codigoBarras!=null) || variants.map((v)=>v.codigoBarras).toSet().length!=14) {
    throw StateError('Valores inesperados');
  }
  print('VALIDADO: 14 productos importables, 14 códigos únicos, venta 18 MXN, coste vacío, sin seguimiento de existencias, cero errores. Sin escritura en base de datos.');
}
