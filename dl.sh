#!/bin/bash
cd /home/user/work/static/site
fail=0
while read u; do
  p=${u#https://mimikaki.org/}
  [ -s "$p" ] && continue
  mkdir -p "$(dirname "$p")"
  c=$(curl -s -m 60 -o "$p" -w "%{http_code}" "$u")
  [ "$c" = "200" ] || { echo "FAIL $c $u"; rm -f "$p"; fail=$((fail+1)); }
done
echo "done fail=$fail"
