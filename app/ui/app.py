import streamlit as st
import pandas as pd
import httpx

API = st.secrets.get("API_URL", "http://localhost:8000")

st.set_page_config(page_title="FinGuard AI", layout="wide")
st.title("FinGuard AI")

tab1, tab2, tab3, tab4 = st.tabs(["Overview", "Transactions", "Search", "Chat/Q&A"])

with tab1:
    st.subheader("Run Flagging")
    if st.button("Run flagger now"):
        with st.spinner("Scoring and flagging"):
            r = httpx.post(f"{API}/flag/run", timeout=60)
        st.success(r.json())

    st.divider()
    st.subheader("Natural-language rule check")
    text = st.text_input("Example: flag deposits over $8000 within 5 days, repeated 2 times")
    if st.button("Test rule") and text:
        r = httpx.get(f"{API}/compliance/nl-rule-check", params={"text": text})
        st.write(r.json())

with tab2:
    colA, colB = st.columns(2)
    with colA:
        days = st.slider("Lookback days", 1, 90, 30)
    with colB:
        flagged_only = st.checkbox("Show only flagged", value=False)
    params = {"days": days}
    if flagged_only:
        params["flagged"] = True
    r = httpx.get(f"{API}/transactions", params=params)
    df = pd.DataFrame(r.json())
    st.dataframe(df, use_container_width=True, height=520)

with tab3:
    q = st.text_input("Semantic search, for example: split deposits near 10000")
    if st.button("Search") and q:
        r = httpx.get(f"{API}/search", params={"q": q, "k": 12})
        st.write(r.json())

with tab4:
    query = st.text_input("Ask a question about recent activity")
    if st.button("Ask") and query:
        r = httpx.get(f"{API}/chat/qa", params={"query": query})
        st.write(r.json())
