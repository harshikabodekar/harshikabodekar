"""Render the profile's self-contained SVG cards. Run with --refresh for public GitHub data."""
from __future__ import annotations
import argparse, base64, calendar, datetime as dt, html, json, os, re
from pathlib import Path
from urllib.request import Request, urlopen

ROOT=Path(__file__).resolve().parents[1]
DIR=ROOT/'cards'
DATA=ROOT/'data'
BLUE='#2f55ff'; PAPER='#f3f3f1'; INK='#111111'; GRAY='#595962'
STATIC=os.environ.get('STATIC')=='1'
OUT=Path(os.environ['CARD_OUTPUT']) if os.environ.get('CARD_OUTPUT') else DIR
OUT.mkdir(parents=True,exist_ok=True)
def font(name):
 return base64.b64encode((DIR/name).read_bytes()).decode()
FONT=(f"@font-face{{font-family:Instrument;src:url(data:font/woff;base64,{font('serif.woff')})}}"
      f"@font-face{{font-family:Instrument;font-style:italic;src:url(data:font/woff;base64,{font('serif-italic.woff')})}}")
MOTION="""
.r{animation:rise .62s both var(--d,0s);transform-box:fill-box;transform-origin:center}
.a{animation:appear .26s both var(--d,0s)}
.b{animation:grow .75s cubic-bezier(.15,.74,.27,1) both var(--d,0s);transform-box:fill-box;transform-origin:bottom}
.t{animation:tile .79s cubic-bezier(.16,.94,.28,1.14) both var(--d,0s);transform-box:fill-box;transform-origin:bottom}
.glow{animation:shine 4.8s 1.45s infinite}
.count-frame{opacity:0;animation:countFrame .065s steps(1,end) var(--d)}
.count-final{animation:appear .08s both var(--d)}
@keyframes countFrame{from{opacity:1}to{opacity:0}}
@keyframes rise{from{opacity:0;transform:translateY(18px)}to{opacity:1;transform:translateY(0)}}
@keyframes appear{from{opacity:0}to{opacity:1}}
@keyframes grow{from{transform:scaleY(.04)}to{transform:scaleY(1)}}
@keyframes tile{from{opacity:0;transform:translateY(23px) rotate(-3deg)}to{opacity:1;transform:none}}
@keyframes shine{0%,40%,100%{opacity:1}65%{opacity:.60}}
@media(prefers-reduced-motion:reduce){*{animation:none!important;transform:none!important;opacity:1!important}.count-frame{display:none!important}}
"""
def esc(x): return html.escape(str(x),quote=True)
def tx(x,y,s,sz=14,fill=INK,kind='sans',attr=''):
 ff={'sans':'system-ui, sans-serif','mono':'monospace','serif':'Instrument, Georgia, serif'}[kind]
 return f'<text x="{x}" y="{y}" font-family="{ff}" font-size="{sz}" fill="{fill}" {attr}>{esc(s)}</text>'
def rect(x,y,w,h,fill,rx=0,attr=''):
 return f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="{rx}" fill="{fill}" {attr}/>'
def anim(cls, delay):return f'class="{cls}" style="--d:{delay:.2f}s"'
def svg(name,w,h,body,title,desc='',use_font=True):
 css=(FONT if use_font else '')+('' if STATIC else MOTION)
 data=f'<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}" role="img"><title>{esc(title)}</title><desc>{esc(desc)}</desc><style>{css}</style>{body}</svg>\n'
 (OUT/(name+'.svg')).write_text(data,encoding='utf-8')

