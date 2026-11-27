import fs from 'node:fs/promises';
import path from 'node:path';
import assert from 'node:assert/strict';
import { Workbook } from '@oai/artifact-tool';

const root=process.cwd();
const output=path.join(root,'outputs/moderna_foto_20261020');
const scratch=path.join(root,'tmp/moderna_foto_20261020');
await fs.mkdir(output,{recursive:true});
const official=slug=>'https://www.lamoderna.com.mx/es/nuestros-productos?category=pastas&option=com_catalog&product='+encodeURIComponent(slug)+'&type=tradicionales&view=product';
const items=[
 ['Caracol #2','7501018310561','caracol-2-aguadas-96'],
 ['Tallarín #1','7501018310042','tallarin-1-aguadas-123'],
 ['Fideo #2','7501018310035','fideo2-fideos-132'],
 ['Almeja','7501018310745',null],
 ['Spaghetti','7501018310103','spaghetti-pastas-secas-157'],
 ['Lengua','7501018310233','lengua-aguadas-108'],
 ['Estrella','7501018310318','estrella-aguadas-105'],
 ['Munición','7501018310264','municion-aguadas-118'],
 ['Letra','7501018310257','letra-aguadas-111'],
 ['Moñito','7501018310752','moñito-aguadas-115'],
 ['Pluma','7501018310608','pluma--pastas-secas-147'],
 ['Ojito','7501018310240','ojito-aguadas-120'],
 ['Caracol #1','7501018310554','caracol-1-aguadas-95'],
 ['Codo #1','7501018310516','codo-1-aguadas-99'],
];
const headers=['categoria','nombre_articulo','tipo_venta','unidad_venta','nombre_variante','precio_venta','precio_coste','seguimiento_existencias','existencias','codigo_barras'];
const rows=items.map(([name,code])=>[null,`La Moderna Pasta ${name} 200 g`,'unidad',null,null,10,7,'no',null,code]);
const refHeaders=['nombre_articulo','codigo_barras','contenido_g','fuente_codigo','fecha_consulta','precio_venta_mxn','precio_coste_mxn','observaciones'];
const refs=items.map(([name,code,slug],i)=>[rows[i][1],code,200,slug?official(slug):'https://chedrauimx.vteximg.com.br/arquivos/TyC_LaModerna_MasterclassOropeza_en_Chedraui_Nov2023.pdf','2026-10-27',10,7,'Variedad identificada en la foto. EAN investigado; reverso del envase no visible. Precio estándar interpretado como coste. Presentación 200 g según bolsas legibles y catálogo.']);
for(const [,code] of items){
 assert.match(code,/^\d{13}$/);
 const sum=code.slice(0,12).split('').reduce((a,n,i)=>a+Number(n)*(i%2?3:1),0);
 assert.equal((10-sum%10)%10,Number(code[12]));
}
assert.equal(new Set(items.map(i=>i[1])).size,14);
const wb=Workbook.create();
const s=wb.worksheets.add('Carga');
s.getRange('A1:J15').values=[headers,...rows];
const f=wb.worksheets.add('Fuentes');
f.getRange('A1:H15').values=[refHeaders,...refs];
for(const sheet of [s,f]){
 sheet.showGridLines=false;
 sheet.getUsedRange().format.font={name:'Arial',size:10};
 sheet.getUsedRange().format.rowHeight=27;
 sheet.getUsedRange().format.columnWidth=23;
 sheet.getRange(sheet===s?'A1:J1':'A1:H1').format={fill:'#334155',font:{name:'Arial',size:10,bold:true,color:'#FFFFFF'},wrapText:true,rowHeight:36};
}
s.getRange('B1:B15').format.columnWidth=46;
s.getRange('F2:G15').setNumberFormat('0.00');
s.getRange('J2:J15').setNumberFormat('0000000000000');
f.getRange('A1:A15').format.columnWidth=46;
f.getRange('B2:B15').setNumberFormat('0000000000000');
wb.recalculate();
const got=s.getRange('A1:J15').values;
assert.deepEqual(got.slice(1).map(r=>r[9]),items.map(i=>i[1]));
assert(got.slice(1).every(r=>r[5]===10&&r[6]===7));
const blob=await wb.render({sheetName:'Carga',range:'B1:J15',scale:1,format:'png'});
await fs.writeFile(path.join(scratch,'revision.png'),new Uint8Array(await blob.arrayBuffer()));
const quote=v=>{const t=v==null?'':String(v);return /[",\r\n]/.test(t)?'"'+t.replaceAll('"','""')+'"':t;};
const csv=(values,prices)=>'\uFEFF'+values.map((r,i)=>r.map((v,j)=>quote(i>0&&prices.includes(j)?Number(v).toFixed(2):v)).join(',')).join('\r\n')+'\r\n';
await fs.writeFile(path.join(output,'productos_carga_masiva.csv'),csv(got,[5,6]));
await fs.writeFile(path.join(output,'fuentes_y_revision.csv'),csv(f.getRange('A1:H15').values,[5,6]));
console.log(JSON.stringify({productos:rows.length,codigos:14,precio_venta:10,precio_coste:7,output}));
