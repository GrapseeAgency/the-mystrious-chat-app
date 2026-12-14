from pathlib import Path
import runpy
for tool in ('petalcheck.py','pinna_readback.py','socket.py'):
 runpy.run_path(str(Path(__file__).with_name(tool)))
