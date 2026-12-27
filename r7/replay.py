"""Check the packaged files and repeat the local evidence, including the Appendix B drawing."""
from pathlib import Path
from hashlib import sha256
from subprocess import run
import sys
if not __debug__:raise RuntimeError('Enable assertions')
base=Path(__file__).resolve().parent
lines=(base/'SHA256SUMS').read_text().splitlines()
for line in lines:
    digest,f=line.split('  ',1)
    assert sha256((base/f).read_bytes()).hexdigest()==digest, f
print('Manifest checked',len(lines),flush=True)
for name in ('compare','cuts_new','starts','scope_test','direct_checks','cost_checks','nonplanar_checks','figures6','figure_cost','range_test'):
    args=[sys.executable,'-B',name+'.py']
    log=name+'.log'
    if name=='range_test' and '--full' in sys.argv:
        args.append('--full')
        log='range-full.log'
    result=run(args,cwd=base,capture_output=True,text=True)
    if result.returncode:raise RuntimeError(result.stderr)
    assert result.stdout==(base/log).read_text(),name
    print(log,'OK',flush=True)
