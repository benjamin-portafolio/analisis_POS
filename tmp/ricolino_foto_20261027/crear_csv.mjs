import fs from 'node:fs/promises';
import path from 'node:path';
import assert from 'node:assert/strict';
import {Workbook} from '@oai/artifact-tool';

const root=process.cwd();
const out=path.join(root,'outputs/ricolino_foto_20261027');
const tmp=path.join(root,'tmp/ricolino_foto_20261027');
const prices='https://minisuper-el-tapatio.ps.me/category/ricolino';
const jolys='https://jolys.catalog.kyte.site/ricolino';
const catalog='https://www.scribd.com/document/1077202775/t-i-Catalogo-2026';
const items=[
 ['Dulcigomas',70,'7500810004425',jolys,'Gramaje tomado del comercio; no se distingue completo en la foto.'],
 ['Lunetas',59,'7500810004357',jolys,'Gramaje tomado del comercio; confirmar en envase.'],
 ['Chocoretas',53,'7500810004302',jolys,'53 g legible en foto. JOLYS describe 50 g para el mismo código; se conserva el gramaje de la foto y la ficha de precios.'],
 ['Kranky',53,'7500810004319',jolys,'Gramaje tomado del comercio; confirmar en envase.'],
 ['Pasitas con chocolate',53,'7500810004340','https://www.super-deli.com.mx/ricolino/433-ricolino-pasitas-chocolate-55-grs.html','La ficha de Super Deli titula 53 g; su URL e imagen dicen 55 g. Confirmar gramaje del envase.'],
 ['Panditas Ácidos',60,'7500810004388','https://www.fpsf.mx/products/panditas-acidos-ricolino-52-5-g','Ficha titulada 60 g; URL menciona 52.5 g. Existen también bolsas de 65 g; confirmar presentación física.'],
 ['Panditas Rellenos',60,'7500810004418','https://superalfred.com/producto/panditas-rellenos-ricolino-60gr/','Gramaje tomado del comercio; confirmar en envase.'],
 ['Panditas Rojos',60,'7500810004395',catalog,'El código coincide con catálogo de Farmacia Alay 2026. Hay presentaciones de 65 g; confirmar bolsa de la foto.'],
 ['Panditas Enchilados',60,'7500810004401','https://farmaciasanjorge.com/products/34850','La ficha declara este EAN y un SKU distinto 7622202282225; validar el código impreso.'],
 ['Panditas Clásicos',60,'7500810004371','https://www.derayomandados.com/derayo/compras/producto/panditas-clasicos-ricolino-60g/7500810004371/','Dos frentes visibles de Clásicos se agrupan en un solo artículo; no se cuentan como existencias. Hay bolsas de 65 g; confirmar.'],
 ['Gomilocas Hamburguesas',63,'7500810004456',jolys,'Bolsa naranja inferior parcialmente tapada: identificación visual probable por texto y diseño. Confirmar variedad y 63 g.'],
 ['Gomilocas Pingüinos',60,'7500810004449',jolys,'JOLYS describe 55 g; Walmart y la ficha de precios describen 60 g. Se usa 60 g como referencia por confirmar.'],
 ['Gomilocas Dientes',60,'7500810004432',jolys,'Gramaje tomado del comercio; confirmar en envase.'],
 ['Paleta Payaso',45,'7501000278404','https://www.super-deli.com.mx/ricolino/431-ricolino-paleta-payaso-45-gr.html','Varias paletas visibles agrupadas en un solo artículo; confirmar presentación de 45 g.'],
];
const headers=['categoria','nombre_articulo','tipo_venta','unidad_venta','nombre_variante','precio_venta','precio_coste','seguimiento_existencias','existencias','codigo_barras'];
const rows=items.map(([name,g,code])=>[null,`Ricolino ${name} ${g} g`,'unidad',null,null,18,null,'no',null,code]);
const refHeaders=['nombre_articulo','estado','contenido_g_referencia','precio_venta_referencia_mxn','codigo_barras_investigado','fuente_precio_y_tamano','fuente_codigo','fecha_consulta','observaciones'];
const common='Precio minorista publicado de referencia; ajustar al negocio. Código investigado en internet, no leído del reverso. Sin coste ni existencias proporcionados.';
const refs=items.map(([name,g,code,source,note],i)=>[rows[i][1],'CARGA_CON_REFERENCIA_POR_COTEJAR',g,18,code,prices,source,'2026-10-27',`${note} ${common}`]);
refs.push(['Ricolino Panditas Boo','PENDIENTE_NO_INCLUIDO_EN_CARGA',null,null,null,'https://www.soriana.com/buscar?q=Panditas','https://www.tiendamondelez.cr/ricolino--gomitas--panditas--boo-52-5g/p','2026-10-27','Variedad visible en foto. No se confirma peso ni EAN unitario mexicano. Mondelez Costa Rica publica 52.5 g con código comercial de 14 dígitos; otro catálogo de Costa Rica publica 70 g y Soriana 225 g. No se asigna ninguno al envase fotografiado. Pendiente leer contenido neto y código del reverso y confirmar precio.']);
for(const [, ,code] of items){
 assert.match(code,/^\d{13}$/);
 const sum=[...code.slice(0,-1)].reduce((s,n,i)=>s+Number(n)*(i%2?3:1),0);
 assert.equal((10-sum%10)%10,Number(code.at(-1)));
}
assert.equal(new Set(items.map(i=>i[2])).size,14);
const wb=Workbook.create();
const s=wb.worksheets.add('Carga');
const r=wb.worksheets.add('Revision');
s.getRange('A1:J15').values=[headers,...rows];
r.getRange('A1:I16').values=[refHeaders,...refs];
for(const sheet of [s,r]){
 const range=sheet.getUsedRange();
 range.format.font={name:'Arial',size:10};
 range.format.columnWidth=23;
 range.format.rowHeight=29;
 sheet.showGridLines=false;
 const h=sheet.getRange(sheet===s?'A1:J1':'A1:I1');
 h.format={fill:'#334155',font:{name:'Arial',size:10,bold:true,color:'#FFFFFF'},rowHeight:42,wrapText:true};
}
s.getRange('B1:B15').format.columnWidth=48;
s.getRange('F2:G15').setNumberFormat('0.00');
s.getRange('J2:J15').setNumberFormat('0000000000000');
r.getRange('A1:A16').format.columnWidth=48;
r.getRange('B1:B16').format.columnWidth=36;
r.getRange('E2:E16').setNumberFormat('0000000000000');
r.getRange('F1:I16').format.columnWidth=65;
r.getRange('F1:I16').format.wrapText=true;
r.getRange('A2:I16').format.rowHeight=125;
wb.recalculate();
assert.deepEqual(s.getRange('A1:J15').values,[headers,...rows]);
console.log((await wb.inspect({kind:'table',range:'Carga!B1:J4',tableMaxRows:4,tableMaxCols:9,maxChars:1800})).ndjson);
for(const [sheet,range,file] of [['Carga','B1:J15','carga.png'],['Revision','A1:E16','revision.png'],['Revision','F1:I16','fuentes.png']]){
 const blob=await wb.render({sheetName:sheet,range,scale:1,format:'png'});
 await fs.writeFile(path.join(tmp,file),new Uint8Array(await blob.arrayBuffer()));
}
const quote=v=>{const t=v==null?'':String(v);return /[",\r\n]/.test(t)?'"'+t.replaceAll('"','""')+'"':t;};
const csv=data=>'\uFEFF'+data.map(row=>row.map(quote).join(',')).join('\r\n')+'\r\n';
await fs.writeFile(path.join(out,'productos_carga_masiva.csv'),csv(s.getRange('A1:J15').values));
await fs.writeFile(path.join(out,'fuentes_y_revision.csv'),csv(r.getRange('A1:I16').values));
console.log(JSON.stringify({productos_carga:14,pendientes:1,precio_referencia_mxn:18,codigos_unicos:14}));
