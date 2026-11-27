-- Solo metadatos. Guardar el valor JSON de la columna schema en postgresql.json.
SELECT jsonb_build_object(
  'source', 'PostgreSQL S6 AISLADO seg_phase3_http_59706_1795173691071; catalogo conectado, solo metadatos; ' || CURRENT_DATE,
  'tables', (
    SELECT jsonb_agg(jsonb_build_object(
      'name', t.table_name,
      'columns', (SELECT jsonb_agg(jsonb_build_object(
        'name', c.column_name, 'type', c.udt_name,
        'nullable', c.is_nullable = 'YES', 'default', c.column_default
      ) ORDER BY c.ordinal_position)
        FROM information_schema.columns c
        WHERE c.table_schema = 'seg_phase3_http_59706_1795173691071' AND c.table_name = t.table_name),
      'constraints', COALESCE((SELECT jsonb_agg(jsonb_build_object(
        'table', cl.relname, 'name', co.conname, 'type', co.contype,
        'definition', pg_get_constraintdef(co.oid)
      ) ORDER BY co.conname)
        FROM pg_constraint co JOIN pg_class cl ON cl.oid = co.conrelid
        JOIN pg_namespace n ON n.oid = cl.relnamespace
        WHERE n.nspname = 'seg_phase3_http_59706_1795173691071' AND cl.relname = t.table_name
        AND co.contype <> 'n'), '[]'::jsonb),
      'triggers', COALESCE((SELECT jsonb_agg(jsonb_build_object(
        'name', tr.tgname, 'definition', pg_get_triggerdef(tr.oid),
        'function', pg_get_functiondef(tr.tgfoid)
      ) ORDER BY tr.tgname) FROM pg_trigger tr
        JOIN pg_class tc ON tc.oid=tr.tgrelid
        JOIN pg_namespace tn ON tn.oid=tc.relnamespace
        WHERE tn.nspname='seg_phase3_http_59706_1795173691071' AND tc.relname=t.table_name AND NOT tr.tgisinternal), '[]'::jsonb),
      'indexes', COALESCE((SELECT jsonb_agg(i.indexdef ORDER BY i.indexname)
        FROM pg_indexes i WHERE i.schemaname = 'seg_phase3_http_59706_1795173691071'
        AND i.tablename = t.table_name), '[]'::jsonb)
    ) ORDER BY t.table_name)
    FROM information_schema.tables t
    WHERE t.table_schema = 'seg_phase3_http_59706_1795173691071' AND t.table_type = 'BASE TABLE'
  )
) AS schema;
