"""Lexically resolve ordinary source function calls and dictionary-context
material helper calls across all AP engine modules. Check actual Python
call arity without Blender or shape dates; report any unexpanded dynamic
star call independently. Loop-literal starred rows resolved exactly."""
import argparse,ast,inspect,json,pathlib,hashlib
p=argparse.ArgumentParser();p.add_argument('engine',type=pathlib.Path);p.add_argument('output',type=pathlib.Path);a=p.parse_args()
def h(p):return hashlib.sha256(p.read_bytes()).hexdigest()
trees={q.stem:ast.parse(q.read_text(),filename=str(q))for q in sorted(a.engine.glob('*.py'))}
class Scope:
 def __init__(self,parent,module,owner):self.parent=parent;self.module=module;self.owner=owner;self.defs={};self.imports={};self.assignments={};self.loops={};self.children={}
 def lookup(self,k,field):
  s=self
  while s:
   q=getattr(s,field)
   if k in q:return q[k]
   s=s.parent
def flatten(body):
 for n in body:
  yield n
  if isinstance(n,(ast.FunctionDef,ast.AsyncFunctionDef,ast.ClassDef,ast.Lambda)):continue
  for field,v in ast.iter_fields(n):
   if isinstance(v,list)and v and all(isinstance(q,ast.stmt)for q in v):yield from flatten(v)
def collect(scope,body):
 for n in flatten(body):
  if isinstance(n,(ast.FunctionDef,ast.AsyncFunctionDef)):
   scope.defs[n.name]=n;child=Scope(scope,scope.module,n.name);scope.children[id(n)]=child;collect(child,n.body)
  elif isinstance(n,ast.ImportFrom)and n.module in trees:
   for k in n.names:scope.imports[k.asname or k.name]=(n.module,k.name)
  elif isinstance(n,ast.Assign)and isinstance(n.value,ast.Call)and isinstance(n.value.func,ast.Name):
   for k in n.targets:
    if isinstance(k,ast.Name):scope.assignments[k.id]=n.value.func.id
  elif isinstance(n,ast.For)and isinstance(n.target,ast.Name)and isinstance(n.iter,(ast.Tuple,ast.List)):
   scope.loops[n.target.id]=list(n.iter.elts)
roots={m:Scope(None,m,'<module>')for m in trees}
for m,t in trees.items():collect(roots[m],t.body)
scopes_by_def={}
def map_scopes(s):
 for fn in s.defs.values():
  ch=s.children[id(fn)];scopes_by_def[id(fn)]=ch;map_scopes(ch)
for s in roots.values():map_scopes(s)
def signature(fn):
 ar=fn.args;params=[];pos=ar.posonlyargs+ar.args;defaults=[inspect._empty]*(len(pos)-len(ar.defaults))+[None]*len(ar.defaults)
 for i,(x,d)in enumerate(zip(pos,defaults)):params.append(inspect.Parameter(x.arg,inspect.Parameter.POSITIONAL_ONLY if i<len(ar.posonlyargs)else inspect.Parameter.POSITIONAL_OR_KEYWORD,default=d))
 if ar.vararg:params.append(inspect.Parameter(ar.vararg.arg,inspect.Parameter.VAR_POSITIONAL))
 for x,d in zip(ar.kwonlyargs,ar.kw_defaults):params.append(inspect.Parameter(x.arg,inspect.Parameter.KEYWORD_ONLY,default=inspect._empty if d is None else None))
 if ar.kwarg:params.append(inspect.Parameter(ar.kwarg.arg,inspect.Parameter.VAR_KEYWORD))
 return inspect.Signature(params)
def resolve(scope,f):
 if isinstance(f,ast.Name):
  fn=scope.lookup(f.id,'defs')
  if fn:return fn,'ordinary'
  i=scope.lookup(f.id,'imports')
  if i and i[1]in roots[i[0]].defs:return roots[i[0]].defs[i[1]],'imported'
 if isinstance(f,ast.Subscript)and isinstance(f.value,ast.Name)and isinstance(f.slice,ast.Constant)and isinstance(f.slice.value,str):
  ctx=scope.lookup(f.value.id,'assignments')
  if ctx:
   fn=scope.lookup(ctx,'defs')
   if fn:
    helper=scopes_by_def[id(fn)].defs.get(f.slice.value)
    if helper:return helper,'context'
 return None,None
rows=[];bad=[];unexpanded=[]
material_modules={m for m in trees if 'surface'in m or 'contact'in m or 'floor'in m or m in('bark_refinement','leafy_shoot_transition','author')}
class Visitor(ast.NodeVisitor):
 def __init__(self,s):self.s=s
 def visit_FunctionDef(self,n):
  p=self.s;self.s=p.children[id(n)]
  for q in n.body:self.visit(q)
  self.s=p
 visit_AsyncFunctionDef=visit_FunctionDef
 def visit_ClassDef(self,n):pass
 def visit_Call(self,n):
  fn,kind=resolve(self.s,n.func)
  if fn:
   sig=signature(fn);pos=[];kw={};expand=True;variants=[[]]
   for x in n.args:
    if isinstance(x,ast.Starred):
     if isinstance(x.value,(ast.Tuple,ast.List)):variants=[v+[None]*len(x.value.elts)for v in variants]
     elif isinstance(x.value,ast.Name):
      seq=self.s.lookup(x.value.id,'loops')
      if seq and all(isinstance(z,(ast.Tuple,ast.List))for z in seq):variants=[v+[None]*len(z.elts)for v in variants for z in seq]
      else:expand=False
     else:expand=False
    else:variants=[v+[None]for v in variants]
   for k in n.keywords:
    if k.arg is None:expand=False
    else:kw[k.arg]=None
   rec={'module':self.s.module+'.py','scope':self.s.owner,'line':n.lineno,'call':ast.unparse(n.func),'resolved':fn.name,'kind':kind,'material_related':self.s.module in material_modules}
   if expand:
    for v in variants:
     try:sig.bind(*v,**kw)
     except TypeError as err:bad.append(dict(rec,error=str(err),given_positional=len(v),required_signature=str(sig)))
    rows.append(dict(rec,signature=str(sig),validated_argument_shapes=len(variants)))
   else:unexpanded.append(dict(rec,signature=str(sig)))
  self.generic_visit(n)
for m,t in trees.items():Visitor(roots[m]).visit(t)
# Any nested material helper dictionary/direct calls with dynamic stars must
# be explicitly resolved; other ordinary dynamically forwarded calls listed.
r={'source_only':True,'engine_modules':len(trees),'resolved_ordinary_calls':len(rows),'material_related_resolved_calls':sum(x['material_related']for x in rows),'context_helper_calls':sum(x['kind']=='context'for x in rows),'actual_arity_failures':bad,'unexpanded_dynamic_star_calls':unexpanded,'source_sha256':{q.name:h(q)for q in sorted(a.engine.glob('*.py'))}}
a.output.write_text(json.dumps(r,indent=2,sort_keys=True)+'\n')
print('resolved',len(rows),'material',r['material_related_resolved_calls'],'context',r['context_helper_calls'],'bad',len(bad),'dynamic',len(unexpanded))
for q in bad:print(q)
for q in unexpanded:
 if q['material_related']:print('DYNAMIC_MATERIAL',q)
