import json, base64, math, textwrap, re
from pathlib import Path
from html import escape
ROOT=Path(__file__).resolve().parents[1]
def load(n): return json.loads((ROOT/'config'/f'{n}.json').read_text())
p=load('profile'); a=load('about-me'); f=load('focus-areas'); t=load('technologies'); pr=load('projects'); g=load('graphics'); s=load('statistics'); c=load('theme')['colors']; out=ROOT/g['output']['directory']; out.mkdir(parents=True,exist_ok=True)
metrics=ROOT/s['output']['metrics_file']; m=json.loads(metrics.read_text()) if metrics.exists() else {}
alias={'python.svg':'python-original.svg','kafka.svg':'apachekafka-original.svg','airflow.svg':'apacheairflow-original.svg','aws.svg':'AWS.svg'}
icons={i['name']:i['icon'] for i in t['items']}; icons['Pandas']='assets/icons/pandas-original.svg'
def img(path,x,y,w,h):
 q=ROOT/path
 if not q.exists(): q=q.with_name(alias[q.name])
 mime='image/svg+xml' if q.suffix=='.svg' else 'image/png'
 return f'<image x="{x}" y="{y}" width="{w}" height="{h}" href="data:{mime};base64,{base64.b64encode(q.read_bytes()).decode()}" preserveAspectRatio="xMidYMid meet"/>'
def txt(x,y,v,size=18,color=None,weight=400,anchor='start'):
 return f'<text x="{x}" y="{y}" font-size="{size}" fill="{color or c["text_primary"]}" font-weight="{weight}" text-anchor="{anchor}">{escape(str(v))}</text>'
def lines(x,y,v,width,size=18,step=23): return ''.join(txt(x,y+i*step,z,size) for i,z in enumerate(textwrap.wrap(v,width)))
def panel(w,h,title=''):
 return f'<rect x="1" y="1" width="{w-2}" height="{h-2}" rx="14" fill="url(#panel)" stroke="{c["border"]}" stroke-width="2"/>'+ (f'<path d="M2 40 H{w-2}" stroke="{c["border"]}" opacity=".5"/>'+txt(16,28,title,23,weight=700) if title else '')
def save(name,w,h,body):
 svg=f'<svg xmlns="http://www.w3.org/2000/svg" width="{w*2}" height="{h*2}" viewBox="0 0 {w} {h}" font-family="Arial,Helvetica,sans-serif"><defs><linearGradient id="panel" x2="0" y2="1"><stop stop-color="{c["panel_secondary"]}"/><stop offset="1" stop-color="{c["background"]}"/></linearGradient><linearGradient id="metal" x2="0" y2="1"><stop stop-color="#fff"/><stop offset="1" stop-color="#94a3b8"/></linearGradient></defs><rect width="100%" height="100%" fill="{c["background"]}"/>{body}</svg>'
 (out/f'{name}.svg').write_text(svg)
def tag(name,w,url=None):
 v=f'<img src="assets/dashboard/{name}.svg" width="{w}" alt="{name.replace("-"," ")}">'
 return f'<a href="{escape(url,quote=True)}">{v}</a>' if url else v
P=p['profile']; links=p['links']; body=img(g['header']['background'],0,0,1600,205)+img(g['header']['globe'],0,0,370,205)+img(g['header']['vehicle'],1190,0,410,205)
body+=txt(800,76,P['name'],67,'url(#metal)',700,'middle')+txt(800,119,P['education']+' | '+P['graduation_year'],31,weight=700,anchor='middle')+'<rect x="495" y="137" width="610" height="48" rx="24" fill="#100a20" stroke="#00e5ff" stroke-width="2"/>'+txt(800,169,P['headline'],25,weight=700,anchor='middle'); save('header',1600,205,body)
for i in t['items']:
 name=i['name']; save('tech-'+name.lower().replace(' ','-'),250,94,panel(250,94)+img(i['icon'],100,8,50,50)+txt(125,81,name,23,weight=700,anchor='middle'))
