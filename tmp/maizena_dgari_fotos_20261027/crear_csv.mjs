import fs from 'node:fs/promises';
import path from 'node:path';
import assert from 'node:assert/strict';
import { Workbook } from '@oai/artifact-tool';

const out=path.resolve('outputs/maizena_dgari_fotos_20261027');
const tmp=path.resolve('tmp/maizena_dgari_fotos_20261027');
const catalogo='https://assets.zyrosite.com/YleW16k8Xgi6neqJ/catalogo_dgari_agosto2024-ctxto-dgari-YrDJKwvVa0sLgr1R.pdf';
const scorpion='https://www.scorpion.com.mx/tienda/alimentos-y-despensa/harina-y-reposteria/gelatina.html';
const gb='https://www.lagranbodega.com.mx/';
const items=[
 ['Maizena Atole Coco 47 g',47,'7501005145442',13.50,gb+'maizena-fecula-de-maiz-para-preparar-atole-coco-47-gr/p',gb+'maizena-fecula-de-maiz-para-preparar-atole-coco-47-gr/p','Foto 1: izquierda superior','Sabor y contenido visibles.'],
 ['Maizena Atole Cajeta 47 g',47,'7501005107297',13.50,'https://www.scorpion.com.mx/tienda/25404-25404.html','https://www.scorpion.com.mx/tienda/25404-25404.html','Foto 1: centro superior','Sabor y contenido visibles.'],
 ['Maizena Atole Nuez 47 g',47,'7501005107150',13.50,'https://www.scorpion.com.mx/tienda/fecula-de-maiz-maizena-nuez-47-gr-25498.html','https://www.scorpion.com.mx/tienda/fecula-de-maiz-maizena-nuez-47-gr-25498.html','Foto 1: derecha superior','Sabor y contenido visibles. El 13 manuscrito no se usa como precio vigente.'],
 ['Maizena Atole Fresa 47 g',47,'7501005106801',13.50,gb+'maizena-fecula-de-maiz-para-preparar-atole-fresa-47-gr/p','https://www.chedraui.com.mx/atole-maizena-sabor-fresa-47g-3160327/p','Foto 1: centro inferior','Sabor y contenido visibles.'],
 ['Maizena Atole Chocolate 45 g',45,'7501005107013',13.50,gb+'maizena-fecula-de-maiz-para-preparar-atole-chocolate-45-gr/p',gb+'maizena-fecula-de-maiz-para-preparar-atole-chocolate-45-gr/p','Foto 1: derecha inferior','Sabor y contenido visibles; chocolate es 45 g.'],
 ...[
  ['Cereza','agua','735257002445','superior 1'],
  ['Frambuesa','agua','735257002520','superior 2'],
  ['Nuez','leche','735257002667','superior 3'],
  ['Anís','agua','735257002575','superior 4'],
  ['Fresa','agua','735257002513','superior 5'],
  ['Vainilla','leche','735257002636','superior 6'],
  ['Jerez','agua','735257002506','superior 7'],
  ['Fresa','leche','735257002643','inferior 1'],
  ['Uva','agua','735257002452','inferior 2'],
  ['Pistache','leche','735257002681','inferior 3'],
  ['Rompope','leche','735257002629','inferior 4'],
  ['Chocolate','leche','735257002650','inferior 5'],
  ['Piña','agua','735257002469','inferior 6'],
  ['Mango','agua','735257002582','inferior 7'],
 ].map(([sabor,base,code,pos])=>[`D'Gari Gelatina ${sabor} para ${base} 120 g`,120,code,11.90,scorpion,catalogo,`Foto 2 girada: fila ${pos} (izquierda a derecha)`,'Sabor y preparación identificados en frente; presentación 120 g cotejada con catálogo. UPC de unidad de catálogo 2024, página 1; no usar DUN14 de caja.'])
];
assert.equal(items.length,19);
assert.equal(new Set(items.map(x=>x[2])).size,19);
for(const [,g,code,price] of items){
 assert(g>0 && price>0);
 assert.match(code,/^(\d{12}|\d{13})$/);
 const sum=[...code.slice(0,-1)].reverse().reduce((s,n,i)=>s+Number(n)*(i%2===0?3:1),0);
 assert.equal((10-sum%10)%10,Number(code.at(-1)),code);
}
const headers=['categoria','nombre_articulo','tipo_venta','unidad_venta','nombre_variante','precio_venta','precio_coste','seguimiento_existencias','existencias','codigo_barras'];
const rows=items.map(([name,g,code,price])=>[null,name,'unidad',null,null,price,null,'no',null,code]);
const rh=['nombre_articulo','contenido_neto_g','codigo_barras_referencia','precio_venta_referencia_mxn','fuente_precio','fuente_codigo','fecha_consulta','ubicacion_foto','estado_codigo','observaciones'];
const refs=items.map(([name,g,code,price,fp,fc,pos,note])=>[name,g,code,price,fp,fc,'2026-10-27',pos,'CATALOGO_WEB_POR_COTEJAR_EN_ENVASE',note+' Código no visible en las fotos; cotejar con el sobre antes de usar escáner. Precio web por sobre individual, sujeto a tienda y ubicación; se usa como referencia de venta, no coste. Categoría vacía y seguimiento de existencias desactivado; no se infiere inventario por foto.']);
const wb=Workbook.create();
const s=wb.worksheets.add('Carga');
const r=wb.worksheets.add('Fuentes');
s.getRange('A1:J20').values=[headers,...rows];
r.getRange('A1:J20').values=[rh,...refs];
for(const sheet of [s,r]){
 sheet.showGridLines=false;
 sheet.getUsedRange().format.font={name:'Arial',size:10,color:'#172B3A'};
 sheet.getUsedRange().format.columnWidth=24;
 sheet.getUsedRange().format.rowHeight=24;
 sheet.getRange('A1:J1').format.fill='#334155';
 sheet.getRange('A1:J1').format.font={name:'Arial',size:10,bold:true,color:'#FFFFFF'};
 sheet.getRange('A1:J1').format.wrapText=true;
 sheet.getRange('A1:J1').format.rowHeight=38;
}
s.getRange('B1:B20').format.columnWidth=55;
s.getRange('F2:F20').setNumberFormat('0.00');
s.getRange('J2:J20').setNumberFormat('@');
r.getRange('A1:A20').format.columnWidth=55;
r.getRange('C2:C20').setNumberFormat('@');
r.getRange('D2:D20').setNumberFormat('0.00');
r.getRange('E1:F20').format.columnWidth=115;
r.getRange('H1:I20').format.columnWidth=65;
r.getRange('J1:J20').format.columnWidth=230;
items.forEach((p,i)=>{
 s.getRange(`J${i+2}`).setNumberFormat('0'.repeat(p[2].length));
 r.getRange(`C${i+2}`).setNumberFormat('0'.repeat(p[2].length));
});
wb.recalculate();
await fs.mkdir(out,{recursive:true});
await fs.writeFile(path.join(tmp,'inspeccion.ndjson'),(await wb.inspect({kind:'table',range:'Carga!A1:J20',include:'values',tableMaxRows:20,tableMaxCols:10})).ndjson);
for(const [sheet,range,file] of [[s,'B1:F20','vista_carga.png'],[r,'A1:D20','vista_fuentes.png']]){
 const blob=await wb.render({sheetName:sheet.name,range,scale:1,format:'png'});
 await fs.writeFile(path.join(tmp,file),new Uint8Array(await blob.arrayBuffer()));
}
const escape=v=>{ const t=v==null?'':String(v); return /[",\r\n]/.test(t)?'"'+t.replaceAll('"','""')+'"':t; };
const csv=matrix=>'\uFEFF'+matrix.map(row=>row.map(escape).join(',')).join('\r\n')+'\r\n';
assert.deepEqual(s.getRange('A1:J20').values,[headers,...rows]);
assert.deepEqual(r.getRange('A1:J20').values,[rh,...refs]);
await fs.writeFile(path.join(out,'productos_carga_masiva.csv'),csv(s.getRange('A1:J20').values));
await fs.writeFile(path.join(out,'fuentes_y_revision.csv'),csv(r.getRange('A1:J20').values));
console.log(JSON.stringify({productos:19,maizena:5,dgari:14,codigos_unicos_validos:19,out}));
