"""Exact prior actual intended Rhodo V24731 f180 current complete fit.
Only stock receipt path literal changed to the now independently
verified exact dual-dialect composition; all optical/source assertions,
camera/current-fit algorithm, true native geometry, CPU/OIDN settings
and old contextual receipt unchanged. Root native only.
"""
import ast,hashlib,sys
from pathlib import Path
D=Path(__file__).resolve().parent;OLD=D.parent/'floral-v24731-rhododendron-future-optical-prep/render_rhododendron_v24731_true_f180_current_fit.py'
def need(x,m):
 if not x:raise RuntimeError(m)
need(hashlib.sha256(OLD.read_bytes()).hexdigest()=='6efc583fe736a31f13e44ca9c39e567fd4ce7d10aa4cba2a0c553327581316be','exact original actual intended f180 renderer source changed')
t=ast.parse(OLD.read_text());before=ast.dump(t,include_attributes=False);o='native-v24731-living-cambium-owner-clean-reopen/native-reopen-receipt.json';n='native-v24731-living-cambium-owner-clean-dual-dialect-composed-reopen/native-reopen-receipt.json'
a=[x for x in ast.walk(t)if isinstance(x,ast.Constant)and x.value==o];need(len(a)==1,'old optical exact stock path source AST differs');a[0].value=n;need(ast.dump(t,include_attributes=False).replace("value='"+n+"'","value='"+o+"'")==before,'original optical physical/camera/quality checks changed')
ns={'__file__':str(OLD),'__name__':'__main__'};exec(compile(ast.fix_missing_locations(t),str(OLD),'exec'),ns)
