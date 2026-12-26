"""Exact original V24731 prior source physical assertions replayed on
current Cam V249 neutral source in distinct native scope. Original
Rhodo composable execution code only changed two species literals;
all original AST expressions, wrapper checks and exact source rows
unchanged. No full marker/completion claim.
"""
import ast,hashlib,sys
from pathlib import Path
D=Path(__file__).resolve().parent;OLD=D.parent/'floral-v24731-rhododendron-composable-stock-source/native_exact_stock_scope.py'
need=lambda x,m:(_ for _ in ()).throw(RuntimeError(m))if not x else None
need(hashlib.sha256(OLD.read_bytes()).hexdigest()=='7864f58891baf0afd90fca3a5458fa3528568e7c86c97903ec94937465789c28','exact original scope runner changed')
t=ast.parse(OLD.read_text());b=ast.dump(t,include_attributes=False)
n=[x for x in ast.walk(t)if isinstance(x,ast.Constant)and x.value in('Rhododendron-Arboreum','rhododendron-arboreum')];need(len(n)==2,'old runner species identity AST unexpected')
for x in n:x.value={'Rhododendron-Arboreum':'Camellia-Japonica','rhododendron-arboreum':'camellia-japonica'}[x.value]
need(ast.dump(t,include_attributes=False).replace("value='Camellia-Japonica'","value='Rhododendron-Arboreum'").replace("value='camellia-japonica'","value='rhododendron-arboreum'")==b,'scope runner other source changed')
# Exact same original script path preserves original pinned plan and
# original verifier source paths.
ns={'__file__':str(OLD),'__name__':'__main__'};exec(compile(ast.fix_missing_locations(t),str(OLD),'exec'),ns)
