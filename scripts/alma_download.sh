#!/bin/bash
# Download ALMA 2018.A.00023.S (MOUS uid://A001/X13b3/X1f) files, anonymous, resumable.
# Usage: alma_download.sh <data/alma dir>
set -u
D="$1"; B=https://almascience.eso.org/dataPortal
LOG="$D/download.log"
mkdir -p "$D/products_tar" "$D/raw" "$D/meta"
get() { # url destdir
  local u="$1" dd="$2" f; f="$dd/$(basename "$u")"
  local exp; exp=$(curl -sIL "$u" | tr -d '\r' | awk -F': ' 'tolower($1)=="content-length"{v=$2} END{print v}')
  if [ -f "$f" ] && [ "$(stat -f %z "$f")" = "$exp" ]; then echo "$(date -u +%FT%TZ) SKIP complete $f ($exp)" >>"$LOG"; return 0; fi
  echo "$(date -u +%FT%TZ) START $u -> $f (expected $exp bytes)" >>"$LOG"
  for try in 1 2 3 4 5 6 7 8; do
    curl -sSL --fail -C - --retry 5 --retry-delay 20 -o "$f" "$u" 2>>"$LOG"
    if [ "$(stat -f %z "$f" 2>/dev/null)" = "$exp" ]; then echo "$(date -u +%FT%TZ) DONE $f" >>"$LOG"; return 0; fi
    echo "$(date -u +%FT%TZ) retry $try $f size=$(stat -f %z "$f" 2>/dev/null)" >>"$LOG"; sleep 30
  done
  echo "$(date -u +%FT%TZ) FAIL $f" >>"$LOG"; return 1
}
get $B/member.uid___A001_X13b3_X1f.README.txt "$D/meta"
get $B/2018.A.00023.S_uid___A001_X13b3_X1f_auxiliary.tar "$D/products_tar"
get $B/2018.A.00023.S_uid___A001_X13b3_X1f_001_of_001.tar "$D/products_tar"
echo "$(date -u +%FT%TZ) PRODUCTS_AUX_FINISHED" >>"$LOG"
get $B/2018.A.00023.S_uid___A002_Xd90607_X10526.asdm.sdm.tar "$D/raw"
get $B/2018.A.00023.S_uid___A002_Xd90607_X10f75.asdm.sdm.tar "$D/raw"
echo "$(date -u +%FT%TZ) ALL_FINISHED" >>"$LOG"
