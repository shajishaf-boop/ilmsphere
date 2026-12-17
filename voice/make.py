# Makes natural-voice recordings for every sentence the app reads aloud (English, Tamil, Hindi).
# Input: voice/texts.json  {key: [lang, text]}.  Output: audio/<f|m>/<key>.mp3 and audio/<f|m>/index.json
import asyncio,json,os,re,sys
import edge_tts
VOICES={"f":{"en":"en-IN-NeerjaNeural","ta":"ta-IN-PallaviNeural","hi":"hi-IN-SwaraNeural"},
        "m":{"en":"en-IN-PrabhatNeural","ta":"ta-IN-ValluvarNeural","hi":"hi-IN-MadhurNeural"}}
RATE="-5%"
T=json.load(open("voice/texts.json",encoding="utf-8"))
UNP=json.load(open("voice/unpron.json",encoding="utf-8"))
def prep(lang,s):
  if lang=="en":
    for p,w in UNP: s=re.sub(r"(?<![A-Za-z])"+re.escape(p)+r"(?![A-Za-z])",w,s)
  return s
LIMIT=int(os.environ.get("LIMIT","100000"))
async def one(sem,g,k,lang,text,stats):
  out=f"audio/{g}/{k}.mp3"
  if os.path.exists(out) and os.path.getsize(out)>0: return
  async with sem:
    for attempt in range(4):
      try:
        await edge_tts.Communicate(prep(lang,text),VOICES[g][lang],rate=RATE).save(out+".tmp")
        if os.path.getsize(out+".tmp")>0:
          pr=await asyncio.create_subprocess_exec("ffmpeg","-v","error","-y","-i",out+".tmp","-ac","1","-ar","24000","-b:a","24k","-f","mp3",out+".z")
          await pr.wait()
          if pr.returncode==0 and os.path.getsize(out+".z")>0: os.replace(out+".z",out);os.remove(out+".tmp")
          else: os.replace(out+".tmp",out)
          stats["made"]+=1;return
      except Exception as e:
        err=str(e)[:120]
      await asyncio.sleep(2+attempt*3)
    stats["fail"]+=1;print("FAIL",g,k,err,flush=True)
async def main():
  gs=sys.argv[1:] or ["f","m"]
  sem=asyncio.Semaphore(int(os.environ.get("PAR","6")))
  for g in gs:
    os.makedirs(f"audio/{g}",exist_ok=True)
    stats={"made":0,"fail":0}
    LANGS=os.environ.get("LANGS","en,ta,hi").split(",")
    todo=[(k,v) for k,v in T.items() if v[0] in LANGS and not os.path.exists(f"audio/{g}/{k}.mp3")][:LIMIT]
    print(g,"to make",len(todo),flush=True)
    for i in range(0,len(todo),200):
      await asyncio.gather(*[one(sem,g,k,v[0],v[1],stats) for k,v in todo[i:i+200]])
      print(g,i+200,stats,flush=True)
    print(g,"done",stats,flush=True)
asyncio.run(main())
