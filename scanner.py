import os, json, time, requests
import pandas as pd
from indicators import add_indicators
from signals import evaluate
from datetime import datetime, timezone

BASE="https://api.toobit.com"
S=requestS=requests.Session()
S.headers.update({"User-Agent":"ToobitTrendHunter/0.1"})
def get(path,params=None):
    r=S.get(BASE+path,params=params,timeout=20); r.raise_for_status(); return r.json()

def klines(symbol, interval, limit=240):
    raw=get("/quote/v1/klines",{"symbol":symbol,"interval":interval,"limit":limit})
    df=pd.DataFrame(raw,columns=["time","open","high","low","close","volume","x","qv","trades","tbv","tqv"])
    for c in ["open","high","low","close","volume","qv"]: df[c]=pd.to_numeric(df[c],errors="coerce")
    df["time"]=pd.to_datetime(df["time"],unit="ms",utc=True)
    # Exclude currently forming candle
    return df.iloc[:-1].reset_index(drop=True)

def main():
    info=get("/api/v1/exchangeInfo")
    contracts=[x for x in info.get("contracts",[]) if x.get("status")=="TRADING" and x.get("quoteAsset")=="USDT" and not x.get("inverse",True)]
    tickers=get("/quote/v1/contract/ticker/24hr")
    tmap={x.get("s"):x for x in tickers if x.get("s")}
    universe=[]
    for c in contracts:
        t=tmap.get(c["symbol"],{})
        qv=float(t.get("qv",0) or 0)
        if qv>0: universe.append((qv,c["symbol"]))
    universe=sorted(universe,reverse=True)[:int(os.getenv("MAX_SYMBOLS","35"))]
    results=[]
    for qv,sym in universe:
        try:
            d1=add_indicators(klines(sym,"1d"))
            d4=add_indicators(klines(sym,"4h"))
            h1=add_indicators(klines(sym,"1h"))
            m15=add_indicators(klines(sym,"15m"))
            sig=evaluate(sym,qv,d1,d4,h1,m15)
            if sig: results.append(sig)
            time.sleep(0.12)
        except Exception as e:
            print("SKIP",sym,str(e)[:180])
    results=sorted(results,key=lambda x:x["score"],reverse=True)
    os.makedirs("data",exist_ok=True)
    with open("data/signals.json","w") as f: json.dump({"updated":datetime.now(timezone.utc).isoformat(),"signals":results},f,indent=2)
    # Telegram delivery only for new signal keys
    token=os.getenv("TELEGRAM_BOT_TOKEN"); chat=os.getenv("TELEGRAM_CHAT_ID")
    old=set()
    try:
        with open("data/sent.json") as f: old=set(json.load(f))
    except: pass
    sent=set(old)
    if token and chat:
        for x in results:
            key=f'{x["symbol"]}:{x["side"]}:{x["signal_time"]}'
            if key in old: continue
            msg=(f'🔎 Toobit Trend Hunter\\n{x["symbol"]} | {x["side"]}\\n'
                 f'Score: {x["score"]}/100\\nEntry: {x["entry"]}\\nSL: {x["sl"]}\\n'
                 f'TP1: {x["tp1"]}\\nTP2: {x["tp2"]}\\nRR: {x["rr"]}\\n'
                 f'ADX 4H: {x["adx4h"]} | ADX 1H: {x["adx1h"]}\\n'
                 f'15M confirmation: {x["trigger"]}\\n⚠️ Candidate only; verify chart before trading.')
            rr=requests.post(f"https://api.telegram.org/bot{token}/sendMessage",
                json={"chat_id":chat,"text":msg},timeout=20)
            rr.raise_for_status(); sent.add(key)
    with open("data/sent.json","w") as f: json.dump(sorted(sent),f)
    print(f"Scanned {len(universe)} symbols; qualifying signals: {len(results)}")
if __name__=="__main__": main()
