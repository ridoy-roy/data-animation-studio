from pathlib import Path
import argparse,csv,math,shutil,subprocess as sp,statistics
from PIL import Image,ImageDraw,ImageFont
from functools import lru_cache
P=Path(__file__).parent
W,H,FPS=1080,1350,30
DURATION=41.5
paper='#0C1729'; ink='#F6F9FD'; muted='#C3D2E3'; teal='#62DCD2'; dark='#182C42'; cyan='#80EEE4'
row_even='#15263B'; row_odd='#102035'
# Moderately bright, distinguishable hues on dark backgrounds; logos identify each business.
colors={'DHL':'#FF6571','DSV':'#75A8FA','KN':'#A7C8EF','NX':'#B5D85C','EXPD':'#F39081','CHR':'#20C4D2','UPS':'#DEA866','FDX':'#B49CF0','JBH':'#F1CC57','MAERSK':'#50B5EA'}
labels={'DHL':'DHL Group','DSV':'DSV','KN':'Kuehne+Nagel','NX':'NX Group','EXPD':'Expeditors','CHR':'C.H. Robinson','UPS':'UPS','FDX':'FedEx','JBH':'J.B. Hunt','MAERSK':'Maersk'}
data={}
with (P/'Logistics_Margin_Data.csv').open(encoding='utf-8',newline='') as stream:
 for r in csv.DictReader(stream):data.setdefault(int(r['year']),{})[r['company']]=float(r['margin_pct'])
years=sorted(data); assert len(years)==10 and all(set(v)==set(labels) for v in data.values())
# 1.5s opening, nine 3.1s transitions, 1.3s anchor holds, 1.7s final hold.
# A smoothstep starts and ends each interpolation at zero velocity.
start=1.5; move=3.10; dwell=1.30
dates=[0.0]+[start+i*(move+dwell)+move for i in range(9)]
def smooth(u):return u*u*(3-2*u)
def lim(y):
 v=data[y].values()
 return (-5 if min(v)<0 else 0,max(15,5*math.ceil(max(v)/5)))
def timeline(t):
 if t<start: return 0,0,True
 for j in range(9):
  a=start+j*(move+dwell);b=a+move
  if t<b:
   return j,smooth(max(0,min(1,(t-a)/move))),False
  if t<b+dwell:return j+1,0,True
 return 9,0,True
def state(n):
 j,u,exact=timeline(n/FPS);a=years[j];b=years[min(j+1,9)]
 if exact: v=data[a].copy()
 else:v={k:data[a][k]+(data[b][k]-data[a][k])*u for k in labels}
 lo,hi=lim(a);lo2,hi2=lim(b)
 low=lo+(lo2-lo)*u;high=hi+(hi2-hi)*u
 # sort based on the continuous modeled margin. At equal rounded observations use alpha.
 rank=sorted(labels,key=lambda k:(-v[k],k))
 return j,u,exact,v,rank,low,high
states=[state(n) for n in range(round(FPS*DURATION))]
changes=[[] for _ in range(10)]
for n in range(1,len(states)):
 for j,(a,b) in enumerate(zip(states[n-1][4],states[n][4])):
  if a!=b:changes[j].append((n,a,b))
@lru_cache(None)
def f(size,bold=True):
 path=P/'fonts'/('Inter_700Bold.ttf' if bold else 'Inter_400Regular.ttf')
 for candidate in [str(path), 'DejaVuSans-Bold.ttf' if bold else 'DejaVuSans.ttf', 'Arial Bold.ttf' if bold else 'Arial.ttf', 'arialbd.ttf' if bold else 'arial.ttf']:
  try:return ImageFont.truetype(candidate,size)
  except OSError:pass
 return ImageFont.load_default(size=size)
def tx(d,x,y,s,size,c=ink,anchor='lm',limit=1000,bold=True):
 while f(size,bold).getlength(s)>limit and size>16:size-=1
 d.text((x,y),s,font=f(size,bold),fill=c,anchor=anchor)
