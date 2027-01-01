import numpy as np
def smoothstep(t):
    t=np.clip(t,0.0,1.0); return t*t*(3-2*t)
def fit_quad(x,z):
    x=np.asarray(x,float); z=np.asarray(z,float); return tuple(np.polyfit(x,z,2).tolist())
def curvature_quad(a,b,x):
    x=np.asarray(x,float); dz=2*a*x+b; ddz=np.full_like(x,2*a); return -ddz/(1+dz*dz)**1.5
def normalized_reference(u,v,u0,v0,W,H):
    u=np.asarray(u,float);v=np.asarray(v,float); return (u-u0)/W,(v-v0)/H
def u_curve_delta(co,a_ref,b_ref,c_ref,eta=.45,sigma_x=.027,sigma_z=.018,sigma_y=.025,z_center=1.055,z_cur=None,max_step=.010,x0=0.0,y_front=None):
    co=np.asarray(co,float);x=co[:,0];y=co[:,1];z=co[:,2];z_ref=a_ref*x*x+b_ref*x+c_ref
    if z_cur is None: z_cur=z_ref
    roi=(np.abs(x)<=.030)&(z>=1.02)&(z<=1.10)&(y<-.02)
    G=np.exp(-.5*((x-x0)/sigma_x)**2-.5*((z-z_cur)/sigma_z)**2-.5*((y-(y_front if y_front is not None else y.mean()))/sigma_y)**2)
    dz=np.clip(-eta*(z-z_ref)*G*roi,-max_step,max_step);out=np.zeros_like(co);out[:,2]=dz;return out
def convergence(z_cur,z_ref,x,a,b,tol=.001,tol_k=.05):
    e=np.max(np.abs(np.asarray(z_cur)-np.asarray(z_ref))); kc=curvature_quad(a,b,x); return bool(e<=tol and np.all(kc>0)),float(e),float(np.max(np.abs(kc)))
