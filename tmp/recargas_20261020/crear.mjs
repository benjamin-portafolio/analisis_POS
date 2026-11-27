import fs from 'node:fs/promises';
import { Workbook } from '@oai/artifact-tool';

const fuentes = [
  ['https://recarga.telcel.com/NewTelcelMXExternalWebMiTelcel/datapackages-catalog-t2p.do', [10,15,20,25,30,50,80,100,150,200,270,300,400,500,1200,2400]],
  ['https://unefon.com.mx/legales/lineamientos-generales-recargas-saldo.php', [10,15,20,30,50,70,100,120,150,200,300,500,1000]],
  ['https://www.att.com.mx/att-prepago.html?so=15', [10,15,20,30,50,70,100,120,150,200,300,500,1000]],
  ['https://movistar.com.mx/atencion-al-cliente/preguntas-frecuentes', [10,20,30,40,50,60,100,120,300,500]],
  ['https://mibait.com/recargas?section=prepago', [50,60,65,100,120,125,135,200,230,250,299,300,349,500,649]],
  ['https://www.oxxocel.com/paquetes', [5,10,11,15,20,21,25,30,40,45,50,85,90,99,100,150,200,300,349,500,1500,2000,2999]],
];
const montos = [...new Set(fuentes.flatMap(([,valores]) => valores))].sort((a,b)=>a-b);
const encabezado = ['product_id','variant_id','categoria','nombre_articulo','tipo_venta','unidad_venta','nombre_variante','precio_venta','precio_coste','seguimiento_existencias','existencias','codigo_barras'];
const filas = montos.map(monto=>['','','','Recarga','unidad','',`$${monto}`,monto,'','no','','']);
const wb=Workbook.create();
const sh=wb.worksheets.add('Recargas');
sh.getRange(`A1:L${filas.length+1}`).values=[encabezado,...filas];
wb.recalculate();
const valores=sh.getRange(`A1:L${filas.length+1}`).values;
if(new Set(filas.map(f=>f[6])).size!==montos.length || filas.some(f=>f.length!==12 || f[7]<=0)) throw Error('Variantes inválidas');
console.log((await wb.inspect({kind:'table',range:'Recargas!D1:J6',tableMaxRows:6,tableMaxCols:7,maxChars:1500})).ndjson);
const escape = valor => /[,"\r\n]/.test(String(valor??'')) ? `"${String(valor).replaceAll('"','""')}"` : String(valor??'');
const csv='\uFEFF'+valores.map((fila,i)=>fila.map((valor,j)=>escape(i>0&&j===7?Number(valor).toFixed(2):valor)).join(',')).join('\r\n')+'\r\n';
const out=new URL('../../outputs/recargas_20261020/',import.meta.url);
await fs.writeFile(new URL('recargas_carga_masiva.csv',out),csv,'utf8');
await fs.writeFile(new URL('LEEME.md',out),`# Recargas por monto\n\nUn artículo: Recarga. ${montos.length} variantes, una por monto en MXN, ordenadas de menor a mayor. Precio de venta igual al monto. Sin seguimiento de existencias. Coste, categoría y códigos vacíos para no inventar comisiones ni exigir una categoría existente.\n\nEl CSV usa el contrato actual de carga masiva del POS, con IDs vacíos para altas.\n\nAlcance: unión de denominaciones de saldo y paquetes publicadas en los seis sitios consultados el 20 de octubre de 2026, incluidos paquetes de datos y anuales. No constituye un catálogo universal: otros operadores o plataformas pueden admitir importes adicionales o restringir estos. No se duplican montos por compañía o tipo.\n\nMontos: ${montos.join(', ')}.\n\n## Fuentes\n\n${fuentes.map(([url,m])=>`- ${url}\n  Montos: ${m.join(', ')}.`).join('\n')}\n`,'utf8');
console.log(JSON.stringify({variantes:montos.length,montos,archivo:new URL('recargas_carga_masiva.csv',out).pathname}));
