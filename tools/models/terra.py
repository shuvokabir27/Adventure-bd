# the land of the wide Kuakata: town, marine drive, rivers, hills, islands and bridge decks. The same formulas stand in kuakata.js (ter, deck).
import numpy as np
S=lambda t:(lambda u:u*u*(3-2*u))(np.clip(t,0,1))
NOW=False   # True: the shore as it is today, no promenade
def base(x,z):
    st=np.clip(4-.42*np.floor((z+78)/2),1.5,4);a=np.where(z<-78,4.,np.where(z<-66,st,np.where(z<0,-z*1.6/66,-z*.034)));b=np.interp(z,[-9000,-95,-66,0,60,300,9000],[4,4,1.6,0,-2,-6,-6]);return b if NOW else np.where(np.abs(x)<=640,a,b)
HILL=[(3300,-250,11,48),(3370,-405,17,58),(3452,-212,6,36),(3500,-462,14,52),(3608,-225,10,42),(3640,-425,18,60),(3745,-330,15,54),(3760,-212,8,36),(3295,-470,10,48),(3405,-318,8,38)]
ISL=[(900,1450,300,130,.05,1.5),(2900,175,135,78,.07,2.6)]   # Char Bijoy, Bashudha
def ter(x,z):
    x=np.asarray(x,float);z=np.asarray(z,float);h=base(x,z);sw=S((x-3230)/60)*(1-S((x-3780)/60))*(1-S((z+185)/40))*S((z+540)/60)
    h=h+sw*sum(a*np.exp(-((x-u)**2+(z-v)**2)/(r*r)) for u,v,a,r in HILL);t=S((np.hypot((x-3520)/75,(z+330)/42)-.75)/.4);h=1.8+(h-1.8)*t
    for d,w in((np.where(x>-2850,np.abs(z+1810-22*np.sin(x/260)*S((np.abs(x)-300)/400)),1e9),58),(np.abs(x+2850),105),(np.where(z<-430,np.hypot(x-2610-14*np.sin(z/90)*S((-z-130)/70),z+430),np.abs(x-2610-14*np.sin(z/90)*S((-z-130)/70))),13)):
        b=np.minimum(h,-1.3);h=b+(h-b)*S((d-w)/9)
    for cx,cz,rx,rz,k,top in ISL:
        u,v=(x-cx)/rx,(z-cz)/rz;a=np.arctan2(v,u);d=np.hypot(u,v)/(1+.07*np.sin(3*a+1)+.05*np.sin(5*a+2));q=np.minimum(top,(1-d)*rz*k)+.30*np.sin(x*.05)*np.sin(z*.07)*S((.85-d)/.3);h=np.maximum(h,q)
    return h
def deck(x,z):
    x=np.asarray(x,float);z=np.asarray(z,float);o=np.full(np.broadcast(x,z).shape,-99.)
    o=np.where((np.abs(x)<=5.42)&(z>=-1930)&(z<=-1690),4+5*np.minimum(S((z+1930)/60),S((-1690-z)/60)),o)
    o=np.where((np.abs(x-2610)<=28)&(np.abs(z+118)<=9.5),4+1.1*S((28-np.abs(x-2610))/16),o)
    return np.where((np.abs(x-2900)<=1.7)&(z>=-62)&(z<=118),1.4+1.1*np.minimum(S((z+62)/12),S((118-z)/12)),o)
hgt=lambda x,z:np.maximum(ter(x,z),deck(x,z))