def refresh():
 now=dt.datetime.now(dt.timezone.utc).date()
 start=now.replace(month=1,day=1)
 url=f'https://github.com/users/harshikabodekar/contributions?from={start}&to={now}'
 with urlopen(Request(url,headers={'User-Agent':'Harshika GitHub README card renderer'}),timeout=40) as res:
  s=res.read(2_000_000).decode()
 ids=dict(re.findall(r'data-date="([0-9-]+)" id="([^"]+)"',s))
 tips=dict(re.findall(r'<tool-tip\b[^>]*\bfor="([^"]+)"[^>]*>([^<]+)</tool-tip>',s))
 day={}
 for n in range((now-start).days+1):
  d=(start+dt.timedelta(days=n)).isoformat()
  m=re.match(r'(\d+|No) contributions?\b',html.unescape(tips.get(ids.get(d,''),'')))
  if not m: raise ValueError('Missing public GitHub count for '+d)
  day[d]=0 if m[1]=='No' else int(m[1])
 (DATA/'contributions.json').write_text(json.dumps(day,indent=2)+'\n')
parser=argparse.ArgumentParser()
parser.add_argument('--refresh',action='store_true')
parser.add_argument('--stats-only',action='store_true')
args=parser.parse_args()
if args.refresh: refresh()
d=json.loads((DATA/'contributions.json').read_text())
days=sorted((dt.date.fromisoformat(k),v) for k,v in d.items())
first,last=days[0][0],days[-1][0]
assert first.month==1 and first.day==1 and first.year==last.year
assert [a for a,b in days]==[first+dt.timedelta(days=i) for i in range((last-first).days+1)]
assert all(type(n) is int and n>=0 for _,n in days)
total=sum(n for _,n in days)
active=sum(n>0 for _,n in days)
peak=max(n for _,n in days)
best=term=0
for day,n in days:
 term=term+1 if n else 0
 best=max(best,term)
current=0
streak_days=days if days[-1][1] else days[:-1]
for day,n in reversed(streak_days):
 if not n: break
 current+=1

if not args.stats_only:
 h=rect(0,0,880,420,PAPER,14)+rect(48,49,8,8,BLUE,2)
 h+=tx(66,57,'FINAL-YEAR CSE STUDENT',12,GRAY,'mono','letter-spacing="1.35"')
 h+=tx(44,190,'Harshika',114,INK,'serif',f'{anim("r",.15)} letter-spacing="-2.5"')
 h+=f'<g class="glow">{tx(44,290,"Bodekar",114,BLUE,"serif",f"{anim('r',.30)} font-style=\042italic\042 letter-spacing=\042-2.5\042")}</g>'
 h+=tx(48,338,'I build testable AI workflows and',19,'#37373b')+tx(48,365,'frontends that make them easy to use.',19,'#37373b')
 h+=tx(48,396,'View my portfolio ↗',16,BLUE,'mono')
 # Abstract terminal rhythm: shape and indentation only, with no encoded letters.
 h+=tx(477,83,'INFERENCE',12,INK,'mono','letter-spacing="2.2"')
 for x in range(478,817,8):
  h+=f'<circle cx="{x}" cy="103" r=".72" fill="#bababa"/>'
 blocks=[
  (0,[7,11,4,9]), (4,[11,6,13]), (4,[7,7,8,4]),
  (8,[5,11,5,6]), (4,[10,8,7]), (4,[7,4,8,11]),
  (0,[8,6,4]),
 ]
 for row,(indent,lengths) in enumerate(blocks):
  col=indent
  for j,n in enumerate(lengths):
   for i in range(n):
    x=478+col*8; y=126+row*29
    opacity=1 if (i+row+j)%6 else .48
    h+=f'<g fill="#161616" {anim("a",.28+row*.24+col*.027)}><circle cx="{x}" cy="{y}" r="1.9" opacity="{opacity}"/><circle cx="{x}" cy="{y+4}" r=".91" opacity=".64"/></g>'
    col+=1
   col+=2
 h+=f'<g {anim("a",2.59)}>'+''.join(f'<circle cx="{478+j*3}" cy="{341+i*3}" r=".9" fill="#161616"/>' for j in range(4) for i in range(2))+'</g>'
 svg('hero',880,420,h,'Harshika Bodekar — AI engineering and frontend','Black dots animate into abstract indented rows, evoking typed code without spelling anything out. Open Harshika’s portfolio.')