save('about',390,222,panel(390,222,a['title'])+lines(18,64,a['description'],42,17,22))
save('focus',390,222,panel(390,222,f['title'])+''.join(txt(15,65+i*25,'✓',20,c['accent'])+txt(40,65+i*25,v,16) for i,v in enumerate(f['items'])))
b=panel(390,222,s['statistics']['title']);
for j,(label,key) in enumerate([('Repos','repositories'),('Commits','commits'),('Stars','stars'),('Forks','forks')]):
 x=49+j*97; b+=txt(x,85,label,17,anchor='middle')+txt(x,122,m.get(key,'—'),30,c['accent'],700,'middle')
b+=txt(18,180,'Total Contributions',20)+txt(365,180,m.get('total_contributions','—'),30,c['accent'],700,'end'); save('statistics',390,222,b)
b=panel(390,222,s['languages']['title']); langs=m.get('languages',{}); total=sum(langs.values()); offset=0
b+='<circle cx="90" cy="130" r="55" fill="none" stroke="#302044" stroke-width="24"/>'
for j,(name,value) in enumerate(list(langs.items())[:5]):
 frac=value/total if total else 0; color=s['languages']['colors'][j]; circumference=2*math.pi*55; b+=f'<circle cx="90" cy="130" r="55" fill="none" stroke="{color}" stroke-width="24" stroke-dasharray="{frac*circumference} {circumference}" stroke-dashoffset="{-offset*circumference}" transform="rotate(-90 90 130)"/>'; offset+=frac; b+=txt(170,75+j*26,name,15,color)+txt(375,75+j*26,f'{frac:.0%}',15,anchor='end')
if not total: b+=lines(170,110,'No language data yet' if metrics.exists() else 'Awaiting GitHub data',23,16)
save('languages',390,222,b)
save('projects-heading',1600,42,panel(1600,42)+txt(18,29,pr['title'],25,weight=700))
for i in pr['items']:
 b=panel(520,150)+img(i['image'],10,10,155,130)+lines(177,25,i['name'],32,19,21)+lines(177,72,i['description'],43,14,17)
 for j,name in enumerate(i['technologies']):
  x=177+j*82; b+=img(icons[name],x,119,19,19)+txt(x+22,134,name,12)
 save(i['id'],520,150,b)
b=panel(950,125,'Contribution Activity (Last 12 Weeks)'); days=m.get('contributions',[])
for col in range(12):
 for row in range(7):
  idx=col*7+row; val=days[idx] if idx<len(days) else None; color=s['contributions']['colors'][min(4,val)] if isinstance(val,int) and val>=0 else '#211334'; b+=f'<rect x="{80+col*69}" y="{46+row*10}" width="60" height="8" rx="2" fill="{color}"/>'
for row,label in [(1,'Mon'),(3,'Wed'),(5,'Fri')]: b+=txt(15,54+row*10,label,10)
if not days: b+=txt(930,29,'Awaiting GitHub data',13,anchor='end')
save('contributions',950,125,b)
for key in ['repositories','linkedin','projects','learning']:
 save('link-'+key,150,60,panel(150,60)+txt(75,36,key.title(),17,weight=700,anchor='middle'))
rows=[[tag('header',1000)],[tag('tech-'+i['name'].lower().replace(' ','-'),160,i['url']) for i in t['items']],[tag(n,245) for n in ['about','focus','statistics','languages']],[tag('projects-heading',1000)],[tag(i['id'],325,i['url'] if i.get('status')!='planned' else None) for i in pr['items']],[tag('contributions',590)]+[tag('link-'+k,95,links.get(k) or None) for k in ['repositories','linkedin','projects','learning']]]
readme='\n\n'.join('<p align="center">\n'+''.join(row)+'\n</p>' for row in rows)+'\n\nFeatured projects are planned. Unconfigured links are inactive.\n'; (ROOT/'README.md').write_text(readme)
print('Generated',len(list(out.glob('*.svg'))),'SVG components')
