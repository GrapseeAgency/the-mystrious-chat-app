#!/usr/bin/env bash
# Work in a clean copy. Do not run in a frozen release.
set -eu
cd "$(dirname "$0")/.."
target=${TARGET:-$PWD/Wisteria-Fuyume.blend}
export OMP_NUM_THREADS=${THREADS:-2} OPENBLAS_NUM_THREADS=1
run(){ blender -t "${THREADS:-2}" -b --factory-startup --disable-autoexec "$target" --python-exit-code 1 -P "source/$1.py" -- "${@:2}"; }
prior(){
 : "${PREVIOUS:?provide the Aoba directory}"
 target="$PREVIOUS/Wisteria-Aoba.blend"
 echo "8bf00ea1ffe5670188f96399fdd74b74bb59239ec400c44d176b834b82f5b346  $target"|sha256sum -c -
 echo "55956eb8eb99ed937516dffba5947133e2c04d9d0abb2186eb175eca6b2ef618  $PREVIOUS/SHA256SUMS"|sha256sum -c -
}
batch(){
 local folder=${FRAMES:?provide an empty frames folder}
 mapfile -t shots < source/close.txt
 run close "$folder" "${shots[@]:$1:$2}"
}
case "${1:-}" in
 audit)
   (prior;run prior)
   run seatcheck
   run check
   run inside
   python3 source/lineage.py "$PREVIOUS" ;;
 baseline)
   prior
   # 36:151:8:79:Aoba-First-Winter 37:186:8:79:Aoba-First-Return 55:570:6:69:Aoba-Gold 55:624:6:69:Aoba-Bare
   for name in First-Winter First-Return Gold Bare;do
     file=Aoba-$name.png
     entry=$(grep -F "  $file" "$PREVIOUS/SHA256SUMS")
     (cd "$PREVIOUS";echo "$entry" |sha256sum -c -)
     cp "$PREVIOUS/$file" .
     echo "$entry"|sha256sum -c -
   done ;;
 youth)
   run still 34:4:8:79:Fuyume-Cutting 43:93:6:74:Fuyume-Slender 70:119:9:86:Fuyume-Socket 70:121:9:86:Fuyume-Trace 36:151:8:79:Fuyume-First-Winter 70:151:10:94:Fuyume-Sleeping 70:173:9:86:Fuyume-Waking 70:179:10:94:Fuyume-Unwrapping 71:185:9:86:Fuyume-Folded 37:186:8:79:Fuyume-First-Return 71:191:9:86:Fuyume-Young-Leaf 43:527:6:74:Fuyume-Older ;;
 older)
   run still 55:570:6:69:Fuyume-Gold 72:579:9:86:Fuyume-Attached 72:582:9:86:Fuyume-New-Scar 72:620:10:94:Fuyume-Old-Cane 55:624:6:69:Fuyume-Bare 72:672:10:94:Fuyume-Scales 73:681:9:86:Fuyume-New-Stalk ;;
 later)
   run still 64:706:8:84:Fuyume-Flowers 72:978:8:81:Fuyume-Next-Winter 72:1030:8:81:Fuyume-Second-Start 73:1044:8:81:Fuyume-Mature-Leaf ;;
 adult)
   COMPACT=1 run still 20:726:8:94:Fuyume-Adult ;;
 profile)
   : "${GROUND:?provide Anuxeve-Verge-Front.blend}"
   echo "741ae7d4d8f336740bfbd1ce8442fc59bf507e190b59c1630452d63d73ac9476  $GROUND"|sha256sum -c -
   COMPACT=1 run still 21:726:8:100:Fuyume-Profile ;;
 detail) for block in youth older later adult profile;do bash source/proofs.sh "$block";done ;;
 close) for block in nursery cane return;do bash source/proofs.sh "$block";done ;;
 nursery) batch 0 6 ;;
 cane) batch 6 6 ;;
 return)
   batch 12 4
   python3 source/encode.py "$FRAMES" close ;;
 *) echo "Choose audit, baseline, detail or close." >&2; exit 1 ;;
esac
