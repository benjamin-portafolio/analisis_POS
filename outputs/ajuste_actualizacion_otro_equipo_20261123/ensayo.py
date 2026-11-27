from pathlib import Path
import json, subprocess, socket, os, uuid

w=Path(__file__).parent
pg=Path(r'C:\POS-Setup-validation-71bd971ac25c4c758574f0577db01c68\PostgreSQL\bin')
capture=Path(r'E:\esquema-otro-equipo.json')
defs=json.loads(capture.read_text('utf-8-sig'))
ident=lambda s:'"'+s.replace('"','""')+'"'
literal=lambda s:"'"+s.replace("'","''")+"'"
ddl=['SET client_encoding TO UTF8;', 'CREATE EXTENSION IF NOT EXISTS "uuid-ossp";']
enums={}
for x in defs:
    if x[0]=='enum': enums.setdefault(x[1],[]).append((x[2],x[3]))
for name,values in enums.items():ddl.append('CREATE TYPE '+ident(name)+' AS ENUM ('+','.join(literal(v) for _,v in sorted(values))+');')
for x in defs:
    if x[0]=='sequence':
        _,name,start,inc,maximum,minimum,cache,cycle=x
        maximum=min(maximum,9223372036854775807)
        ddl.append(f'CREATE SEQUENCE {ident(name)} START {start} INCREMENT {inc} MINVALUE {minimum} MAXVALUE {maximum} CACHE {cache} '+('CYCLE;' if cycle else 'NO CYCLE;'))
for t in [x[1] for x in defs if x[0]=='table']:
    cols=sorted([x for x in defs if x[0]=='column' and x[1]==t],key=lambda x:x[2])
    assert [x[2] for x in cols]==list(range(1,len(cols)+1)),t
    parts=[]
    for x in cols:
        assert not x[6] and not x[7]
        parts.append(ident(x[3])+' '+x[4]+(' DEFAULT '+x[8] if x[8] is not None else '')+(' NOT NULL' if x[5] else ''))
    ddl.append('CREATE TABLE '+ident(t)+' ('+','.join(parts)+');')
    for x in cols:
        if x[9] is not None:ddl.append('COMMENT ON COLUMN '+ident(t)+'.'+ident(x[3])+' IS '+literal(x[9])+';')
constraints=[x for x in defs if x[0]=='constraint']
original_checks={
 'ck_inventory_adjustment_origin':"CHECK((movement_type IN ('sale_void_restock','sale_return_restock'))=(sale_adjustment_id IS NOT NULL) AND (sale_adjustment_id IS NULL OR (sale_item_id IS NOT NULL AND quantity_delta_atomic>0 AND total_cost_minor IS NULL)))",
 'ck_inventory_movements_reversal_reference':"CHECK((movement_type IN ('reversal','sale_void_restock','sale_return_restock'))=(reversal_of_movement_id IS NOT NULL))",
 'ck_inventory_movements_positive_entries':"CHECK(movement_type NOT IN ('initial_balance','stock_receipt') OR quantity_delta_atomic>0)",
 'ck_product_variants_offer_price':"CHECK (offer_price_minor IS NULL OR (offer_price_minor BETWEEN 1 AND 9007199254740991 AND offer_price_minor <= sale_price_minor))",
 'ck_products_sale_mode':"CHECK(sale_mode IN ('unit','measured'))",
 'ck_direct_payment_method':"CHECK(method IN ('cash', 'transfer') AND currency = 'MXN' AND (method <> 'transfer' OR (received_minor = amount_minor AND change_minor = 0)))",
 'ck_sales_pricing':"CHECK ((pricing_contract_version IS NULL AND pricing_mode IS NULL) OR (pricing_contract_version IS NOT NULL AND pricing_contract_version=2 AND pricing_mode IS NOT NULL AND pricing_mode IN ('normal','offer')))",
 'ck_units_dimension':"CHECK(dimension IN ('count','mass','volume'))",
}
for x in sorted(constraints,key=lambda x:x[3].startswith('FOREIGN KEY')):
    ddl.append('ALTER TABLE '+ident(x[1])+' ADD CONSTRAINT '+ident(x[2])+' '+original_checks.get(x[2],x[3])+';')
implicit={(x[1],x[2]) for x in constraints if x[3].startswith(('PRIMARY KEY','UNIQUE'))}
for x in defs:
    if x[0]=='index' and (x[1],x[2]) not in implicit:ddl.append(x[3]+';')
functions={x[5] for x in defs if x[0]=='trigger'}
ddl.extend(f+';' for f in sorted(functions))
for x in defs:
    if x[0]=='trigger':
        ddl.append(x[4]+';')
        if x[3]!='O':raise ValueError('Unsupported trigger state')
(w/'reconstruccion.sql').write_text('\n'.join(ddl),encoding='utf-8',newline='\n')
with socket.socket() as s:s.bind(('127.0.0.1',0));port=s.getsockname()[1]
data=w/('cluster-'+uuid.uuid4().hex[:8])
assert not data.exists()
log=(w/'cluster.log').open('w',encoding='utf-8')
def run(args,**kwargs):return subprocess.run([str(v) for v in args],check=True,stdout=log,stderr=log,**kwargs)
run([pg/'initdb.exe','-D',data,'-U','postgres','--auth=trust','--locale=C','--encoding=UTF8'])
run([pg/'pg_ctl.exe','-D',data,'-l',w/'postgres.log','-o',f'-h 127.0.0.1 -p {port}','-w','start'])
try:
    psql=[pg/'psql.exe','-h','127.0.0.1','-p',port,'-U','postgres','-v','ON_ERROR_STOP=1']
    run(psql+['-d','postgres','-c','CREATE DATABASE pos_remote_test'])
    run(psql+['-d','postgres','-c','CREATE ROLE pos_runtime LOGIN'])
    run(psql+['-d','pos_remote_test','-f',w/'reconstruccion.sql'],env=dict(os.environ,PGCLIENTENCODING='UTF8'))
    run([pg/'pg_restore.exe','-h','127.0.0.1','-p',port,'-U','postgres','-d','pos_remote_test','--data-only','--disable-triggers','--exit-on-error',r'C:\Users\Benjamin\POS-Pruebas\20261123-preservar\old-backup.dump'])
    with (w/'PRUEBAS.log').open('w',encoding='utf-8') as report:
        subprocess.run(['node',str(w/'validar.cjs'),str(port)],check=True,stdout=report,stderr=report)
    print((w/'PRUEBAS.log').read_text())
finally:
    run([pg/'pg_ctl.exe','-D',data,'-m','fast','-w','stop'])
    log.close()
