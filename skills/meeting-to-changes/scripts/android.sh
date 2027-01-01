#!/bin/bash
# Open, scroll and photograph an Android app from the computer. Steps run in order:
#   APP=com.example.app SERIAL=<from adb devices> OUT=shots \
#     android.sh link https://example.com/shop/5 wait 6 shot shop1 up wait 2 shot shop2
# Steps: start | stop | link URL | wait SECONDS | shot NAME | tap X Y | up | down | back | enter | type "words" | ui | clean | unclean
# "ui" lists the words on the screen with their positions. Use it to find where to tap. Never guess.
set -e
command -v adb >/dev/null || PATH="$PATH:$HOME/Library/Android/sdk/platform-tools:$HOME/Android/Sdk/platform-tools"
[ -n "$SERIAL" ] || SERIAL=$(adb devices | awk 'NR>1 && $2=="device"{print $1}')
[ "$(echo "$SERIAL" | wc -w)" -eq 1 ] || { echo "Set SERIAL to one device:"; adb devices; exit 1; }
a() { adb -s "$SERIAL" "$@"; }
size=$(a shell wm size | tail -1 | grep -oE '[0-9]+x[0-9]+'); W=${size%x*}; H=${size#*x}
bar() { a shell am broadcast -a com.android.systemui.demo -e command "$@" >/dev/null; }
OUT="${OUT:-shots}"; mkdir -p "$OUT"
while [ $# -gt 0 ]; do case "$1" in
  start) a shell monkey -p "${APP:?set APP}" 1 >/dev/null 2>&1; shift;;
  stop) a shell am force-stop "${APP:?set APP}"; shift;;
  link) a shell am start -W -a android.intent.action.VIEW -d "'$2'" "${APP:?set APP}" >/dev/null; shift 2;;
  wait) sleep "$2"; shift 2;;
  shot) a exec-out screencap -p > "$OUT/$2.png"; shift 2;;
  tap) a shell input tap "$2" "$3"; shift 3;;
  up) a shell input swipe $((W/2)) $((H*73/100)) $((W/2)) $((H*23/100)) 1100; shift;;
  down) a shell input swipe $((W/2)) $((H*23/100)) $((W/2)) $((H*73/100)) 1100; shift;;
  back) a shell input keyevent 4; shift;;
  enter) a shell input keyevent 66; shift;;
  type) a shell input text "'${2// /%s}'"; shift 2;;
  ui) a shell uiautomator dump /data/local/tmp/ui.xml >/dev/null; a shell cat /data/local/tmp/ui.xml | python3 -c "
import html,re,sys
for n in re.findall(r'<node [^>]*>', sys.stdin.read()):
    g = lambda k: (re.search(' ' + k + '=\"([^\"]*)\"', n) or ['', ''])[1]
    t = html.unescape(g('text') or g('content-desc')).replace('\n', ' | ')
    if t: print(g('bounds'), t[:100])"; shift;;
  clean) a shell settings put global sysui_demo_allowed 1; bar enter; bar notifications -e visible false; bar clock -e hhmm 0900; bar battery -e level 100 -e plugged false; shift;;
  unclean) bar exit; shift;;
  *) echo "Unknown step: $1"; exit 1;;
esac; done
