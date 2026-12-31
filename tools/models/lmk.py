# 468 points of a face in a picture; the model file is small and runs here
import numpy as np,cv2,math
from ai_edge_litert.interpreter import Interpreter
_I=Interpreter('/home/claude/kk/mp/face_landmark.tflite');_I.allocate_tensors();_in=_I.get_input_details()[0];_out=_I.get_output_details()
def once(im,c,s,a):
    n=_in['shape'][1];R=np.array([[math.cos(a),-math.sin(a)],[math.sin(a),math.cos(a)]])*s/n;M=np.c_[R,np.array(c)-R@[n/2,n/2]]
    q=cv2.warpAffine(im,M,(n,n),flags=cv2.INTER_AREA|cv2.WARP_INVERSE_MAP,borderMode=cv2.BORDER_REPLICATE).astype('f4')/255
    _I.set_tensor(_in['index'],q[None]);_I.invoke();P=None;sc=0
    for o in _out:
        t=_I.get_tensor(o['index']).ravel()
        if t.size==1404:P=t.reshape(468,3)
        elif t.size==1:sc=float(t[0])
    return np.c_[P[:,:2]@R.T+M[:,2],P[:,2]*s/n],sc
def find(im,c,s,a=0.,it=6):
    acc=[]
    for k in range(it):
        P,sc=once(im,c,s,a);d=P[263,:2]-P[33,:2];a=math.atan2(d[1],d[0]);R=np.array([[math.cos(a),math.sin(a)],[-math.sin(a),math.cos(a)]]);q=P[:,:2]@R.T;lo,hi=q.min(0),q.max(0);c=R.T@((lo+hi)/2);s=1.5*max(hi-lo)
    for ds in(.92,1.,1.08):   # a few crops, averaged
        for dx in(-.02,.02):P,sc=once(im,c+np.array([dx,dx])*s,s*ds,a);acc.append(P)
    return np.median(acc,0),sc
