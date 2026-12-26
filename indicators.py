import pandas as pd
def add_indicators(df):
    d=df.copy()
    c,h,l=d.close,d.high,d.low
    d["ema200"]=c.ewm(span=200,adjust=False).mean()
    up=h.diff(); down=-l.diff()
    plus=up.where((up>down)&(up>0),0.0); minus=down.where((down>up)&(down>0),0.0)
    tr=pd.concat([h-l,(h-c.shift()).abs(),(l-c.shift()).abs()],axis=1).max(axis=1)
    atr=tr.ewm(alpha=1/14,adjust=False).mean()
    pdi=100*plus.ewm(alpha=1/14,adjust=False).mean()/atr.replace(0,float("nan"))
    mdi=100*minus.ewm(alpha=1/14,adjust=False).mean()/atr.replace(0,float("nan"))
    dx=100*(pdi-mdi).abs()/(pdi+mdi).replace(0,float("nan"))
    d["adx"]=dx.ewm(alpha=1/14,adjust=False).mean()
    d["atr"]=atr
    d["volmean"]=d.volume.rolling(20).mean()
    return d
