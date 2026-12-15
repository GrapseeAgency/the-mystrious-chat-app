#!/usr/bin/env bash
# Work in a clean copy. Do not run in a frozen release.
set -eu
cd "$(dirname "$0")/.."
target=${TARGET:-$PWD/Wisteria-Sprig.blend}
export OMP_NUM_THREADS=${THREADS:-2} OPENBLAS_NUM_THREADS=1
run(){ blender -t "${THREADS:-2}" -b --factory-startup --disable-autoexec "$target" --python-exit-code 1 -P "source/$1.py" -- "${@:2}"; }
prior(){
 : "${PREVIOUS:?provide the Fuyume directory}"
 target="$PREVIOUS/Wisteria-Fuyume.blend"
 echo "7ce6864f5b43df63ab98b27af185ed943d72055659dfb7540cc933a0cf67aed8  $target"|sha256sum -c -
 echo "dab75fdb6fe662e2bd894b4c9042a04761f88fea43e1991c9db548def75c7210  $PREVIOUS/SHA256SUMS"|sha256sum -c -
}
prior_receipts(){
 (prior; cd "$PREVIOUS"; for name in fuyume-identity.json fuyume-seats.json;do
   grep -F "  $name" SHA256SUMS |sha256sum -c -
 done)
 cp "$PREVIOUS/fuyume-identity.json" "$PREVIOUS/fuyume-seats.json" .
}
batch(){
 local folder=${FRAMES:?provide an empty frames folder}
 mapfile -t shots < source/close.txt
 run close "$folder" "${shots[@]:$1:$2}"
}
case "${1:-}" in
 audit)
   prior_receipts
   run bristles
   run seatcheck
   run check
   run inside
   python3 source/lineage.py "$PREVIOUS" ;;
 baseline)
   prior
   # 70:151:10:94:Fuyume-Sleeping 70:179:10:94:Fuyume-Unwrapping 71:185:9:86:Fuyume-Folded 71:191:9:86:Fuyume-Young-Leaf
   # 72:582:9:86:Fuyume-New-Scar 72:620:10:94:Fuyume-Old-Cane 72:672:10:94:Fuyume-Scales 73:681:9:86:Fuyume-New-Stalk
   for name in Sleeping Unwrapping Folded Young-Leaf New-Scar Old-Cane Scales New-Stalk;do
     file=Fuyume-$name.png
     entry=$(grep -F "  $file" "$PREVIOUS/SHA256SUMS")
     (cd "$PREVIOUS";echo "$entry" |sha256sum -c -)
     cp "$PREVIOUS/$file" .
     echo "$entry"|sha256sum -c -
   done ;;
 youth)
   run still 34:4:8:79:Sprig-Cutting 43:93:6:74:Sprig-Slender 70:119:9:86:Sprig-Socket 70:121:9:86:Sprig-Trace 36:151:8:79:Sprig-First-Winter 70:151:10:94:Sprig-Sleeping 70:173:9:86:Sprig-Waking 70:179:10:94:Sprig-Unwrapping 71:185:9:86:Sprig-Folded 37:186:8:79:Sprig-First-Return 71:191:9:86:Sprig-Young-Leaf 74:188:12:99:Sprig-Down 74:194:10:91:Sprig-Thinning 74:201:10:91:Sprig-Clear 43:527:6:74:Sprig-Older ;;
 older)
   run still 55:570:6:69:Sprig-Gold 72:579:9:86:Sprig-Attached 72:582:9:86:Sprig-New-Scar 72:620:10:94:Sprig-Old-Cane 55:624:6:69:Sprig-Bare ;;
 spring)
   run still 75:691:11:93:Sprig-Young-Silver 75:700:10:88:Sprig-Margins 72:672:10:94:Sprig-Scales 73:681:9:86:Sprig-New-Stalk ;;
 later)
   run still 64:706:8:84:Sprig-Flowers 72:978:8:81:Sprig-Next-Winter 72:1030:8:81:Sprig-Second-Start 73:1044:8:81:Sprig-Mature-Leaf 75:1050:10:88:Sprig-Return ;;
 adult)
   COMPACT=1 run still 20:726:8:94:Sprig-Adult ;;
 profile)
   : "${GROUND:?provide Anuxeve-Verge-Front.blend}"
   echo "741ae7d4d8f336740bfbd1ce8442fc59bf507e190b59c1630452d63d73ac9476  $GROUND"|sha256sum -c -
   COMPACT=1 run still 21:726:8:100:Sprig-Profile ;;
 detail) for block in youth older spring later adult profile;do bash source/proofs.sh "$block";done ;;
 close) for block in nursery cane return;do bash source/proofs.sh "$block";done ;;
 nursery) batch 0 7 ;;
 cane) batch 7 7 ;;
 return)
   batch 14 5
   python3 source/encode.py "$FRAMES" close ;;
 *) echo "Choose audit, baseline, detail or close." >&2; exit 1 ;;
esac
