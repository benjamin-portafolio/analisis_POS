import fs from 'node:fs/promises';
import { Workbook } from '@oai/artifact-tool';
const out = new URL('../../outputs/bebidas_fotos_20261027/', import.meta.url);
const S={
 jar:'https://jarritosoficial.com/productos/',
 di:'https://mitienda.dipepsa.com.mx/main/product-details.php?codigo_art=1901IPR001',
 nog:'https://vinaterialosnogales.com/index.php?buscar=9',
 qui:'https://es.scribd.com/document/659046179/QUIOSCO',
 cat:'https://www.scribd.com/document/1077202775/t-i-Catalogo-2026',
 bo:'https://www.basicos.mx/boing-2',
 ky:'https://tlollevo.catalog.kyte.site/jugos',
 pri:'https://depositoelprimo.catalog.kyte.site/jugos',
 pal:'https://247bits.com/product-category/4-beverages/6-juice/',
 su:'https://www.sucom.com.mx/marca/boing/productos',
 min:'https://mineralita.com/',
 ska:'https://www.surtitienda.mx/bebidas/refrescos-minerales-y-aguas/skarch/147?PS=12&map=c%2Cc%2Cb%2CproductClusterSearchableIds',
 skac:'https://es.scribd.com/document/967146382/Lista-de-Precios-21052025-CODIGO',
 jum:'https://www.scribd.com/document/978373136/eas-2',
 jprice:'https://www.bodegaaurrera.com.mx/ip/Bebida-Jumex-pina-960-ml/00750101310968',
};
const data=[];
function add(name,ml,pack,img,price,code,priceStatus,priceUrl,codeUrl,note='',include=true,candidate=''){
 data.push({name,ml,pack,img,price,code,priceStatus,priceUrl,codeUrl,note,include,candidate});
}
add('Jarritos Tutti Frutti 600 ml',600,'PET','1;2',16.5,'744886318827','Precio publicado',S.di,'https://www.bodegaaurrera.com.mx/ip/refresco-jarritos-sabor-tutti-frutti-600-ml/00074488631882');
add('Jarritos Uva 600 ml',600,'PET','1;2',16.5,'7503006897603','Estimado por comparación con Jarritos Mandarina 600 ml',S.di,S.nog);
add('Jarritos Mandarina 600 ml',600,'PET','1;2',16.5,'744886298822','Precio publicado',S.di,S.nog);
add('Jarritos Limón 600 ml',600,'PET','1;2',16.5,'744886288823','Estimado por comparación con Jarritos Mandarina 600 ml',S.di,S.qui);
add('Jarritos Piña 600 ml',600,'PET','1;2',16,'744886308828','Precio publicado',S.di,S.cat);
add('Jarritos Tamarindo 600 ml',600,'PET','1;2',16.5,'744886328826','Estimado por comparación con Jarritos Mandarina 600 ml',S.di,'https://www.chedraui.com.mx/refresco-jarrito-tamarindo-600ml-3092146/p');
add('Red Cola 600 ml',600,'PET','1;2',16,'7503006897016','Precio publicado','https://www.farmaciasguadalajara.com/bebidas/sabor-cola/refresco-red-cola--600-ml.-1175220.html',S.qui);
add('Red Cola 2 L',2000,'PET','3',27,'7503006897030','Precio publicado','https://www.bodegaaurrera.com.mx/ip/Refresco-Red-Cola-2-l/00750300689703',S.qui,'Contenido inferido por proporción con Jarritos de 2 L; verificar botella.');
add('Jarritos Manzana 2 L',2000,'PET','3',28.5,'7503006897214','Estimado por comparación con Jarritos Mandarina 2 L',S.di,S.nog,'Segunda botella desde la izquierda. Sabor probable por etiqueta; verificar.');
add('Jarritos Tutti Frutti 2 L',2000,'PET','3',28.5,'744886405053','Precio publicado',S.di,S.qui);
add('Jarritos Uva sin gas 2 L',2000,'PET','3',30.5,'','Referencia de Uva 2 L; sin gas no confirmado en comercio','https://www.soriana.com/refresco-jarritos-uva-2-lt/3125165.html',S.nog,'En la fotografía parece leerse SIN GAS; el catálogo no confirma esa formulación. Código candidato fuera de carga.',true,'7503006897597');
add('Jarritos Piña 2 L',2000,'PET','3',28.5,'744886385058','Precio publicado',S.di,S.qui,'Contenido 2 L legible.');
add('Jarritos Limón 2 L',2000,'PET','3',26,'744886395057','Precio impreso en foto 3','Imagen 3',S.nog);
add('Jarritos Mandarina 2 L',2000,'PET','3',26,'744886375059','Precio impreso en foto 3','Imagen 3',S.nog);
add('Jarritos Tamarindo 2 L',2000,'PET','3',26,'744886365050','Precio impreso en foto 3','Imagen 3',S.qui);
add('Mineralita Agua mineral 2 L',2000,'PET','4',15.5,'','Precio publicado','https://tendeo.com.mx/products/agua-mineral-mineralita-carbonatada-de-2l',S.min,'Contenido 2 L legible. No se encontró código verificable para esta presentación.');
add('Peñafiel Agua mineral (contenido por confirmar)',null,'PET','4',28,'','Referencia condicional para 2 L','https://www.bodegaaurrera.com.mx/ip/agua-mineral-penafiel-2-l/00750107380090','https://www.lagranbodega.com.mx/peñafiel-agua-mineral-2-lt/p','La botella parece de 2 L, pero la fotografía no permite confirmar el contenido. No incluida en carga.',false,'7501073800908');
add('Mineralita Agua mineral (contenido por confirmar)',null,'PET','4',9,'','Referencia condicional para 600 ml','https://kornnerstore.com/producto/mineralita-600ml/',S.min,'Existen 355 y 600 ml. No puede distinguirse el contenido de esta botella. No incluida en carga. Código candidato de ficha SKU para 600 ml.',false,'737186930875');
add('Skarch Agua purificada 1.5 L',1500,'PET','4',11.5,'793573264107','Precio publicado',S.ska,S.skac,'Contenido 1.5 L legible. Código en lista comercial anterior: cotejar con botella.');
add('Skarch Agua purificada 600 ml',600,'PET','1;2;4',10,'793573264091','Precio impreso en foto 4','Imagen 4',S.skac,'Tamaño inferido por presentación comercial; referencia web 7.50 MXN. Código en lista comercial anterior: cotejar con botella.');
add('Boing Mango 237 ml vidrio',237,'Vidrio','5',11,'7501039400289','Precio publicado','https://www.walmart.com.mx/ip/bebida-boing-con-12-de-pulpa-de-guayaba-237-ml/00750103940030','https://www.chedraui.com.mx/bebida-boing-mango-botella-237ml-3818349/p','237 ml legible en etiqueta. Precio de opción Mango del selector de sabores.');
add('Boing Guayaba 237 ml vidrio',237,'Vidrio','5',11,'7501039400302','Precio publicado','https://www.walmart.com.mx/ip/bebida-boing-con-12-de-pulpa-de-guayaba-237-ml/00750103940030','https://www.chedraui.com.mx/bebida-boing-guayaba-botella-237ml-3818350/p');
for(const [flavor,c250,c500,c1] of [['Manzana','75001797','75003159','7501039400838'],['Guayaba','75001773','75003135','7501039400814'],['Mango','75001759','75003104','7501039400807']]){
 add(`Boing ${flavor} 250 ml cartón`,250,'Cartón','5',9.5,c250,'Precio publicado',S.bo,flavor==='Guayaba'?'https://es.scribd.com/document/679691875/Product-Osi':S.ky,'Contenido 250 ml legible.');
 add(`Boing ${flavor} 500 ml cartón`,500,'Cartón','5',flavor==='Manzana'?16:15.9,c500,'Precio publicado',flavor==='Manzana'?S.pri:S.bo,S.pri);
 add(`Boing ${flavor} 1 L cartón`,1000,'Cartón con tapa','5',flavor==='Guayaba'?27:30.5,c1,'Precio publicado',flavor==='Guayaba'?S.su:S.bo,S.pal);
}
for(const [flavor,price,candidate] of [['Durazno',33,'7501013122053'],['Manzana',30,'7501013122190'],['Mango-Manzana néctar 60%',31,''],['Uva',30,'7501013122145'],['Piña',30,'7501013122114']]){
 let priceUrl=flavor==='Durazno'?'https://www.farmaciasguadalajara.com/bebidas/nectares/bebida-jumex-de-durazno--960-ml.-1416197.html':S.jprice;
 if(flavor.startsWith('Mango')) priceUrl='https://laeuropea.com.mx/products/10000002935';
 add(`Jumex ${flavor} 960 ml`,960,'Cartón con tapa','6',price,'',flavor.startsWith('Mango')?'Referencia de Mango 960 ml; confirmar mezcla 60%':'Precio publicado',priceUrl,flavor.startsWith('Mango')?'https://www.soriana.com/bebida-jugo-jumex-nectar-mango-960-ml/11928871.html':S.jum,flavor.startsWith('Mango')?'960 ml y 60% legibles. No se obtuvo código completo verificable para esta mezcla; el precio corresponde a Mango 960 ml sin confirmar formulación.':'960 ml legible. Hay varios códigos para sabor y contenido equivalentes. Candidato solo para cotejo físico; no incluido como barcode de carga.',true,candidate);
}
if(data.length!==36) throw Error(`Conteo incorrecto ${data.length}`);
const headers=['categoria','nombre_articulo','tipo_venta','unidad_venta','nombre_variante','precio_venta','precio_coste','seguimiento_existencias','existencias','codigo_barras'];
const rows=data.filter(p=>p.include).map(p=>['',p.name,'unidad','','',p.price,'','no','',p.code]);
const reviewHeaders=['nombre_articulo','incluido_en_carga','contenido_ml','envase','imagen','precio_referencia_mxn','estado_precio','codigo_carga','codigo_candidato_no_cargar','fuente_precio','fuente_codigo','notas','fecha_consulta'];
const reviews=data.map(p=>[p.name,p.include?'si':'no',p.ml??'',p.pack,p.img,p.price,p.priceStatus,p.code,p.candidate,p.priceUrl,p.codeUrl,p.note,'2026-10-27']);
const wb=Workbook.create();
const a=wb.worksheets.add('Carga'); const b=wb.worksheets.add('Revision');
a.getRange(`A1:J${rows.length+1}`).values=[headers,...rows];
b.getRange(`A1:M${reviews.length+1}`).values=[reviewHeaders,...reviews];
wb.recalculate();
for(const code of data.map(p=>p.code).filter(Boolean)){
 if(![8,12,13,14].includes(code.length)||!/^\d+$/.test(code)) throw Error(`Formato ${code}`);
 let sum=0;for(let i=code.length-2,j=0;i>=0;i--,j++)sum+=Number(code[i])*(j%2===0?3:1);
 if((10-sum%10)%10!==Number(code.at(-1))) throw Error(`Dígito verificador ${code}`);
}
const codes=data.map(p=>p.code).filter(Boolean); if(new Set(codes).size!==codes.length) throw Error('Código duplicado');
if(new Set(data.map(p=>p.name)).size!==36) throw Error('Nombre duplicado');
const csv=matrix=>'\ufeff'+matrix.map(row=>row.map(v=>{const s=String(v??'');return /[",\r\n]/.test(s)?'"'+s.replaceAll('"','""')+'"':s}).join(',')).join('\r\n')+'\r\n';
await fs.mkdir(out,{recursive:true});
await fs.writeFile(new URL('productos_carga_masiva.csv',out),csv(a.getRange(`A1:J${rows.length+1}`).values));
await fs.writeFile(new URL('fuentes_y_revision.csv',out),csv(b.getRange('A1:M37').values));
await fs.writeFile(new URL('datos.json',import.meta.url),JSON.stringify(data,null,2));
console.log((await wb.inspect({kind:'table',range:'Carga!A1:J5',include:'values',maxChars:1500,tableMaxCols:10,tableMaxRows:5})).ndjson);
console.log(JSON.stringify({identificados:data.length,carga:rows.length,pendientes_tamano:data.filter(p=>!p.include).length,con_codigo:codes.length,sin_codigo_en_carga:rows.filter(r=>!r[9]).length}));
