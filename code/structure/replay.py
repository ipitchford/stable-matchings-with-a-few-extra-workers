"""Offline exact replay. Compares parsed JSON, not just an exit status."""
def _check(condition, message='check failed'):
    if not condition:
        raise RuntimeError(message)
from pathlib import Path
import sys,json,subprocess,time,hashlib,platform
def run(name):
    before=time.perf_counter()
    source=Path(__file__).resolve().parent
    v=subprocess.run([sys.executable,'-B',str(source/(name+'.py'))],check=True,stdout=subprocess.PIPE,cwd=source)
    expected=(source/(name+'.json')).read_bytes()
    if json.loads(v.stdout)!=json.loads(expected):
        raise ValueError('Mismatch '+name)
    print(name,'exit',v.returncode,'JSON equal, expected SHA256',hashlib.sha256(expected).hexdigest(), '%.3f s'%(time.perf_counter()-before),flush=True)
if __name__=='__main__':
    print(platform.python_implementation(),platform.python_version(),platform.machine())
    for test in ['example','finite','extend','identity','rotation_check','pgf','excess','chords','chord_direct']:
        run(test)
    folder=Path(__file__).resolve().parent
    direct=json.loads((folder/'chord_direct.json').read_text())['results']
    local=json.loads((folder/'chords.json').read_text())['results']
    _check(len(direct)==4)
    for i,row in enumerate(direct):
        for key in ['ell','F_histogram']+['sum_F_power_'+str(j) for j in range(1,5)]:
            if row[key]!=local[i][key]:
                raise ValueError('Different chord results '+key)
    print('All four histograms and 16 power sums agree across chord implementations.')
