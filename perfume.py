from kit import *
from scipy.ndimage import gaussian_filter
from skimage.measure import marching_cubes
s=reset(9)
gold=mat('gold',(1,.68,.32),.16,1);glass=mat('glass',(1,.985,.96),0,0,1,1.47)
juice=mat('juice',(1,.62,.24),0,0,1,1.33);splash=mat('splash',(1,.80,.50),0,0,1,1.33)
floor=mat('floor',(.012,.008,.007),.07,0,bump=(1.6,.12));drop=mat('drop',(1,.97,.93),0,0,1,1.33)
box((40,40,.1),(0,0,-.05),floor,0)
# bottle
box((1.5,.72,1.95),(0,0,1.0),glass,.13,6)
box((1.24,.46,1.18),(0,0,.80),juice,.07,5)
cyl(.27,.10,(0,0,2.02),gold,.02);cyl(.2,.14,(0,0,2.1),gold,.01)
cap=cyl(.36,.62,(0,0,2.47),gold,.05,96)
for i in range(48):
    a=i/48*math.tau;cyl(.011,.46,(.362*math.cos(a),.362*math.sin(a),2.47),gold,0,8)
cyl(.012,1.55,(.1,.02,1.2),mat('tube',(1,1,1),.1,0,.9),0,12)
box((.50,.012,.62),(0,-.366,.92),gold,.004,2)
box((.44,.016,.56),(0,-.368,.92),mat('plate',(.02,.012,.01),.25,0,coat=1),.003,2)
bpy.ops.mesh.primitive_cone_add(vertices=4,radius1=.14,depth=.02,location=(0,-.38,.92),rotation=(math.pi/2,0,0));fin(bpy.context.object,gold,False)
random.seed(4)
for i in range(110): # beads of water on the glass
    r=random.choice([.012,.016,.022,.03]);x=random.uniform(-.6,.6);z=random.uniform(.2,1.8)
    if abs(x)<.28 and .55<z<1.28:continue
    bpy.ops.mesh.primitive_uv_sphere_add(segments=16,ring_count=8,radius=r,location=(x,-.36,z));o=bpy.context.object;o.scale=(1,.45,1.15);fin(o,drop)
# glow behind
bg=bpy.data.materials.new('bg');bg.use_nodes=True;t=bg.node_tree;t.nodes.clear()
g=t.nodes.new('ShaderNodeTexGradient');g.gradient_type='SPHERICAL';tc=t.nodes.new('ShaderNodeTexCoord');mp=t.nodes.new('ShaderNodeMapping');mp.inputs['Scale'].default_value=(.17,.15,1)
r=t.nodes.new('ShaderNodeValToRGB');r.color_ramp.elements[0].color=(.004,.001,.002,1);r.color_ramp.elements[1].color=(.8,.27,.07,1);r.color_ramp.interpolation='EASE';e=r.color_ramp.elements.new(.45);e.color=(.10,.012,.012,1)
em=t.nodes.new('ShaderNodeEmission');ou=t.nodes.new('ShaderNodeOutputMaterial')
for a,b in((tc.outputs['Object'],mp.inputs[0]),(mp.outputs[0],g.inputs[0]),(g.outputs[0],r.inputs[0]),(r.outputs[0],em.inputs[0]),(em.outputs[0],ou.inputs[0])):t.links.new(a,b)
bpy.ops.mesh.primitive_plane_add(size=16);back=fin(bpy.context.object,bg,False)
L1=area((-3.2,-.8,2.2),(0,0,1.2),(.7,4),330,(1,.86,.7));L2=area((3.2,-.3,2),(0,0,1.2),(.5,4),300,(1,.9,.8))
area((0,.5,5.5),(0,0,1),(3,1.2),260,(1,.8,.55));sweep=area((0,-4,3.5),(0,0,1.3),(.35,3),110)
# splash: numpy particle simulation turned into a liquid surface
CELL=.026;LO=np.array([-2.7,-2.7,-.05]);DIM=(208,208,170)
def surface(p):
    ix=((p-LO)/CELL).astype(int);ok=((ix>1)&(ix<np.array(DIM)-2)).all(1);ix=ix[ok]
    d=np.bincount(np.ravel_multi_index(ix.T,DIM),minlength=np.prod(DIM)).reshape(DIM).astype('f')
    d=gaussian_filter(np.minimum(d,9),1.1)
    if d.max()<.5:mesh('splash',[],[],splash);return
    v,f,_,_=marching_cubes(d,.5);mesh('splash',v*CELL+LO,f[:,::-1],splash)
