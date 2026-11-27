// Ejecutar desde la raíz del paquete backend aprobado, después del precheck del runbook.
// Sin .env ni AppModule. Sin argumentos consulta; --apply ejecuta solo oferta.
const { createRequire } = require('node:module');
const { resolve, isAbsolute } = require('node:path');
const localRequire = createRequire(resolve(process.cwd(), 'package.json'));
const { DataSource } = localRequire('typeorm');
async function main() {
  for (const key of ['DATABASE_HOST','DATABASE_PORT','DATABASE_USER','DATABASE_PASSWORD','DATABASE_NAME','DATABASE_SCHEMA','POS_OFFER_BUILD_DIR']) {
    if (!process.env[key]) throw Error(`Falta ${key}`);
  }
  const schema = process.env.DATABASE_SCHEMA;
  if (!/^[a-z_][a-z0-9_]*$/.test(schema)) throw Error('Schema no válido');
  if (!isAbsolute(process.env.POS_OFFER_BUILD_DIR)) throw Error('Build dir debe ser absoluto');
  const { AddOfferPricing1793404800000 } = require(resolve(process.env.POS_OFFER_BUILD_DIR, 'migrations/1793404800000-AddOfferPricing.js'));
  const db = new DataSource({type:'postgres',host:process.env.DATABASE_HOST,
    port:Number(process.env.DATABASE_PORT),username:process.env.DATABASE_USER,
    password:process.env.DATABASE_PASSWORD,database:process.env.DATABASE_NAME,schema,
    extra:{options:`-c search_path=${schema},public`},
    synchronize:false,migrationsRun:false,migrations:[AddOfferPricing1793404800000]});
  await db.initialize();
  try {
    const columns = await db.query("SELECT table_name,column_name,data_type,is_nullable FROM information_schema.columns WHERE table_schema=$1 AND ((table_name='product_variants' AND column_name='offer_price_minor') OR (table_name='sales' AND column_name IN ('pricing_mode','pricing_contract_version'))) ORDER BY 1,2",[schema]);
    const ledger = (await db.query("SELECT to_regclass($1) AS name",[`${schema}.migrations`]))[0].name;
    const prior = ledger ? await db.query(`SELECT timestamp,name FROM "${schema}".migrations ORDER BY timestamp`) : [];
    console.log(JSON.stringify({schema,columns,migrations:prior},null,2));
    if (process.argv.includes('--apply')) {
      const applied = await db.runMigrations({transaction:'all'});
      console.log(JSON.stringify({applied:applied.map(m=>m.name)}));
    }
  } finally { await db.destroy(); }
}
main().catch(e => { console.error(e.message); process.exitCode=1; });
