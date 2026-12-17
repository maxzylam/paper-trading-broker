# Paper Trading Simulator + Virtual Broker Chat

Start with **$5,000** virtual cash. Chat with a virtual stockbroker about risk appetite, sectors, and strategy. Mobile-friendly Streamlit app.

**Not financial advice.** Prices from Yahoo Finance (may be delayed).

## Features
- Interactive chat with virtual broker (risk appetite, preferred sectors, portfolio discussion)
- Buy / Sell on a watchlist (preloaded with uranium, biotech, mining, pharma, agri names)
- Portfolio tracking with P&L
- Charts
- Export / import full state (including chat history)
- Designed to work well on phone browsers

## Deploy on your phone (Streamlit Community Cloud – free)

1. Create a new public GitHub repo
2. Upload these three files (`app.py`, `requirements.txt`, `README.md`)
3. Go to https://share.streamlit.io → Connect GitHub → Select the repo → Deploy
4. Open the generated URL on your phone

## Run locally (optional)
```bash
pip install -r requirements.txt
streamlit run app.py
```

## Notes
- Virtual broker is rule-based for now (no external API key needed). It remembers risk appetite and sectors within the session.
- Some Canadian tickers may need `.TO` (e.g. `CGY.TO`).
- Reset button clears portfolio and chat.