R=np.random.default_rng(3);N=150000
an=R.uniform(0,math.tau,N);wob=lambda a,k:sum(np.sin(a*n+ph*k)/m for n,ph,m in((3,1.1,1),(5,2.7,1.2),(9,.6,1.5),(17,4.1,2),(29,2.2,2.6)))
u=R.uniform(0,1,N)**.75;st=1+.17*wob(an,1)
vz=(.5+3.9*u)*np.clip(st,.45,1.6);vr=(.95-.35*u)*(1+.1*wob(an,2.3))
va=.35*wob(an,3.1)*.4;jit=R.normal(0,.012,(N,3))*(.6+u[:,None]*1.8)
front=.5+.5*np.sin(-an);vz*=1-.52*front**2;vr*=1+.45*front**2 # lower towards the camera so the bottle stays visible
ND=340;da=R.uniform(0,math.tau,ND);dv=R.uniform(1.6,5.6,ND);dr=R.uniform(.5,1.7,ND);ds=.016+.045*R.power(.45,ND)
ball=R.normal(0,1,(ND,70,3));ball/=np.linalg.norm(ball,axis=2,keepdims=True);ball*=R.uniform(0,1,(ND,70,1))**.33
def drops(T):
    r=.95+dr*T;c=np.stack([r*np.cos(da+.2*T),r*np.sin(da+.2*T)*.95,dv*T-2.45*T*T],1);return(c[:,None]+ball*ds[:,None,None]*np.array([.85,.85,1.25])).reshape(-1,3)
PA=R.uniform(0,math.tau,18000);PU=R.uniform(0,1,18000)
def crown(T):
    d=T*(1-.06*T);r=.98+vr*d+.03;a=an+va*T*.5+.25*T
    p=np.stack([r*np.cos(a)*1.12,r*np.sin(a)*.92,vz*T-2.45*T*T],1)+jit*(.25+T)
    pool=PA;pr=.85+PU*(.25+.9*T);
    q=np.stack([pr*np.cos(pool)*1.12,pr*np.sin(pool)*.92,.012+.05*np.sin(pr*9-T*9)**2],1);return np.concatenate([p,q,drops(T)])
M=110000;hu=R.uniform(0,1,M);hw=R.uniform(-1,1,M);hj=R.normal(0,1,(M,3))
def ribbon(T):
    head=T;x=hu*head;ang=x*math.tau*1.9-1.2+T*.8;z=.15+2.75*x+.12*np.sin(x*17+T*3)
    w=.15*(.55+.45*np.sin(x*9+1))*(1-.8*hu**6)*np.sin(np.clip(x*7,0,1.57));r=1.16+.14*np.sin(x*11+T*2)+.10*hw*np.sin(x*8)
    fr=.010+.10*np.clip(np.sin(x*23+hw*2)-.82,0,1)*3
    p=np.stack([r*np.cos(ang),r*np.sin(ang)*.95,z+hw*w*(1+.25*np.sin(x*31))],1)+hj*fr[:,None]
    hd=(da/math.tau)*head*1.02;a2=hd*math.tau*1.9-1.2+T*.8;r2=1.2+.32*(dr-1.1)*(.5+T);c=np.stack([r2*np.cos(a2),r2*np.sin(a2)*.95,.15+2.75*hd+.28*(dv-3.6)/2],1)
    return np.concatenate([p,(c[:,None]+ball*ds[:,None,None]*.9).reshape(-1,3)])
cam=camera();DUR=[3.0,3.5,3.5,5.0,4.0];ST=np.cumsum([0]+DUR);TOTAL=int(ST[-1]*FPS)
def orbit(a,d,z):return(d*math.sin(a),-d*math.cos(a),z)
def frame(f):
    t=f/FPS;k=min(4,int(np.searchsorted(ST,t,side='right')-1));x=(t-ST[k])/DUR[k];sweep.location.x=-3+6*ease(x)
    if k==0:surface(crown(.24+.50*x**.8));aim(cam,orbit(-.35+.35*x,7.0-.7*x,1.0),(0,0,1.45),36,2.8,(0,-.4,1.2))
    elif k==1:surface(np.zeros((1,3))-9);aim(cam,orbit(.75-.5*ease(x),3.0,2.75-.35*x),(0,0,2.05),62,1.6,(0,-.36,2.2))
    elif k==2:surface(np.zeros((1,3))-9);aim(cam,mix((-.75,-2.5,.55),(.45,-2.3,1.35),ease(x)),mix((-.15,0,.8),(.1,0,1.05),ease(x)),50,1.4,(0,-.37,.9))
    elif k==3:surface(ribbon(.12+.88*ease(x*1.05)));aim(cam,orbit(.5-.9*x,6.6-.5*x,1.7+.5*x),(0,0,1.5),36,2.8,(0,-.4,1.2))
    else:surface(crown(.10+.72*x));aim(cam,orbit(.12-.12*x,5.9+1.5*ease(x),.55+.5*x),(0,0,1.45),36,4,(0,-.4,1.2))
    d=Vector((-cam.location.x,-cam.location.y,0)).normalized();back.location=(d.x*5.5,d.y*5.5,1.7);back.rotation_euler=(math.pi/2,0,math.atan2(-d.x,d.y))
run(frame,TOTAL,'perfume')
