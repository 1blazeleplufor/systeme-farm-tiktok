# File de rendu : lit offsets.txt (lignes "nom offset [duree]", "-" = pas de son TikTok). Lancer : nohup bash queue.sh & . Arrêt : touch queue.stop
cd "$(dirname "$0")"
while true; do
  while read n o dd; do
    [ -z "$n" ] && continue
    [ -f "tk_$n.log" ] && continue
    while ! grep -q "FIN $n" analyses.log; do sleep 10; done
    if [ "$o" = "-" ]; then python pipeline.py tout $n > tk_$n.log 2>&1 < /dev/null; else python pipeline.py tiktok $n $o $dd > tk_$n.log 2>&1 < /dev/null; fi; echo "FIN $?" >> tk_$n.log
  done < offsets.txt
  [ -f queue.stop ] && break
  sleep 15
done
