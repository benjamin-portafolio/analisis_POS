#!/usr/bin/env python3
"""Genera el ER Markdown a partir de capturas de estructura, sin leer datos."""
import argparse
import json
import re
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent.parent
OUTPUT = ROOT / '05 - Datos/Diagrama ER actual.md'
GROUPS = {
    'Catalogo y proveedores': {'categories', 'products', 'product_variants', 'units', 'suppliers', 'variant_suppliers', 'espacios'},
    'Pedidos y recepciones a proveedores': {'supplier_orders', 'supplier_order_items', 'supplier_receipts', 'supplier_receipt_items'},
    'Inventario': {'inventory_items', 'inventory_balances', 'inventory_movements', 'recipe_components', 'variant_inventory_memory', 'inventory_item_discards'},
    'Ventas y cotizaciones': {'sales', 'sale_items', 'sale_payments', 'quotations', 'quotation_items'},
    'Credito de clientes': {'clientes', 'credit_sales', 'customer_payments', 'credit_allocations'},
    'Caja y finanzas': {'cash_sessions', 'cash_movements', 'financial_categories', 'financial_entries', 'account_balance_baselines'},
    'Anulaciones, devoluciones y conciliacion': {'sale_adjustments', 'sale_adjustment_lines', 'sale_credit_reductions', 'sale_adjustment_intents', 'sale_delivery_incidents', 'sale_reconciliation_effects', 'sale_reconciliation_credit_allocations'},
    'Eventos y operacion local': {'events', 'event_refs', 'sync_checkpoints', 'product_update_undo', 'bulk_edit_operations', 'sync_conflicts', 'sync_conflict_participants', 'recovery_local_state'},
    'Recuperacion del servidor': {'pos_deployment_state', 'pos_deployment_migrations', 'server_state', 'recovery_sessions', 'recovery_chunks', 'recovery_authorizations', 'recovery_audit', 'sync_bindings', 'recovery_rows', 'recovery_datasets', 'recovery_dataset_chunks', 'recovery_bootstrap_grants', 'recovery_connection_requests', 'migrations'},
}


def identifiers(text):
    return [s.strip().strip('"') for s in text.split(',')]


def load_schema(engine):
    raw = json.loads((HERE / f'{engine}.json').read_text())
    tables = {}
    for table in raw['tables']:
        name = table['name']
        assert re.fullmatch(r'[a-z_][a-z_0-9]*', name), name
        columns, fks, unique = {}, [], []
        if engine == 'sqlite':
            pk = [c['name'] for c in sorted(table['columns'], key=lambda c: c['pk']) if c['pk']]
            for c in table['columns']:
                columns[c['name']] = dict(type=c['type'].lower(), nullable=not c['notnull'] and not c['pk'], pk=bool(c['pk']))
            grouped = {}
            for fk in table['foreign_keys']:
                grouped.setdefault(fk['id'], []).append(fk)
            for group in grouped.values():
                group.sort(key=lambda f: f['seq'])
                fks.append(dict(columns=[f['from'] for f in group], target=group[0]['table'], target_columns=[f['to'] for f in group], delete=group[0]['on_delete']))
            for idx in table['index_details']:
                sql = next((i['sql'] for i in table['indexes'] if i['name'] == idx['name']), None) or ''
                # La unicidad parcial por active no limita la cardinalidad global.
                null_only = re.search(r'WHERE\s+["\w]+\s+IS\s+NOT\s+NULL\s*$', sql, re.I)
                if idx['unique'] and (not idx['partial'] or null_only):
                    unique.append(idx['columns'])
        else:
            pk = []
            for con in table['constraints']:
                definition = con['definition']
                if con['type'] in ('p', 'u'):
                    cols = identifiers(re.search(r'\(([^)]+)\)', definition)[1])
                    unique.append(cols)
                    if con['type'] == 'p':
                        pk = cols
                if con['type'] == 'f':
                    match = re.search(r'FOREIGN KEY \(([^)]+)\) REFERENCES (?:public\.)?"?(\w+)"?\(([^)]+)\)', definition)
                    assert match, definition
                    delete = re.search(r'ON DELETE (CASCADE|RESTRICT|SET NULL|SET DEFAULT|NO ACTION)', definition)
                    fks.append(dict(columns=identifiers(match[1]), target=match[2], target_columns=identifiers(match[3]), delete=delete[1] if delete else 'NO ACTION'))
            for sql in table['indexes']:
                match = re.search(r'CREATE UNIQUE INDEX .* USING \w+ \(([^)]+)\)(.*)$', sql)
                if match and (not match[2] or re.fullmatch(r' WHERE \(?["\w]+ IS NOT NULL\)?', match[2])):
                    unique.append(identifiers(match[1]))
            for c in table['columns']:
                columns[c['name']] = dict(type=c['type'], nullable=c['nullable'], pk=c['name'] in pk)
        if pk:
            unique.append(pk)
        tables[name] = dict(columns=columns, fks=fks, unique=unique)
    for name, table in tables.items():
        for fk in table['fks']:
            assert fk['target'] in tables, (name, fk)
            assert set(fk['columns']) <= table['columns'].keys(), (name, fk)
            assert set(fk['target_columns']) <= tables[fk['target']]['columns'].keys(), (name, fk)
    assert set(tables) <= set.union(*GROUPS.values()), 'Asignar las tablas nuevas a GROUPS.'
    return raw, tables


