import fs from 'node:fs/promises';
import path from 'node:path';
import assert from 'node:assert/strict';
import {Workbook} from '@oai/artifact-tool';

const out=path.resolve('outputs/gatorade_foto_20261027');
const tmp=path.resolve('tmp/gatorade_foto_20261027');
const base='https://www.basicos.mx/';
const items=[
 ['Gatorade Uva 1 L','036731324009','bebida-rehidratante-gatorade-uva-1-lts','Sabor legible en etiqueta; 1 L inferido por botella comparable con lima-limón. Código de catálogo por cotejar en envase.'],
 ['Gatorade Moras 1 L','7501022009857','bebida-rehidratante-gatorade-moras-1-lts','Sabor legible en etiqueta; 1 L inferido por botella comparable con lima-limón. Código de catálogo por cotejar en envase.'],
 ['Gatorade Lima-Limón 1 L','036731323002','bebidas-energizantes','Sabor y contenido 1 L legibles en etiqueta. Tapón deportivo visible. Código de catálogo por cotejar en envase.'],
 ['Gatorade Naranja 1 L','036731321008','bebida-rehidratante-gatorade-naranja-1-lts','Sabor legible en etiqueta; 1 L inferido por botella comparable con lima-limón. Código de catálogo por cotejar en envase.'],
 ['Gatorade Ponche de frutas 1 L','036731326003','bebida-rehidratante-gatorade-ponche-de-frutas-1-lts','Etiqueta de frente oculta. La numeración visible del código parece coincidir con 036731326003; el catálogo identifica ponche de frutas 1 L. Cotejar con lectura física.'],
];
const headers=['categoria','nombre_articulo','tipo_venta','unidad_venta','nombre_variante','precio_venta','precio_coste','seguimiento_existencias','existencias','codigo_barras'];
const rows=items.map(([name,code])=>[null,name,'unidad',null,null,29,null,'no',null,code]);
const rh=['nombre_articulo','incluido_en_carga','contenido_ml_referencia','precio_referencia_mxn','codigo_barras','estado_identificacion','fuente_precio_y_tamano','fuente_codigo','fecha_consulta','observaciones'];
const refs=items.map(([name,code,url,note],i)=>[name,'si',1000,29,code,i===2?'SABOR_Y_TAMANO_LEGIBLES':i===4?'SABOR_INFERIDO_POR_CODIGO':'TAMANO_INFERIDO',base+url,i===2?'https://super-millan-bebidas.catalog.kyte.site/bebidas-hidratantes':base+url,'2026-10-27',note+' Precio publicado por botella en MXN; referencia de venta, no coste. No se inventan existencias.']);
refs.push(['Pepsi Kick (botella lateral izquierda)','no',null,null,null,'PENDIENTE_TAMANO',null,null,'2026-10-27','Marca visible, contenido y código no legibles. No se asigna tamaño por comparación ni código de otra presentación.']);
refs.push(['Botellas parcialmente visibles del estante inferior','no',null,null,null,'PENDIENTE_IDENTIFICACION',null,null,'2026-10-27','No se ven etiquetas suficientes para confirmar productos, sabores o tamaños.']);
refs.push(['Botellas detrás de la primera fila','no',null,null,null,'SIN_PRESENTACIONES_NUEVAS_CONFIRMADAS',null,null,'2026-10-27','Las botellas repetidas u ocultas no se cuentan como artículos adicionales ni como inventario.']);
for(const [,code] of items){
 assert.match(code,/^(\d{12}|\d{13})$/);
 const digits=[...code.slice(0,-1)].reverse();
 const sum=digits.reduce((s,n,i)=>s+Number(n)*(i%2===0?3:1),0);
 assert.equal((10-sum%10)%10,Number(code.at(-1)));
}
assert.equal(new Set(items.map(p=>p[1])).size,5);
const wb=Workbook.create();
const s=wb.worksheets.add('Carga');
const r=wb.worksheets.add('Revision');
s.getRange('A1:J6').values=[headers,...rows];
r.getRange('A1:J9').values=[rh,...refs];
for(const sheet of [s,r]){
 sheet.showGridLines=false;
 sheet.getUsedRange().format.font={name:'Calibri',size:11,color:'#172B3A'};
 sheet.getUsedRange().format.columnWidth=24;
 sheet.getUsedRange().format.rowHeight=30;
 sheet.getRange('A1:J1').format.fill='#155E75';
 sheet.getRange('A1:J1').format.font={name:'Calibri',size:11,bold:true,color:'#FFFFFF'};
 sheet.getRange('A1:J1').format.wrapText=true;
 sheet.getRange('A1:J1').format.rowHeight=48;
}
s.getRange('B1:B6').format.columnWidth=36;
r.getRange('A1:A9').format.columnWidth=52;
r.getRange('F1:F9').format.columnWidth=45;
s.getRange('F2:F6').setNumberFormat('0.00');
r.getRange('D2:D9').setNumberFormat('0.00');
items.forEach((p,i)=>{
 s.getRange(`J${i+2}`).setNumberFormat('0'.repeat(p[1].length));
 r.getRange(`E${i+2}`).setNumberFormat('0'.repeat(p[1].length));
});
wb.recalculate();
await fs.mkdir(out,{recursive:true});
await fs.writeFile(path.join(tmp,'inspeccion.ndjson'),(await wb.inspect({kind:'table',range:'Carga!A1:J6',include:'values',tableMaxRows:6,tableMaxCols:10})).ndjson);
for(const [sheet,range,file] of [[s,'B1:F6','vista_carga.png'],[r,'A1:F9','vista_revision.png']]){
 const blob=await wb.render({sheetName:sheet.name,range,scale:1,format:'png'});
 await fs.writeFile(path.join(tmp,file),new Uint8Array(await blob.arrayBuffer()));
}
const escape=v=>{
 const t=v==null?'':String(v);
 return /[",\r\n]/.test(t)?'"'+t.replaceAll('"','""')+'"':t;
};
const csv=matrix=>'\uFEFF'+matrix.map(row=>row.map(escape).join(',')).join('\r\n')+'\r\n';
const upload=s.getRange('A1:J6').values;
assert.deepEqual(upload,[headers,...rows]);
await fs.writeFile(path.join(out,'productos_carga_masiva.csv'),csv(upload));
await fs.writeFile(path.join(out,'fuentes_y_revision.csv'),csv(r.getRange('A1:J9').values));
console.log(JSON.stringify({productos:rows.length,pendientes:3,precio_mxn:29,codigos_validos:5,out}));
