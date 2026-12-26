from datetime import timezone
def evaluate(symbol,qv,d1,d4,h1,m15):
    if min(len(d1),len(d4),len(h1),len(m15))<205: return None
    a,b,c,e=[x.iloc[-1] for x in (d1,d4,h1,m15)]
    # Strict trend agreement
    long=(a.close>a.ema200 and b.close>b.ema200 and c.close>c.ema200 and b.adx>=30 and c.adx>=20)
    short=(a.close<a.ema200 and b.close<b.ema200 and c.close<c.ema200 and b.adx>=30 and c.adx>=20)
    if not (long or short): return None
    side="LONG" if long else "SHORT"
    # 15m trigger proxy: closed-candle sweep of prior 10-bar extreme + close back through prior candle level
    prior=m15.iloc[-12:-2]
    prev=m15.iloc[-2]
    if long:
        sweep=e.low<prior.low.min() and e.close>prev.high
        vol=e.volume > 1.5*(e.volmean if e.volmean==e.volmean else 1)
        if not (sweep and vol): return None
        entry=float(e.close); sl=float(min(e.low,prior.low.min())-0.15*e.atr)
        risk=entry-sl
        if risk<=0:return None
        tp1=entry+2*risk; tp2=entry+3*risk
    else:
        sweep=e.high>prior.high.max() and e.close<prev.low
        vol=e.volume > 1.5*(e.volmean if e.volmean==e.volmean else 1)
        if not (sweep and vol): return None
        entry=float(e.close); sl=float(max(e.high,prior.high.max())+0.15*e.atr)
        risk=sl-entry
        if risk<=0:return None
        tp1=entry-2*risk; tp2=entry-3*risk
    # Scoring: hard gates already passed; 85 threshold is intentionally strict
    score=85
    score+=min(5,max(0,int((b.adx-30)/3)))
    score+=min(5,max(0,int((c.adx-20)/3)))
    score=min(score,95)
    if score<85:return None
    return {"symbol":symbol,"side":side,"score":score,"entry":round(entry,8),
      "sl":round(sl,8),"tp1":round(tp1,8),"tp2":round(tp2,8),"rr":"2:1 / 3:1",
      "adx4h":round(float(b.adx),1),"adx1h":round(float(c.adx),1),
      "trigger":"15M sweep + reclaim/break proxy + volume","signal_time":str(e.time)}
