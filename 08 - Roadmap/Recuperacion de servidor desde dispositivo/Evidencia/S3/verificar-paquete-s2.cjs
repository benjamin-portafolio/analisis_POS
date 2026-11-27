// Ejecutar desde pos-nest con paquete fixture Flutter como argumento.
// Solo prueba transporte S2: no ejecuta importación ni validación de negocio.
const fs = require('node:fs');
const { createRequire } = require('node:module');
const fromNest = createRequire(process.cwd() + '/package.json');
fromNest('ts-node/register');
const c = fromNest('./src/recovery/recovery-contract.ts');
const directory = process.argv[2];
if (!directory) throw new Error('Falta directorio de paquete fixture');
const bytes = fs.readFileSync(directory + '/manifest.json');
const manifest = c.parseManifest(bytes);
for (const chunk of manifest.chunks) {
  c.validateChunk(fs.readFileSync(directory + '/' + chunk.file), chunk);
}
const unknownCheckpoint={...manifest,checkpoint:{last_full_pull_sequence:null,last_full_pull_at:null}};
c.parseManifest(Buffer.from(c.canonical(unknownCheckpoint)));
for (const entity of ['event_provenance', 'projection_provenance']) {
  // Fixture de aceptación del nombre. S2 deliberadamente no valida filas tipadas.
  const row = entity === 'event_provenance'
    ? {event_id:'00000000-0000-4000-8000-000000000001',observed_local_sequence:'1'}
    : {entity:'inventory_balances',row_id:'00000000-0000-4000-8000-000000000001',rule:'delivered_reconciliation_once'};
  const data = Buffer.from(c.canonical({entity,row}) + '\n');
  const descriptor = {index:0,entity,file:`000000-${entity}.ndjson`,rows:1,bytes:data.length,sha256:c.sha256(data)};
  c.parseManifest(Buffer.from(c.canonical({...manifest,chunks:[descriptor]})));
  c.validateChunk(data, descriptor);
}
console.log(JSON.stringify({package_id:manifest.package_id,chunks:manifest.chunks.length,
  manifest_sha256:c.sha256(bytes),result:'accepted_by_S2',
  new_sidecars_transport_checked:['event_provenance','projection_provenance'],unknown_checkpoint_transport_checked:true,typed_validation:'S4'},null,2));