def relationships(tables, children):
    result = []
    for name in sorted(children):
        table = tables[name]
        for fk in table['fks']:
            optional = any(table['columns'][c]['nullable'] for c in fk['columns'])
            one = any(set(u) <= set(fk['columns']) for u in table['unique'])
            parent = 'o|' if optional else '||'
            child = 'o|' if one else 'o{'
            label = ','.join(fk['columns']) + ' / ' + fk['delete']
            # Linea discontinua: relacion no identificadora (FK fuera de PK).
            identifying = all(table['columns'][c]['pk'] for c in fk['columns'])
            line = '--' if identifying else '..'
            result.append(f'    {fk["target"]} {parent}{line}{child} {name} : "{label}"')
    return result


def diagram(tables, names, details):
    out = ['```mermaid', 'erDiagram']
    for name in sorted(names):
        if not details:
            out.append(f'    {name}')
            continue
        table = tables[name]
        out.append(f'    {name} {{')
        fk_cols = {c for f in table['fks'] for c in f['columns']}
        for name_col, c in table['columns'].items():
            keys = []
            if c['pk']:
                keys.append('PK')
            if name_col in fk_cols:
                keys.append('FK')
            if [name_col] in table['unique'] and not c['pk']:
                keys.append('UK')
            kind = re.sub(r'[^a-zA-Z0-9_]', '_', c['type']) or 'unknown'
            comment = 'NULL' if c['nullable'] else 'NOT NULL'
            out.append(f'        {kind} {name_col} {", ".join(keys)} "{comment}"')
        out.append('    }')
    out.extend(relationships(tables, names))
    out.extend(['```', ''])
    return '\n'.join(out)


