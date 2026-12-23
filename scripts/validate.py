"""Offline integrity checks for a source or installed Skill. Does not resolve remote URLs."""
import re,json,urllib.parse
from pathlib import Path
root=Path(__file__).resolve().parents[1]
errors=[];links=0
for p in root.rglob('*'):
    if '.git' in p.parts or '__pycache__' in p.parts or not p.is_file():continue
    if p.is_symlink() or (p.suffix not in ('.md','.py','.json') and p.name!='.gitignore'):
        errors.append('unexpected file '+str(p.relative_to(root)));continue
    text=p.read_text(encoding='utf-8')
    if p.suffix=='.md':
        if re.search(r'/(?:Users|Applications|home|var/folders)/|-----BEGIN (?:\w+ )*PRIVATE KEY|\b(?:gh[pousr]_|github_pat_)\w{16,}|(?<![\d.])(?:10\.\d+|192\.168|172\.(?:1[6-9]|2\d|3[01]))\.\d+\.\d+(?![\d.])',text):errors.append('review '+str(p.relative_to(root)))
        for target in re.findall(r'\[[^\[\]\n]*\]\(([^)\n]+)\)',text):
            u=urllib.parse.unquote(target.strip('<>').split('#',1)[0])
            if not u or re.match(r'^(?:https?://|mailto:)',u):continue
            dest=(p.parent/u).resolve();links+=1
            if not dest.is_relative_to(root) or not dest.exists():errors.append(str(p.relative_to(root))+' broken target '+u)
for v in ('63ga','7ga'):
    index=json.loads((root/'references'/v/'tools.json').read_text())
    if not {'model_list','model_discover','model_plan','model_validate','model_apply'}<=index.keys():errors.append(v+' missing core tool')
    if any(set(t)!={'action','required','readOnly'} for t in index.values()):errors.append(v+' contract contains unexpected fields')
    print(v,len(index))
print('local file references',links,'issues',len(errors))
if errors:raise SystemExit('\n'.join(errors[:20]))
