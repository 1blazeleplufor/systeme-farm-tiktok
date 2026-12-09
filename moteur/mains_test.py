import sys, math, cairo
sys.path.insert(0,''+__import__('os').path.dirname(__file__)+'')
import importlib, mains; importlib.reload(mains)
W,H=1600,1000
s=cairo.ImageSurface(cairo.FORMAT_RGB24,W,H); c=cairo.Context(s)
c.set_source_rgb(0.2,0.16,0.3); c.paint()
skins=[(0.78,0.55,0.38),(0.55,0.36,0.24),(0.93,0.76,0.6)]
def sleeve(x,y,ang,L=120,w=46):
    c.save(); c.translate(x,y); c.rotate(ang); c.rectangle(-L,-w/2,L,w); c.set_source_rgb(0.08,0.07,0.1); c.fill_preserve(); c.set_source_rgb(0,0,0); c.set_line_width(3); c.stroke(); c.restore()
# ligne 1 : grandes tailles (gros plan)
sz=200
sleeve(160,200,math.pi/2*0.9); mains.main_relax(c,(160,200),math.pi/2*0.9,sz,skins[0],False,0.25)
sleeve(420,230,0.0); 
def verre(c):
    c.rectangle(58-14,-30,28,56); c.set_source_rgba(0.75,0.85,0.95,0.8); c.fill_preserve(); c.set_source_rgb(0.05,0.03,0.1); c.set_line_width(1.6); c.stroke()
mains.main_poing(c,(420,230),0.0,sz,skins[1],False,verre)
sleeve(700,260,-0.15); mains.main_tel_dos(c,(700,260),-0.15,sz,skins[0])
sleeve(1000,330,-math.pi/2+0.2); e=mains.main_clope(c,(1000,330),-math.pi/2+0.2,sz,skins[2])
c.arc(*e,6,0,6.3); c.set_source_rgb(1,0.3,0); c.fill()
def ecran(c,x,y,w,h):
    g=cairo.LinearGradient(0,y,0,y+h); g.add_color_stop_rgb(0,0.35,0.2,0.6); g.add_color_stop_rgb(1,0.9,0.5,0.4); c.set_source(g); c.rectangle(x,y,w,h); c.fill()
mains.main_tel_pov(c,1350,300,230,460,skins[1],True,0.06,ecran)
# ligne 2 : petites tailles (plans moyens)
for i,sz in enumerate((70,55)):
    y0=720+i*150
    sleeve(120,y0,math.pi/2*0.95,60,22); mains.main_relax(c,(120,y0),math.pi/2*0.95,sz,skins[0],True,0.35)
    sleeve(300,y0,0.1,60,22); mains.main_poing(c,(300,y0),0.1,sz,skins[1],False,verre)
    sleeve(520,y0,-0.2,60,22); mains.main_tel_dos(c,(520,y0),-0.2,sz,skins[2])
    sleeve(760,y0+30,-math.pi/2+0.25,60,22); mains.main_clope(c,(760,y0+30),-math.pi/2+0.25,sz,skins[0],True)
mains.main_tel_pov(c,1150,780,110,220,skins[0],False,-0.08,ecran)
s.write_to_png('/tmp/mt/sheet.png')
