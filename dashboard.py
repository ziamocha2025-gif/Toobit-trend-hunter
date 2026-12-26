import streamlit as st, json, os
st.set_page_config(page_title="Toobit Trend Hunter",layout="wide")
st.title("🔎 Toobit Trend Hunter")
st.caption("USDT-M Futures • Strict Mode • Daily/4H trend • 1H correction • 15M trigger")
try:
    with open("data/signals.json") as f: data=json.load(f)
except:
    data={"updated":"Not scanned yet","signals":[]}
st.write("Last scan:",data["updated"])
st.metric("Qualifying signals",len(data["signals"]))
if not data["signals"]:
    st.info("No qualifying setups yet. This is normal in strict mode; do not force trades.")
else:
    st.dataframe(data["signals"],use_container_width=True)
st.warning("Research prototype. Signals are candidates, not verified profitable trades. Confirm levels on Toobit before any order.")
