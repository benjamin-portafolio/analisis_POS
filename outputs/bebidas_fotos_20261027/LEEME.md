# Bebidas identificadas en las seis fotografías

Consulta: 27 de octubre de 2026. Moneda: MXN por envase individual.

- `productos_carga_masiva.csv`: 34 artículos en el contrato de 10 columnas del POS; UTF-8 con BOM, coma y CRLF. Venta por unidad, sin categoría, costo ni inventario inicial. Seguimiento de existencias desactivado.
- `fuentes_y_revision.csv`: las 36 presentaciones identificadas, las fuentes de precio y código, candidatos que NO se cargan y observaciones de identificación. Este archivo es de consulta y no se importa al POS.
- Dos presentaciones están fuera de carga: Peñafiel y Mineralita pequeña, porque el contenido no es legible. Sus precios y códigos de referencia son condicionales, no identificaciones de las botellas.
- Siete artículos de carga no llevan barcode: Mineralita 2 L, Jarritos Uva sin gas 2 L y los cinco Jumex. No se inventaron códigos. Los candidatos publicados se conservan solo en revisión cuando la versión de envase o fórmula no está confirmada.
- Cuatro precios son estimaciones por comparación: Jarritos Uva, Limón y Tamarindo de 600 ml, y Manzana 2 L. Uva sin gas 2 L y Jumex Mango-Manzana 60% tienen precios de presentaciones comerciales similares, pendientes de confirmar. Los demás precios proceden de publicaciones comerciales o de etiquetas visibles en las fotos.
- Los precios son referencias, no costos del proveedor ni precios aprobados de la tienda; pueden cambiar por zona, disponibilidad y promoción. Se conservaron precios impresos visibles de $26 para Limón, Mandarina y Tamarindo de 2 L y de $10 para Skarch pequeña.
- Los códigos se obtuvieron de fichas comerciales y catálogos, nunca de la lectura del reverso de estas fotos. Validar físicamente antes de usar el escáner, en especial referencias históricas y marcas con varios embotelladores. La comprobación matemática del dígito no demuestra correspondencia con una botella.
- Skarch pequeña se identificó como 600 ml por su presentación comercial; Jarritos Manzana 2 L por su etiqueta y Red Cola 2 L por proporción. Revisar estas inferencias antes de cargar.
- Se omitieron productos de fondo parcialmente tapados o sin presentación identificable y se eliminaron duplicados entre fotografías.

La validación se ejecuta con el parser real `ArticuloImportCsv`, usando un catálogo vacío y sin modificar la base de datos. El catálogo real puede rechazar nombres ya existentes.
