import numpy as np
a=np.array([1.,2,2]);b=np.array([2.,0,1])
print('a.b',a@b,'cross',np.cross(a,b),'proj',(a@b)/(b@b)*b)
