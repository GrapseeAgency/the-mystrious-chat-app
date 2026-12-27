"""Static exact namespace and predicate-preservation lint for V651 date-only
correction. No import of bpy, no native call, no file changes except receipt.
"""
import argparse,ast,builtins,dis,hashlib,json,symtable,types
from pathlib import Path
def H(x):return hashlib.sha256(x).hexdigest()
def main(R,log,out):
    assert not out.exists();old=R/'verify_native_euc_v65_actual_refined_shell_stock.py';new=R/'verify_native_euc_v651_actual_refined_shell_date_stock.py';oldentry=R/'verify_fresh_replayed_native_source_v65.py';newentry=R/'verify_fresh_replayed_native_source_v651_date.py'
    S=old.read_text();T=new.read_text();assert S.count('source=P+axis*delta[:,None]')==S.count('source[I],W')==1
    assert T==S.replace('source=P+axis*delta[:,None]','source_pose=P+axis*delta[:,None]').replace('source[I],W','source_pose[I],W')
    class Canon(ast.NodeTransformer):
        def visit_Name(self,node):
            if node.id=='source_pose':node.id='source'
            return node
    assert ast.dump(ast.parse(S))==ast.dump(Canon().visit(ast.parse(T)))
    E=oldentry.read_text();F=newentry.read_text();assert F==E.replace('from verify_native_euc_v65_actual_refined_shell_stock import static as physical,date as shelldate','from verify_native_euc_v651_actual_refined_shell_date_stock import static as physical,date as shelldate').replace("choices=('lineage','physical','date')","choices=('date',)").replace('ROOT_COORDINATED_EUC_V65_INDEPENDENT_STOCK_ONLY','ROOT_COORDINATED_EUC_V651_INDEPENDENT_DATE_STOCK_ONLY')
    assert b"UnboundLocalError: cannot access local variable 'source' where it is not associated with a value" in log.read_bytes()
    def lint(path):
        s=path.read_text();tree=symtable.symtable(s,str(path),'exec');global_bindings={x.get_name()for x in tree.get_symbols()if x.is_assigned()or x.is_imported()or x.is_namespace()};global_bindings|=set(dir(builtins))|{'__name__','__file__','__package__','__spec__','__loader__','__builtins__'}
        unchecked=[];unbound_globals=[]
        def rec(c):
            for i in dis.get_instructions(c):
                if i.opname=='LOAD_FAST_CHECK':unchecked.append([c.co_name,i.argval,i.positions.lineno])
                if i.opname=='LOAD_GLOBAL'and i.argval not in global_bindings:unbound_globals.append([c.co_name,i.argval,i.positions.lineno])
            for x in c.co_consts:
                if isinstance(x,types.CodeType):rec(x)
        rec(compile(s,str(path),'exec'));return {'source':path.name,'sha256':H(path.read_bytes()),'actual_potentially_unbound_local_reads':unchecked,'actual_unresolved_global_reads':unbound_globals}
    original=lint(old);assert original['actual_potentially_unbound_local_reads']==[['date','source',36]]and not original['actual_unresolved_global_reads']
    modules=[new,newentry,R/'verify_fresh_replayed_native_v65_date_core.py',R/'verify_fresh_replayed_native_source_v61.py',R/'verify_fresh_replayed_native_source_v43.py',R/'verify_native_v611_actual_host_bound_cortex_cached.py']
    rows=[lint(x)for x in modules];assert all(not x['actual_potentially_unbound_local_reads']and not x['actual_unresolved_global_reads']for x in rows),rows
    fact={'scope':'Actual failed date423 local variable collision; exact two lexical changes to computed local coordinates, original predicate AST identical under inverse renaming; distinct date-only driver entry. CPython3.12 bytecode and namespace lint all six direct date implementation/entry/helper modules. Does not prove native runtime success.','actual_original_failed_log_sha256':H(log.read_bytes()),'actual_original_failed_symbol_read':original,'actual_renamed_source_exact_ast_equivalence':True,'actual_date_entry_only_changes_new_import_date_only_mode_and_permit':True,'actual_corrected_namespace_rows':rows}
    out.write_text(json.dumps(fact,sort_keys=True,separators=(',',':'))+'\n');print(H(out.read_bytes()))
if __name__=='__main__':
    p=argparse.ArgumentParser();[p.add_argument(k,type=Path)for k in ('R','log','out')];q=p.parse_args();main(q.R,q.log,q.out)
