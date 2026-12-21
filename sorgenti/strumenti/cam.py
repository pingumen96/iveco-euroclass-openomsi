# cam.py lx ly lz tx ty tz -> --cam for a camera at bus-local l looking at bus-local t
import sys; from math import *
import os; a=list(map(float,sys.argv[1:7])); X,Y,Z,H=map(float,os.environ.get("AT","502.4,735.7,9.0,20").split(",")); H=radians(H)
f=lambda x,y:(X+x*cos(H)+y*sin(H), Y-x*sin(H)+y*cos(H))
p,q=f(a[0],a[1]),f(a[3],a[4]); dx,dy,dz=q[0]-p[0],q[1]-p[1],a[5]-a[2]
print(f"{p[0]:.3f},{p[1]:.3f},{Z+a[2]:.3f},{degrees(atan2(dx,dy))%360:.2f},{degrees(atan2(dz,hypot(dx,dy))):.2f}")