g=rect(0,0,880,245,PAPER,14)
g+=tx(43,60,f'{total:,} contributions',36,INK,'serif',anim('r',.8))
g+=tx(836,60,f'PUBLIC GITHUB • {last.strftime("%d %b %Y").upper()}',12,GRAY,'mono','text-anchor="end" letter-spacing="1"')
palette=['#dedee0','#c7d1ff','#92a7ff','#6280ff',BLUE]
baseline=first-dt.timedelta(days=(first.weekday()+1)%7)
for day,n in days:
 idx=(day-baseline).days; col,row=divmod(idx,7)
 level=0 if not n else 1 if n<3 else 2 if n<5 else 3 if n<9 else 4
 g+=rect(44+15*col,85+15*row,12,12,palette[level],3,anim('a',.98+col*.014+row*.013))[:-2]+f'><title>{day}: {n}</title></rect>'
for m in range(1,last.month+1):
 day=dt.date(first.year,m,1)
 g+=tx(44+((day-baseline).days//7)*15,216,calendar.month_abbr[m],11,GRAY,'mono')
g+=tx(706,235,'less',10,GRAY,'mono')
for i,c in enumerate(palette): g+=rect(736+15*i,225,12,12,c,3)
g+=tx(818,235,'more',10,GRAY,'mono')
svg('heatmap',880,245,g,f'{total} public GitHub contributions in {first.year}',f'As of {last.isoformat()}')

counts=[sum(n for t,n in days if t.month==m) for m in range(1,13)]
bestmonth=max(range(12),key=counts.__getitem__)
a=rect(0,0,880,340,PAPER,14)
a+=tx(40,49,f'{first.year} ON GITHUB',12,GRAY,'mono','letter-spacing="1.2"')
a+=tx(40,103,f'{total:,} contributions',43,INK,'serif',anim('r',1.64))
for j,count in enumerate(counts):
 x=40+47.5*j; height=max(5,round(125*count/max(1,max(counts))))
 a+=rect(x,290-height,36,height,BLUE if j==bestmonth else INK if count else '#c4c4be',4,anim('b',1.88+.055*j))
 a+=tx(x+18,313,calendar.month_abbr[j+1],11,GRAY,'mono','text-anchor="middle"')
 if j==bestmonth: a+=tx(x+18,280-height,str(count),11,BLUE,'mono','text-anchor="middle"')
a+='<path d="M616 67v243" stroke="#d6d6d2"/>'
for k,(value,label) in enumerate([(f'{current}d / {best}d','current / best streak'),(active,'active days'),(peak,'contributions on busiest day')]):
 yy=104+k*92
 a+=tx(649,yy,value,40,INK,'serif',anim('r',2.22+.18*k))
 a+=tx(650,yy+24,label,13,GRAY)
svg('activity',880,340,a,f'{total} contributions, {active} active days, {peak} on busiest day',f'{current}-day current streak and {best}-day best streak; public data.')

if not args.stats_only:
 for k,(name,color,fg,category,big,unit,lines) in enumerate([
  ('build',BLUE,'#ffffff','BUILD','4','agents',['MolecuLens: literature, target,','molecule and prediction,','connected in one team workflow.']),
  ('review','#ef3b2d','#ffffff','OPEN SOURCE','102','tests',['Independently verified the','Gemini CLI session-resume','fix on Linux.']),
  ('frontend','#ffc81a',INK,'FRONTEND','01','featured app',['feelbetter: AI conversation','modes and a responsive,','human-first interface.'])
 ]):
  b=rect(0,0,284,210,color,14)+tx(24,38,category,13,fg,'mono','letter-spacing="1.3"')+tx(255,38,'↗',17,fg,'mono','text-anchor="end"')
  if not STATIC:
   for frame in range(9):
    value=round(int(big)*frame/9)
    b+=tx(23,115,str(value).zfill(2) if k==2 else value,71,fg,'serif',anim('count-frame',3.18+k*.24+frame*.065))
  b+=tx(23,115,big,71,fg,'serif',anim('count-final',3.18+k*.24+9*.065))+tx(83 if k==0 else 116 if k==1 else 82,113,unit,24,fg,'serif','font-style="italic"')
  for i,l in enumerate(lines):b+=tx(24,148+20*i,l,14,fg)
  svg(name,284,210,f'<g {anim("t",3.0+k*.24)}>{b}</g>',category+' — '+big+' '+unit,' '.join(lines))
 for k,(name,tag,headline,copy,tags) in enumerate([
  ('moleculens','01 / AGENT SYSTEMS','MolecuLens',['Multi-agent team project. I built','the Molecule Agent feedback loop','and integrated the CLI workflow.'],'PYTHON • MULTI-AGENT'),
  ('llm-lab','02 / LLM LAB','Build Your Own LLM',['Train a tiny GPT and build a','RAG pipeline with Python','running in your browser.'],'PYTHON • PYODIDE • RAG'),
  ('feelbetter','03 / AI PRODUCT','feelbetter',['A wellness check-in app with','AI conversations and a responsive','interface. No scoring or diagnoses.'],'AI • FRONTEND')
 ]):
  b=rect(0,0,284,210,PAPER,14)+tx(21,38,tag,11,GRAY,'mono','letter-spacing="1"')+tx(21,92,headline,32 if name=='llm-lab' else 37,INK,'serif')+tx(261,38,'↗',15,BLUE,'mono','text-anchor="end"')
  for i,l in enumerate(copy): b+=tx(21,125+18*i,l,12,'#38383d')
  b+=tx(21,191,tags,10,BLUE,'mono')
  svg(name,284,210,f'<g {anim("r",3.80+k*.18)}>{b}</g>',headline,' '.join(copy))


if not args.stats_only:
 for i,(key,title,lines,bg,fg) in enumerate([
  ('tech-ai','AI workflows',['Python · LangChain','LangGraph · Groq API'],'#ffffff',INK),
  ('tech-ml','ML & data',['scikit-learn · RDKit'],'#ffffff',INK),
  ('tech-web','Web & product',['TypeScript · Next.js','Tailwind CSS · Supabase'],'#ffffff',INK),
 ]):
  b=rect(0,0,284,210,bg,14)+tx(22,38,'TECH STACK',12,fg,'mono','letter-spacing="1"')+tx(22,104,title,40,fg,'serif')
  for j,line in enumerate(lines): b+=tx(22,147+22*j,line,14,fg)
  svg(key,284,210,f'<g {anim("r",4.0+i*.11)}>{b}</g>',title,', '.join(lines))
 for i,(key,title,desc,bg) in enumerate([
  ('contact-email','Email','harshikabodekar02@gmail.com',BLUE),
  ('contact-linkedin','LinkedIn','Harshika Bodekar','#ef3b2d')
 ]):
  b=rect(0,0,430,117,bg,13)+tx(22,28,'CONTACT ME',11,'#fff','mono','letter-spacing="1"')+tx(22,65,title,38,'#fff','serif')+tx(22,92,desc,15,'#fff')+tx(404,34,'↗',18,'#fff','mono','text-anchor="end"')
  svg(key,430,117,f'<g {anim("r",4.1+i*.14)}>{b}</g>',title,desc)
 entries=json.loads((DATA/'contributions-showcase.json').read_text())
 for idx,(key,title,kind,detail,_) in enumerate(entries):
  bg,fg=[(BLUE,'#ffffff'),('#ef3b2d','#ffffff'),('#ffc81a',INK)][idx%3]
  b=rect(0,0,284,210,bg,14)
  b+=tx(22,38,kind,11,fg,'mono','letter-spacing="1"')+tx(261,38,'↗',16,fg,'mono','text-anchor="end"')
  b+=tx(22,104,title,34 if len(title)>16 else 39,fg,'serif')
  b+=tx(22,153,detail,13,fg)
  svg('oss-'+key,284,210,f'<g {anim("r",3.85+idx*.06)}>{b}</g>',title+' — '+kind,detail)
