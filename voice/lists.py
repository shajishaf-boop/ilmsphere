# Writes audio/<g>/<lang>.json: the list of sentences that have a recording.
import os,json,sys
g=sys.argv[1] if len(sys.argv)>1 else "f"
d=f"audio/{g}";os.makedirs(d,exist_ok=True)
for lang in ("en","ta","hi"):
  keys=sorted(f[:-4] for f in os.listdir(d) if f.endswith(".mp3") and f.startswith(lang+"_"))
  json.dump({"keys":keys},open(f"{d}/{lang}.json","w"))
  print(lang,len(keys))
