#!/usr/bin/env python3
"""S6: only fixed loopback fixture clusters; refuses already running clusters.
Requires dependencies already installed. Never loads a production .env.
Runs destructive schema resets ONLY inside the dedicated fixture databases.
"""
import os, pathlib, shutil, subprocess, sys

HERE = pathlib.Path(__file__).resolve().parent
NEST = HERE.parents[4] / 'pos-nest'
FLUTTER = pathlib.Path('/Users/benjamin/Projects/POS/pos_flutter')
PG = pathlib.Path('/Applications/Postgres.app/Contents/Versions/18/bin')
CLUSTERS = [('s2', 55482, 'pos_nest_test_recovery_s2'), ('s4', 55484, 'pos_nest_test_recovery_s4')]
started = []
if '--check' in sys.argv:
    for path in [NEST/'package.json', FLUTTER/'pubspec.yaml', PG/'pg_ctl']:
        if not path.exists(): raise RuntimeError('Missing prerequisite: ' + str(path))
    print('Fixed fixture paths and tools found; no mutation performed.')
    sys.exit(0)

def run(name, args, cwd, env=None):
    print(name, flush=True)
    with (HERE / (name + '.log')).open('w') as log:
        subprocess.run(args, cwd=cwd, env=env, stdout=log, stderr=subprocess.STDOUT, check=True)

def fixture_env(port, database):
    env = os.environ.copy()
    env.update(POS_IGNORE_ENV_FILE='1', DATABASE_HOST='127.0.0.1', DATABASE_PORT=str(port),
               DATABASE_USER='recovery_test', DATABASE_PASSWORD='recovery_fixture_only', DATABASE_NAME=database)
    return env

try:
    # Preflight both before starting either. No service owned by another run is stopped.
    for label, port, database in CLUSTERS:
        directory = pathlib.Path('/tmp/pos-recovery-' + label + '-pg')
        if directory.exists():
            if (directory / 'PG_VERSION').read_text().strip() != '18':
                raise RuntimeError('Unexpected PostgreSQL major: ' + str(directory))
            if subprocess.run([str(PG/'pg_ctl'), '-D', str(directory), 'status'], capture_output=True).returncode == 0:
                raise RuntimeError('Fixture cluster already running; refuse concurrent ownership: ' + str(directory))
    for label, port, database in CLUSTERS:
        directory = pathlib.Path('/tmp/pos-recovery-' + label + '-pg')
        if not directory.exists():
            run('init-' + label, [str(PG/'initdb'), '-D', str(directory), '-U', 'recovery_test', '--auth=trust', '--no-locale'], HERE)
        run('start-' + label, [str(PG/'pg_ctl'), '-D', str(directory), '-l', str(directory/'server.log'), '-o', f'-h 127.0.0.1 -p {port} -k /tmp', 'start'], HERE)
        started.append(directory)
        result = subprocess.check_output([str(PG/'psql'), '-h','127.0.0.1','-p',str(port),'-U','recovery_test','-d','postgres','-Atc','SHOW data_directory'], text=True).strip()
        if result != str(directory): raise RuntimeError('Unexpected cluster identity')
        exists = subprocess.check_output([str(PG/'psql'), '-h','127.0.0.1','-p',str(port),'-U','recovery_test','-d','postgres','-Atc', f"SELECT 1 FROM pg_database WHERE datname='{database}'"], text=True).strip()
        if exists != '1':
            run('createdb-' + label, [str(PG/'createdb'), '-h','127.0.0.1','-p',str(port),'-U','recovery_test','-T','template0','-E','UTF8',database], HERE)
    env2 = fixture_env(55482, CLUSTERS[0][2]); env2['RUN_RECOVERY_POSTGRES']='1'
    run('repro-destino', ['npx','jest','--runInBand','src/recovery/recovery.postgres.spec.ts','src/recovery/recovery-contract.spec.ts'], NEST, env2)
    env4 = fixture_env(55484, CLUSTERS[1][2]); env4['RUN_RECOVERY_S4_POSTGRES']='1'
    run('repro-motor', ['npx','jest','--runInBand','src/recovery/recovery-import.postgres.spec.ts'], NEST, env4)
    env4.update(POS_RECOVERY_S6='1', POS_RECOVERY_S6_SUPPLIERS='2000', POS_RECOVERY_S6_REPORT=str(HERE/'repro-abc-metrics.json'))
    run('repro-pantalla-volumen', ['npx','jest','--runInBand','src/recovery/recovery-import.postgres.spec.ts','-t','complete authored commercial baseline'], NEST, env4)
    envf = os.environ.copy(); envf['POS_RECOVERY_METRICS']=str(HERE/'repro-export-metrics.json')
    run('repro-flutter', ['flutter','test','--no-pub','--concurrency=2','test/application/recovery','test/data/local/recovery','test/presentation/pages/recovery','test/application/sync/sync_installation_test.dart','test/application/sync/sync_network_gate_test.dart','--reporter','expanded'], FLUTTER, envf)
    run('repro-analyze', ['dart','analyze'], FLUTTER)
    run('repro-build-nest', ['npm','run','build'], NEST, fixture_env(55484, CLUSTERS[1][2]))
    run('repro-build-flutter', ['flutter','build','macos','--debug','--no-pub'], FLUTTER)
finally:
    for directory in reversed(started):
        subprocess.run([str(PG/'pg_ctl'),'-D',str(directory),'-m','fast','stop'], check=True)
    # Only known child logs; no private grant/input/installation files copied.
    for name in ['s6-ui','commercial-flutter','source-binding','source-killed-before','source-killed-after','source-restarted-before','source-restarted-after','transfer-start','transfer-chunk','transfer-validate','transfer-finalize','transfer-abort']:
        source = pathlib.Path('/tmp/pos-recovery-' + name + '.log')
        if started and source.exists(): shutil.copy2(source, HERE / ('repro-child-' + name + '.log'))
