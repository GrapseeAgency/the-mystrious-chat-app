from pathlib import Path
import hashlib,sys
HERE=Path(__file__).resolve().parent;sys.dont_write_bytecode=True
SRC=HERE.parent/'rainbow-eucalyptus/revision-e5/Source';architecture=SRC/'architecture.py';original=HERE/'stock_euc_v703_fresh_installed432_f423.py'
for p,want in [(architecture,'b25ceef50e7249992529267097f3f036f58fc5a11651483354bd2942e215c181'),(original,'7cf403bdb31977156d842d9f9791591fbfd6f618e5e6750d5cc40e7cb4353bdf')]:
 assert p.is_file() and not p.is_symlink() and hashlib.sha256(p.read_bytes()).hexdigest()==want
sys.path.insert(0,str(SRC));import architecture as actual;assert Path(actual.__file__).resolve()==architecture.resolve()
args=sys.argv[sys.argv.index('--')+1:];assert len(args)==3 and args[2]=='ROOT_COORDINATED_EUC_FRESH_INSTALLED432_F423_ARCHITECTURE_PATH_ONLY'
# Preserve the entire original independent stock body and its assertions; separate inner route permit is translated only after exact source/path assertions.
sys.argv[-1]='ROOT_COORDINATED_EUC_FRESH_INSTALLED432_F423_REOPEN_ONLY';exec(compile(original.read_text(),str(original),'exec'))
