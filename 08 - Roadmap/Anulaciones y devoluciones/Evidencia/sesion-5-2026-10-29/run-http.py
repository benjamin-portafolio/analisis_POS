import os,subprocess,time,json,signal,sys
from pathlib import Path
base=Path('/tmp/pos-session5'); label=sys.argv[1]
backend='/Users/benjamin/Library/CloudStorage/GoogleDrive-benjamin94833@gmail.com/My Drive/Projects/POS/pos-nest'
env=dict(os.environ,DATABASE_HOST='127.0.0.1',DATABASE_PORT='55485',DATABASE_USER='pos_session5',DATABASE_PASSWORD='isolated',DATABASE_NAME='pos_nest_test_session5',POS_ADJUSTMENTS_URL_FILE=str(base/(label+'.json')))
with (base/(label+'-server.log')).open('w') as output:
 server=subprocess.Popen(['npx','ts-node','test/support/sale-adjustments-server.ts'],cwd=backend,env=env,stdout=output,stderr=subprocess.STDOUT,start_new_session=True)
 try:
  target=base/(label+'.json')
  for i in range(300):
   if target.exists(): break
   if server.poll() is not None: raise RuntimeError('server exited')
   time.sleep(.1)
  url=json.loads(target.read_text())['url']
  env.update(POS_ADJUSTMENTS_SYNC_URL=url,POS_ADJUSTMENTS_LEGACY_URL='http://127.0.0.1:61851')
  with (base/(label+'.log')).open('w') as log:
   result=subprocess.run(['flutter','test','--no-pub','test/integration/sale_adjustments_server_test.dart','--reporter','expanded'],cwd='/Users/benjamin/Projects/POS/pos_flutter',env=env,stdout=log,stderr=subprocess.STDOUT)
  print(label,'exit',result.returncode, 'server',url)
 finally:
  os.killpg(server.pid,signal.SIGTERM)
  try: server.wait(timeout=10)
  except subprocess.TimeoutExpired: os.killpg(server.pid,signal.SIGKILL)
sys.exit(result.returncode)
