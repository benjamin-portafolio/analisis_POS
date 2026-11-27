import 'dart:io';
import 'package:pos_flutter/application/import/articulo_catalog_import_service.dart';
import 'package:pos_flutter/data/local/import/articulo_import_csv.dart';

void main() {
  const root='/Users/benjamin/Library/CloudStorage/GoogleDrive-benjamin94833@gmail.com/My Drive/Projects/POS/analisis ';
  final report=const ArticuloImportCsv().validar(
    File('$root/outputs/moderna_foto_20261020/productos_carga_masiva.csv').readAsStringSync(),
    catalogo: const ArticuloImportCatalogo(),
  );
  if(!report.importable || report.errores.isNotEmpty || report.productos.length!=14 || report.filasValidas!=14) {
    throw StateError('Importación inválida: ${report.errores}');
  }
  final variants=report.productos.expand((p)=>p.variantes).toList();
  if(!variants.every((v)=>v.precioVentaMinor==1000 && v.precioCosteMinor==700 && !v.seguimientoExistencias && v.codigoBarras!=null) || variants.map((v)=>v.codigoBarras).toSet().length!=14) {
    throw StateError('Precios, códigos o seguimiento incorrectos');
  }
  print('CSV importable: 14 productos, 14 códigos únicos, venta 10.00, coste 7.00, cero errores. Solo validación; sin escribir en base de datos.');
}