@lru_cache(None)
def logo(k):
 path=P/'logos'/f'{k}.png'
 if not path.exists():
  tile=Image.new('RGB',(174,66),'white')
  tx(ImageDraw.Draw(tile),87,33,labels[k],25,'#10253D','mm',limit=162)
  return tile
 im=Image.open(path).convert('RGBA'); im.thumbnail((155,52),Image.Resampling.LANCZOS)
 tile=Image.new('RGBA',(174,66),'#10243B' if k=='FDX' else '#FFFFFF')
 tile.alpha_composite(im,((174-im.width)//2,(66-im.height)//2))
 return tile.convert('RGB')
TOP=252;rh=76;BOTTOM=TOP+10*rh
XMIN=95;XMAX=705
base=Image.new('RGB',(W,H),paper);d=ImageDraw.Draw(base)
tx(d,36,34,'GLOBAL LOGISTICS  /  2006–2025',27,teal)
tx(d,36,92,'Revenue ≠ profitability',56,ink,limit=690)
tx(d,36,143,'Operating margin  •  10 selected groups',29,muted,limit=700)
d.line((32,181,1048,181),fill='#37516C',width=2)
tx(d,36,202,'RANK',23,muted)
tx(d,1040,202,'EBIT / REVENUE',23,muted,'rm')
for j in range(10):
 y=TOP+j*rh
 d.rectangle((30,y,1050,y+rh-1),fill=row_even if j%2==0 else row_odd)
 # rank labels are drawn per frame to handle exact ties.
d.line((32,TOP,1048,TOP),fill='#37516C',width=2)
d.line((32,BOTTOM,1048,BOTTOM),fill='#37516C',width=2)
# Dedicated attribution area, large enough for mobile reading.
d.line((32,1174,1048,1174),fill='#37516C',width=2)
tx(d,36,1197,'SOURCES  •  Annual reports, SEC filings and issuer releases',25,ink,limit=1010)
tx(d,36,1234,'Full data and methodology: github.com/ridoy-roy/data-animation-studio',25,teal,limit=1010)
tx(d,36,1271,'10 selected fiscal years; ≈ illustrative transitions; scale adjusts.',25,muted,limit=1010)
tx(d,36,1307,'Group EBIT ÷ revenue; business models differ. NX FY2021: 9 months.',25,muted,limit=1010)
tx(d,36,1335,'Public renderer: silent • Original video music: Savfk (CC BY 4.0)',20,muted,bold=False)
def scale(n):
 _,_,_,_,_,lo,hi=states[n];s=(XMAX-XMIN)/(hi-lo);return XMIN-lo*s,s
def row(k,slot,n):
 _,_,exact,vs,_,lo,hi=states[n]
 x0,s=scale(n);v=vs[k]
 col=row_even if slot%2==0 else row_odd
 im=Image.new('RGB',(971,rh),col);d=ImageDraw.Draw(im)
 # Grid inside row; tick labels on separate header.
 for t in range(-5,46,5):
  if lo-1e-7<=t<=hi+1e-7:
   xx=x0+t*s-80
   d.line((xx,0,xx,rh),fill='#667F99' if t==0 else '#263D55',width=2 if t==0 else 1)
 a=x0-80;b=x0+v*s-80
 d.rounded_rectangle((min(a,b),rh//2-17,max(a,b,min(a,b)+2),rh//2+17),radius=8,fill=colors[k] if v>=0 else '#FF8484')
 # Logo follows growing bar (previous freight-race visual language).
 lx=int(max(a,b)+7);im.paste(logo(k),(lx,rh//2-33))
 text=f'{v:.1f}%' if exact else f'≈{v:.1f}%'
 tx(d,956,rh//2,text,35,ink,'rm',limit=130)
 return im
def card_at(slot,n):
 st=states[n];k=st[4][slot]
 im=row(k,slot,n)
 if st[2]:return im
 # Never clip logos or numeric labels during rank changes.
 # Briefly dim the changing slot around a crossing; bars remain continuously interpolated.
 near=[c for c in changes[slot] if abs(c[0]-n)<=3]
 if not near:return im
 distance=min(abs(c[0]-n) for c in near)
 alpha=0.78+0.22*smooth(distance/3)
 bg=Image.new('RGB',im.size,row_even if slot%2==0 else row_odd)
 return Image.blend(bg,im,alpha)
def frame(n):
 j,u,exact,v,rank,lo,hi=states[n];a=years[j];b=years[min(j+1,9)]
 im=base.copy();d=ImageDraw.Draw(im)
 if exact:
  tx(d,1040,90,str(a),86,teal,'rm')
  tx(d,1040,143,'REPORTED SNAPSHOT',21,muted,'rm')
 else:
  tx(d,1040,95,f'{a} → {b}',47,teal,'rm',limit=338)
  tx(d,1040,143,'ILLUSTRATIVE TRANSITION',20,muted,'rm',limit=335)
 x0,s=scale(n)
 for t in range(-5,46,5):
  if lo-1e-7<=t<=hi+1e-7:
   xx=x0+t*s
   tx(d,xx,233,f'{t}%',19,muted,'mm',bold=False)
 for slot in range(10):
  im.paste(card_at(slot,n),(80,TOP+slot*rh))
  ranknum=1+sum(v[k]>v[rank[slot]] for k in rank) if exact else slot+1
  tx(d,54,TOP+slot*rh+rh//2,f'{ranknum:02d}',29,muted,'mm')
 d=ImageDraw.Draw(im)
 # Timeline uses the ten reported snapshot positions, deliberately not a calendar-linear scale.
 yy=1036; x1=36;x2=1044; dx=(x2-x1)/9; xx=x1+dx*(j+u)
 d.line((x1,yy,x2,yy),fill='#40536B',width=4);d.line((x1,yy,xx,yy),fill=teal,width=5)
 for i in range(10):
  x=x1+dx*i;d.ellipse((x-5,yy-5,x+5,yy+5),fill=teal if x<=xx else '#7890A8')
 d.ellipse((xx-10,yy-10,xx+10,yy+10),fill=teal,outline='white',width=3)
 d.rounded_rectangle((30,1056,1050,1161),radius=17,fill=dark)
 # reported statistics, never interpolate.
 reported=data[a];top=max(reported.values());median=statistics.median(reported.values())
 tx(d,50,1076,f'{a}  •  REPORTED SNAPSHOT' + ('  /  SAMPLE PEAK' if a==2022 else ''),23,cyan,limit=630)
 tx(d,50,1109,'HIGHEST MARGIN',23,'#B9D2E3')
 tx(d,50,1140,f'{top:.1f}%',43,'#FFFFFF')
 d.line((530,1095,530,1150),fill='#39546B',width=2)
 tx(d,558,1109,'MEDIAN OF 10 GROUPS',23,'#B9D2E3')
 tx(d,558,1140,f'{median:.1f}%',43,'#FFFFFF')
 return im
def main(argv=None):
 parser=argparse.ArgumentParser(description="Render the public, silent operating-margin visualization.")
 parser.add_argument("--snapshot", type=int, choices=years, help="Export an exact reported fiscal-year frame.")
 parser.add_argument("--output", type=Path, help="Destination file; defaults to output/ under the project.")
 args=parser.parse_args(argv)
 if args.snapshot is not None:
  out=args.output or P/"output"/f"snapshot_{args.snapshot}.png"
  out.parent.mkdir(parents=True,exist_ok=True)
  n=next(i for i,st in enumerate(states) if st[2] and years[st[0]]==args.snapshot)
  frame(n).save(out)
  print(f"Saved {out}")
  return
 if not shutil.which("ffmpeg"):
  parser.error("FFmpeg is required for video export; install it and add it to PATH, or use --snapshot.")
 out=args.output or P/"output"/"logistics_editorial.mp4"
 out.parent.mkdir(parents=True,exist_ok=True)
 cmd=['ffmpeg','-y','-v','error','-f','rawvideo','-pix_fmt','rgb24','-s',f'{W}x{H}','-r',str(FPS),'-i','-','-an','-c:v','libx264','-preset','veryfast','-crf','17','-pix_fmt','yuv420p','-threads','4','-movflags','+faststart',str(out)]
 with sp.Popen(cmd,stdin=sp.PIPE) as proc:
  try:
   for n in range(len(states)):proc.stdin.write(frame(n).tobytes())
  finally:proc.stdin.close()
  if proc.wait()!=0:raise RuntimeError("FFmpeg encoding failed")
 print(f"Saved {out}")

if __name__=='__main__':
 main()
