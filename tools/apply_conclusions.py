"""「この記事の結論」の箇条を差し替える。python3 tools/apply_conclusions.py out.json [--write]
チェック：3つまで・全体140字以内・新しい箇条の数字が元の箇条にあること・<strong>以外のタグなし。"""
import json,re,sys,glob,datetime
NUM=re.compile(r'[0-9０-９][0-9０-９,，.．]*')
vis=lambda h: re.sub(r'<[^>]+>','',h)
def nums(h): return {n.replace(',','').replace('，','').rstrip('.．') for n in NUM.findall(vis(h))}
new=json.load(open(sys.argv[1],encoding='utf-8')); write='--write' in sys.argv
now=datetime.datetime.now(datetime.timezone(datetime.timedelta(hours=9))).strftime('%Y-%m-%dT%H:%M:%S')
ok=bad=0
for f in sorted(glob.glob('content/posts/*.json')):
    o=json.load(open(f,encoding='utf-8')); s=o['slug']
    if s not in new: continue
    b=o['body']; i=b.find('この記事の結論'); u0=b.find('<ul',i); u1=b.find('</ul>',i)
    seg=b[u0:u1]; old=re.findall(r'<li\b[^>]*>(.*?)</li>',seg,flags=re.S)
    items=new[s]; probs=[]
    if not 1<=len(items)<=3: probs.append(f'{len(items)}個')
    tot=sum(len(vis(x)) for x in items)
    if tot>140: probs.append(f'{tot}字')
    extra=set().union(*[nums(x) for x in items])-nums(' '.join(old))
    if extra: probs.append('元にない数字 '+','.join(sorted(extra)))
    if re.search(r'<(?!/?strong>)[^>]+>',''.join(items)): probs.append('タグ')
    if probs: bad+=1; print('NG',s,probs); continue
    ok+=1
    ul_open=re.match(r'<ul\b[^>]*>',seg).group(0)
    li_open=(re.search(r'<li\b[^>]*>',seg) or re.match('','')).group(0) or '<li>'
    nb=b[:u0]+ul_open+''.join(f'{li_open}{x}</li>' for x in items)+b[u1:]
    if write:
        o['body']=nb
        if o['status']=='publish': o['modified']=now
        json.dump(o,open(f,'w',encoding='utf-8'),ensure_ascii=False,indent=1)
print('ok',ok,'ng',bad,'(書き込み)' if write else '(確認のみ)')
