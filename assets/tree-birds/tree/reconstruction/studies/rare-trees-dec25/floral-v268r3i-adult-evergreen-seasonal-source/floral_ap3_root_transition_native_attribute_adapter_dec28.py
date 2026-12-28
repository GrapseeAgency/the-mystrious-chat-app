"""Source-only adapter for compact AP3 grade transition. The compact author
must independently establish candidate geometry/receipt first. Extend old
point-domain fields solely by interpolation of true original source IDs;
do not mutate source Skin, graph, material, actual organ pose, or clocks.
"""
def extend_numeric(values,candidate):
 out=list(values)
 for i,j,t in candidate.new_point_sources:
  out.append((1-t)*values[i]+t*values[j])
 return out

def extend_vector(values,candidate):
 out=list(values)
 for i,j,t in candidate.new_point_sources:
  out.append(tuple((1-t)*x+t*y for x,y in zip(values[i],values[j])))
 return out

def extend_axis_id(values,candidate):
 out=list(values)
 for i,j,_ in candidate.new_point_sources:
  assert values[i]==values[j]
  out.append(values[i])
 return out

def build_extended_fields(skin,candidate,float_fields,vector_fields):
 n=len(skin.descriptors)
 assert n<len(candidate.points)
 axis=[i for i,_,_ in skin.descriptors]
 for v in list(float_fields.values())+list(vector_fields.values()):
  assert len(v)==n
 result={'source_axis_id':extend_axis_id(axis,candidate)}
 # Build separately typed native fields; old entries remain identical.
 for name,values in float_fields.items():
  result[name]=extend_numeric(values,candidate)
  assert result[name][:n]==list(values)
 for name,values in vector_fields.items():
  result[name]=extend_vector(values,candidate)
  assert result[name][:n]==list(values)
 assert all(len(v)==len(candidate.points)for v in result.values())
 return result