def generate(date):
    sqlite_raw, sqlite = load_schema('sqlite')
    _, pg = load_schema('postgresql')
    shared = set(sqlite) & set(pg)
    out = [f'''---
tipo: datos
estado: verificado_con_codigo_y_catalogo
actualizado: {date}
---

# Diagrama ER actual

Archivo de consulta del esquema fisico del POS. Abrir en Obsidian para ver los
diagramas Mermaid. Incluye tablas, columnas, tipos, nulabilidad, PK, FK y
unicidad simple. Se divide por motor y modulo para facilitar la lectura.

## Alcance y fuentes

- SQLite: {len(sqlite)} tablas, `schemaVersion = {sqlite_raw['schema_version']}`, creadas en memoria
  por el `AppDatabase` actual de Flutter. No se abrio la base del usuario.
- PostgreSQL: {len(pg)} tablas del esquema `public` de la conexion POS, consultadas
  solo mediante metadatos. Incluye recuperacion y la tabla tecnica `migrations`.
- El catalogo PostgreSQL describe lo instalado; las diferencias pendientes del
  codigo se documentan expresamente mas abajo. La consulta de metadatos no ejecuta migraciones.
- Definiciones: `pos_flutter/lib/data/local/drift/tables/`, `app_database.dart`,
  `pos-nest/src/entities/` y `pos-nest/src/migrations/`.
- Capturas reproducibles de estructura: `tools/er/sqlite.json` y
  `tools/er/postgresql.json`. Incluyen DDL SQLite, constraints e indices;
  no contienen filas de negocio, credenciales ni tokens.

Esta es la referencia fisica de consulta. El codigo y el catalogo son la evidencia
para corregirla; los modelos conceptuales del vault pueden describir propuestas.
Procedimiento de mantenimiento: [tools/er/README.md](../tools/er/README.md).

## Como leer los diagramas

- `PK`: clave primaria; varias columnas PK forman una clave compuesta.
- `FK`: referencia fisica comprobada; `UK`: unicidad de una sola columna.
  Las claves compuestas e indices parciales completos estan en las capturas JSON.
- `||`: exactamente uno; `o|`: cero o uno; `o{{`: cero o muchos.
  Una FK no exige que un padre ya tenga hijos, por eso el minimo de hijos es cero.
- Linea continua: FK incluida en la PK del hijo; discontinua: no identificadora.
  Ambas representan FK fisicas; la linea discontinua **no** significa sin FK.
- Las etiquetas indican columnas del hijo y accion `ON DELETE`.
- Un nombre sin columnas dentro de un modulo es una tabla de otro modulo;
  su definicion completa aparece una sola vez por motor.
- Los tipos SQLite son los fisicos: texto para UUID/JSON y enteros para muchos
  valores de dominio. No se asume igualdad de columnas entre ambos motores.

## Inventario por motor

| Grupo | Cantidad | Tablas |
|---|---:|---|
| Compartidas | {len(shared)} | {', '.join(f'`{n}`' for n in sorted(shared))} |
| Solo SQLite | {len(set(sqlite) - set(pg))} | {', '.join(f'`{n}`' for n in sorted(set(sqlite) - set(pg)))} |
| Solo PostgreSQL | {len(set(pg) - set(sqlite))} | {', '.join(f'`{n}`' for n in sorted(set(pg) - set(sqlite)))} |

## SQLite local

### Relaciones generales
''', diagram(sqlite, set(sqlite), False)]
    for engine, tables in [('SQLite', sqlite), ('PostgreSQL', pg)]:
        if engine == 'PostgreSQL':
            out.extend(['## PostgreSQL instalado\n', '### Relaciones generales\n', diagram(tables, set(tables), False)])
        for group, members in GROUPS.items():
            names = set(tables) & members
            if names:
                out.extend([f'### {engine}: {group}\n', diagram(tables, names, True)])
    out.append((HERE / 'notas.md').read_text())
    return '\n'.join(out).rstrip() + '\n'


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--fecha', required=True, help='Fecha de verificacion YYYY-MM-DD')
    parser.add_argument('--check', action='store_true', help='Comprobar sin escribir')
    args = parser.parse_args()
    assert re.fullmatch(r'\d{4}-\d{2}-\d{2}', args.fecha), 'Fecha invalida'
    content = generate(args.fecha)
    if args.check:
        if OUTPUT.read_text() != content:
            raise SystemExit('ER desactualizado respecto de las capturas; regenerar.')
        print('ER coincide con ambas capturas; tablas y referencias verificadas.')
    else:
        OUTPUT.write_text(content)
        print(f'Actualizado: {OUTPUT}')


if __name__ == '__main__':
    main()
