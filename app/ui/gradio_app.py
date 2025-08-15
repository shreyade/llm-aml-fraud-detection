import gradio as gr
import httpx
import pandas as pd

API = "http://localhost:8000"

def run_flagger():
    r = httpx.post(f"{API}/flag/run", timeout=60)
    return r.json()

def list_tx(flagged_only=False, days=30):
    params = {"days": int(days)}
    if flagged_only:
        params["flagged"] = True
    r = httpx.get(f"{API}/transactions", params=params, timeout=30)
    df = pd.DataFrame(r.json())
    return df

def search(q, k=10):
    r = httpx.get(f"{API}/search", params={"q": q, "k": int(k)}, timeout=30)
    return r.json()

def qa(query):
    r = httpx.get(f"{API}/chat/qa", params={"query": query}, timeout=60)
    return r.json()

with gr.Blocks(title="FinGuard AI") as demo:
    gr.Markdown("# FinGuard AI")

    with gr.Tab("Flagger"):
        btn = gr.Button("Run flagger now")
        out = gr.JSON()
        btn.click(fn=run_flagger, outputs=out)

    with gr.Tab("Transactions"):
        flagged = gr.Checkbox(label="Flagged only")
        days = gr.Slider(1, 90, value=30, step=1, label="Lookback days")
        df_out = gr.Dataframe(interactive=False)
        refresh = gr.Button("Refresh")
        refresh.click(fn=list_tx, inputs=[flagged, days], outputs=df_out)

    with gr.Tab("Search"):
        q = gr.Textbox(label="Query", placeholder="split deposits near 10000")
        k = gr.Slider(1, 25, value=10, step=1, label="k")
        sbtn = gr.Button("Search")
        sout = gr.JSON()
        sbtn.click(fn=search, inputs=[q, k], outputs=sout)

    with gr.Tab("Chat / Q&A"):
        q2 = gr.Textbox(label="Question", placeholder="Which accounts look risky last 7 days?")
        abtn = gr.Button("Ask")
        aout = gr.JSON()
        abtn.click(fn=qa, inputs=[q2], outputs=aout)

if __name__ == "__main__":
    demo.launch()
