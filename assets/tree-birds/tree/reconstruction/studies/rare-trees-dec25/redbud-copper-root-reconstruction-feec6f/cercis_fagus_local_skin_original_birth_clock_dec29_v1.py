"""New local material skin faces inherit the exact existing bridge face
clock. Before original branch switch, old parent closure remains exactly
active; new appended skin inactive. New face clocks not fabricated: caller
passes the original source face start/end array after material closure.
Original bridge face identities preserved under local rewire."
"""
import numpy as np
def activation(original_face_ids,original_start,original_end,rewires,new_skin_faces,known_switch):
 f=np.asarray(original_face_ids,int);s=np.asarray(original_start,float);e=np.asarray(original_end,float)
 if len(f)!=len(s) or len(f)!=len(e):raise ValueError('actual original face clock fields')
 bridge=np.asarray([r[0] for r in rewires],int);ix=np.searchsorted(f,bridge)
 if (ix>=len(f)).any() or not np.array_equal(f[ix],bridge) or not np.all(s[ix]==known_switch) or not np.all(e[ix]==e[ix[0]]):raise ValueError('actual original shared bridge switch/exit must match')
 if len(new_skin_faces)!=2*len(bridge):raise ValueError('actual two-band skin topology identity')
 return np.full(len(new_skin_faces),s[ix[0]],dtype='<f4'),np.full(len(new_skin_faces),e[ix[0]],dtype='<f4')
