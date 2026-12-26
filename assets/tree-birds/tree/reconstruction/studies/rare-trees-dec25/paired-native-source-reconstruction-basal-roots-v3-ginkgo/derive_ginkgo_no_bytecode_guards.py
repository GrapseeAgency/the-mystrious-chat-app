#!/usr/bin/env python3
"""Bind unchanged G native author/reopen supervisors to only new
entry stage with embedded bytecode disabled; preserve strict source
roster and all caps/semantics."""
import argparse,hashlib
from pathlib import Path
OLD_STAGE="a190bd0ef238646f1b26edfe518d0b7eb5213d6ea7697ba1890d491ef0a506f9"
NEW_STAGE="5097c42924ba67e92829f7cdb4a5298147c1c33821a0a88412d2310eabbbd24f"
EXPECT={"author":"7f5e32fe785f6f3abb43cd9b1e931ed2e53a617c4240affd2a6d6950423c500f","stock":"7d114a5dcdec3a047efbefe49f6793b5c9d6df7e55ce4bc4819e1c10a256bfc0"}
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def main():
 p=argparse.ArgumentParser();p.add_argument("--mode",choices=tuple(EXPECT),required=True);p.add_argument("--guard",type=Path,required=True);p.add_argument("--out",type=Path,required=True);a=p.parse_args()
 if sha(a.guard)!=EXPECT[a.mode]:raise RuntimeError("exact original G V3 guard")
 s=a.guard.read_text()
 if s.count(OLD_STAGE)!=1:raise RuntimeError("exact source stage binding")
 s=s.replace(OLD_STAGE,NEW_STAGE);compile(s,str(a.out),"exec")
 with a.out.open("x") as f:f.write(s)
 print(sha(a.out))
if __name__=="__main__":main()
