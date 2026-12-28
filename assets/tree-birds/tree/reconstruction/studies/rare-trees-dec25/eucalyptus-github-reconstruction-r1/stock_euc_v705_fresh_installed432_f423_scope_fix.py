from pathlib import Path
import ast,hashlib,sys,symtable
HERE=Path(__file__).resolve().parent;sys.dont_write_bytecode=True;sys.path.insert(0,str(HERE))
p=HERE/'verify_native_euc_v65_actual_refined_shell_stock.py';prior=HERE/'stock_euc_v704_fresh_installed432_f423_architecture_path.py'
for f,h in [(p,'22ef71b6104996f3693dbe035809749678e5ae6280bee78e031614241408c8f3'),(prior,'9d3f50181ae1e27b29454fe4e4d10ea1c4a80a38a1e3d8cdc2cbfd788a264dac')]:
 assert f.is_file()and not f.is_symlink()and hashlib.sha256(f.read_bytes()).hexdigest()==h
import verify_native_euc_v65_actual_refined_shell_stock as stock
assert Path(stock.__file__).resolve()==p.resolve()
text=p.read_text();t=ast.parse(text);fn=next(n for n in t.body if isinstance(n,ast.FunctionDef)and n.name=='date');original=ast.dump(fn,include_attributes=False)
refs=[n for n in ast.walk(fn)if isinstance(n,ast.Name)and n.id=='source'];assert sorted((n.lineno,type(n.ctx).__name__)for n in refs)==[(36,'Load'),(47,'Store'),(48,'Load')]
assert sum(isinstance(n,ast.Assert)for n in ast.walk(fn))==9 and not any(isinstance(n,ast.Name)and n.id=='host_sheet_points'for n in ast.walk(fn))
for n in refs:
 if n.lineno in (47,48):n.id='host_sheet_points'
# Exact reverse-name structural equivalence proves no altered checks, math, thresholds, or control flow.
import copy
back=copy.deepcopy(fn)
for n in ast.walk(back):
 if isinstance(n,ast.Name)and n.id=='host_sheet_points':n.id='source'
assert ast.dump(back,include_attributes=False)==original
code=compile(ast.Module(body=[fn],type_ignores=[]),str(p),'exec');exec(code,stock.__dict__);assert 'source' not in stock.date.__code__.co_varnames and 'host_sheet_points'in stock.date.__code__.co_varnames and 'source'in stock.date.__code__.co_names
args=sys.argv[sys.argv.index('--')+1:];assert len(args)==3 and args[2]=='ROOT_COORDINATED_EUC_FRESH_INSTALLED432_F423_SCOPE_FIX_ONLY';sys.argv[-1]='ROOT_COORDINATED_EUC_FRESH_INSTALLED432_F423_ARCHITECTURE_PATH_ONLY';exec(compile(prior.read_text(),str(prior),'exec'))
