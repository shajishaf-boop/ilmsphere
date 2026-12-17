# Writes audio/<g>/<lang>.json (sentences that have a recording) and removes recordings no longer used by the app.
import os,json,sys
g=sys.argv[1] if len(sys.argv)>1 else "f"
d=f"audio/{g}";os.makedirs(d,exist_ok=True)
T=json.load(open("voice/texts.json",encoding="utf-8"))
gone=0
for f in os.listdir(d):
  if f.endswith(".mp3") and f[:-4] not in T: os.remove(os.path.join(d,f));gone+=1
print("removed unused",gone)
for lang in ("en","ta","hi"):
  keys=sorted(f[:-4] for f in os.listdir(d) if f.endswith(".mp3") and f.startswith(lang+"_"))
  json.dump({"keys":keys},open(f"{d}/{lang}.json","w"))
  print(lang,len(keys))
