"""Run an archived reaction input with the original GFN2-xTB-trained RitS model."""
import argparse,json,os,subprocess,sys
from pathlib import Path
p=argparse.ArgumentParser(description=__doc__)
p.add_argument('--list',action='store_true')
p.add_argument('--example')
p.add_argument('--repo',type=Path)
p.add_argument('--ckpt',type=Path,default=Path(__file__).resolve().parents[1]/'rits.ckpt')
p.add_argument('--output',type=Path,default=Path('sampled.xyz'))
p.add_argument('--n-samples',type=int,default=10)
p.add_argument('--device',default='auto')
a=p.parse_args()
rows=json.loads(Path(__file__).with_name('examples.json').read_text())
if a.list:
 print('\n'.join(r['id'] for r in rows));sys.exit(0)
if not a.repo or not a.example:p.error('--repo and --example are required unless --list is used')
row=next((r for r in rows if r['id']==a.example),None)
if row is None:p.error('Unknown example; use --list')
repo=a.repo.resolve();output=a.output.resolve();output.parent.mkdir(parents=True,exist_ok=True)
env=os.environ.copy();env['PYTHONPATH']=str(repo/'src')+os.pathsep+env.get('PYTHONPATH','')
cmd=[sys.executable,str(repo/'scripts/sample_transition_state.py'),'--reaction_smarts',row['reaction_smarts'],'--config',str(repo/'scripts/conf/rits.yaml'),'--ckpt',str(a.ckpt.resolve()),'--output',str(output),'--charge',str(row['charge']),'--kekulize','--add_stereo','--num_steps','25','--n_samples',str(a.n_samples),'--device',a.device]
subprocess.run(cmd,cwd=repo,env=env,check=True)
