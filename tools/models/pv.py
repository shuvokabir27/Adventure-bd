import moderngl,numpy as np,math
from PIL import Image
c=moderngl.create_standalone_context(backend='egl')
P=c.program(vertex_shader="#version 330\nin vec3 p;in vec3 n;in vec3 k;uniform mat4 M;out vec3 N;out vec3 K;void main(){N=n;K=k;gl_Position=M*vec4(p,1);}",fragment_shader="#version 330\nin vec3 N;in vec3 K;out vec4 o;void main(){vec3 n=normalize(N);float d=max(dot(n,normalize(vec3(.4,.5,.8))),0.);o=vec4(pow(K*(.35+.75*d),vec3(1./1.6)),1);}")
def shot(p,n,k,cen,r,yaw=0,W=700,H=700):
    f=c.framebuffer([c.texture((W,H),4)],c.depth_renderbuffer((W,H)));f.use();c.enable(moderngl.DEPTH_TEST);f.clear(.75,.82,.9,1)
    q=np.concatenate([p,n,k],1).astype('f4');cy,sy=math.cos(yaw),math.sin(yaw);M=np.array([[cy/r*H/W,0,sy/r*H/W,0],[0,1/r,0,0],[sy/r/4,0,-cy/r/4,0],[0,0,0,1]])@np.array([[1,0,0,-cen[0]],[0,1,0,-cen[1]],[0,0,1,-cen[2]],[0,0,0,1]])
    P['M'].write(M.T.astype('f4').tobytes());c.vertex_array(P,[(c.buffer(q.tobytes()),'3f 3f 3f','p','n','k')]).render()
    return Image.frombytes('RGBA',(W,H),f.read(components=4)).transpose(1).convert('RGB')
