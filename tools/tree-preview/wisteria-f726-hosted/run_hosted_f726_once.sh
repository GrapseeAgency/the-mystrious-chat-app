#!/usr/bin/env bash
set -euo pipefail
umask 077
[[ "$GITHUB_EVENT_NAME" == workflow_dispatch && "$GITHUB_REF" == refs/heads/main && "$GITHUB_RUN_ATTEMPT" == 1 ]]
[[ "$CONFIRM_F726_ONLY" == true && "$RUN_F726_APPROVAL_REF" =~ ^f726-[A-Za-z0-9_-]{6,64}$ && "$(uname -m)" == x86_64 ]]
kit=$(cd -- "$(dirname -- "$0")" && pwd)
cd "$kit"
[[ "$RUN_F726_PERMIT_EXPIRY" =~ ^[0-9]{10}$ && "$RUN_F726_EXPECTED_SHA" =~ ^[0-9a-f]{64}$ ]]
(( RUN_F726_PERMIT_EXPIRY > $(date +%s) ))
sha256sum -c source-code.SHA256SUMS
[[ -d "$RUNNER_TEMP" && ! -L "$RUNNER_TEMP" ]]
temp=$(mktemp -d "$RUNNER_TEMP/wisteria-f726.XXXXXXXX")
fs="$temp/rootfs"
mounted=false
cleanup() { if $mounted; then sudo umount "$fs/proc"; fi; }
trap cleanup EXIT
sudo apt-get update -qq
sudo apt-get install -y --no-install-recommends debootstrap debian-archive-keyring zstd
sudo debootstrap --variant=minbase --arch=amd64 --force-check-gpg \
  --keyring=/usr/share/keyrings/debian-archive-keyring.gpg \
  --include=ca-certificates,python3,libseccomp2 trixie "$fs" https://deb.debian.org/debian
sudo mkdir -m 0755 -p "$fs/proc"
sudo mount -t proc -o ro,nosuid,nodev,noexec proc "$fs/proc"
mounted=true
sudo mkdir -m 0755 "$fs/work"
sudo install -m 0444 capability_only.py "$fs/work/capability_only.py"
# This exact execution context must pass again before any project asset intake.
sudo env -i PATH=/usr/sbin:/usr/bin:/bin LANG=C.UTF-8 \
 chroot --userspec=65534:65534 --groups=65534 "$fs" /usr/bin/python3 -B /work/capability_only.py
fetch_deb() {
 local name="$1" size="$2" pin="$3" d="$temp/$1"
 curl --disable --fail --silent --show-error --max-time 120 --max-filesize "$size" --proto '=https' \
   "https://deb.debian.org/debian/pool/main/b/blender/$name" > "$d"
 [[ "$(stat -c %s "$d")" == "$size" ]]
 printf '%s  %s\n' "$pin" "$d" | sha256sum -c -
 sudo install -m 0444 "$d" "$fs/var/tmp/$name"
}
fetch_deb 'blender_4.3.2+dfsg-2_amd64.deb' 25893972 72059c2362953cedf7cce468cfc48b87338358731400cd71fd3d688be119daab
fetch_deb 'blender-data_4.3.2+dfsg-2_all.deb' 33711152 ab95b1d6f75a7e9e38d251e8720c13a5d45be264ca90d0dfb4658374f6a5d137
sudo env -i PATH=/usr/sbin:/usr/bin:/bin LANG=C.UTF-8 chroot "$fs" /usr/bin/apt-get update -qq
sudo env -i PATH=/usr/sbin:/usr/bin:/bin LANG=C.UTF-8 DEBIAN_FRONTEND=noninteractive chroot "$fs" \
 /usr/bin/apt-get install -y --no-install-recommends \
 /var/tmp/blender_4.3.2+dfsg-2_amd64.deb /var/tmp/blender-data_4.3.2+dfsg-2_all.deb
printf '%s  %s\n' 0dfe9af0f3e67643ecf15327fa5e14e7315f61d1a81afdcafe76a71b1918e2b4 "$fs/usr/bin/blender" | sha256sum -c -
[[ "$(stat -c %s "$fs/usr/bin/blender")" == 94967000 ]]
closure=$(sudo env -i PATH=/usr/sbin:/usr/bin:/bin LANG=C.UTF-8 chroot --userspec=65534:65534 --groups=65534 "$fs" /usr/bin/ldd /usr/bin/blender)
if grep -qi 'not found' <<<"$closure"; then echo 'Signed native dependency unavailable'; exit 17; fi
[[ -n "$closure" ]]
sudo chown 65534:65534 "$fs/work"
stage="$temp/input"
mkdir "$stage"
cp -r -- derive_original_identity_seeds.py f726-fixed-original-camera.json recovery v2-admission v2-stream "$stage/"
python3 -B stage_inputs.py "$stage"
sudo cp -r -- "$stage" "$fs/work/kit"
sudo chown -R 0:0 "$fs/work/kit"
sudo find "$fs/work/kit" -type d -exec chmod 0555 {} +
sudo find "$fs/work/kit" -type f -exec chmod 0444 {} +
python3 -B "$kit/make_fixed_permit.py" "$temp/permit.json" "$RUN_F726_APPROVAL_REF" "$RUN_F726_PERMIT_EXPIRY"
permit_sha=$(sha256sum "$temp/permit.json" | cut -d' ' -f1)
[[ "$permit_sha" == "$RUN_F726_EXPECTED_SHA" ]]
sudo install -m 0444 "$temp/permit.json" "$fs/work/kit/f726-run-permit.json"
[[ ! -e "$fs/work/f726-single" ]]
sudo env -i PATH=/usr/sbin:/usr/bin:/bin LANG=C.UTF-8 \
 chroot --userspec=65534:65534 --groups=65534 "$fs" /usr/bin/python3 -B \
 /work/kit/v2-stream/supervise_f726_diagnostic_draft.py --permit /work/kit/f726-run-permit.json \
 --independently-approved-permit-sha256 "$RUN_F726_EXPECTED_SHA"
out="$fs/work/f726-single/Wisteria-R10-f726-exact-source.zip"
sudo test -f "$out"; sudo test ! -L "$out"; sudo test ! -e "$out.partial"
mkdir -m 0700 -- "$RUNNER_TEMP/wisteria-f726-audited"
dest="$RUNNER_TEMP/wisteria-f726-audited"
sudo install -m 0600 -o "$(id -u)" -g "$(id -g)" -- "$out" "$dest/Wisteria-R10-f726-exact-source.zip"
python3 -B "$kit/write_artifact_receipt.py" "$dest"
