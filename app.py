import streamlit as st
import yfinance as yf
import pandas as pd
import plotly.graph_objects as go
from datetime import datetime
import json
import random

st.set_page_config(page_title="Paper Trading + Broker Chat", layout="wide", page_icon="📈", initial_sidebar_state="collapsed")

# --- Initialize session state ---
if "cash" not in st.session_state:
    st.session_state.cash = 5000.0
if "holdings" not in st.session_state:
    st.session_state.holdings = {}
if "transactions" not in st.session_state:
    st.session_state.transactions = []
if "watchlist" not in st.session_state:
    st.session_state.watchlist = [
        "NXE", "DNN", "CCJ", "CAE", "BHP", "PACB", "ILMN",
        "NVO", "ALNY", "MRK", "TMO", "MOS", "ADM", "NTR"
    ]
if "chat_history" not in st.session_state:
    st.session_state.chat_history = [
        {"role": "assistant", "content": "Hey, I'm your virtual paper trading broker. Starting cash is $5,000. What's your risk appetite these days — conservative, moderate, or aggressive? And any sectors you're focused on right now (uranium, biotech, mining, etc.)?"}
    ]
if "risk_appetite" not in st.session_state:
    st.session_state.risk_appetite = "Not set"
if "preferred_sectors" not in st.session_state:
    st.session_state.preferred_sectors = []

def get_price(ticker):
    try:
        t = yf.Ticker(ticker)
        price = t.fast_info.last_price
        if price is None or pd.isna(price):
            hist = t.history(period="1d")
            if not hist.empty:
                price = float(hist["Close"].iloc[-1])
            else:
                return None
        return float(price)
    except Exception:
        return None

def get_history(ticker, period="3mo"):
    try:
        hist = yf.Ticker(ticker).history(period=period)
        return hist if not hist.empty else None
    except Exception:
        return None

def broker_reply(user_msg: str) -> str:
    msg = user_msg.lower()
    # Update profile based on keywords
    if any(w in msg for w in ["conservative", "low risk", "safe", "cautious"]):
        st.session_state.risk_appetite = "Conservative"
    elif any(w in msg for w in ["moderate", "balanced", "medium"]):
        st.session_state.risk_appetite = "Moderate"
    elif any(w in msg for w in ["aggressive", "high risk", "risky", "yolo"]):
        st.session_state.risk_appetite = "Aggressive"
    
    sectors = []
    for s in ["uranium", "nuclear", "biotech", "genomics", "mining", "pharma", "agri", "defence", "defense"]:
        if s in msg:
            sectors.append(s)
    if sectors:
        st.session_state.preferred_sectors = list(set(st.session_state.preferred_sectors + sectors))

    # Contextual replies
    total_value = st.session_state.cash
    for t, h in st.session_state.holdings.items():
        p = get_price(t)
        if p:
            total_value += p * h["shares"]

    if "risk" in msg or "appetite" in msg:
        return f"Got it. I've noted your risk appetite as **{st.session_state.risk_appetite}**. With $5k, even aggressive still means careful position sizing — usually no more than 15-25% of the portfolio in any single name."
    
    if any(w in msg for w in ["strategy", "grow", "best way", "how to grow", "advice"]):
        base = f"With a $5,000 starting portfolio (current value ~${total_value:,.0f}), the practical path is usually: 1) Keep a core of 2-4 higher-conviction ideas, 2) Size positions so one bad trade doesn't hurt too much, 3) Use the paper account to test entries on pullbacks rather than chasing. "
        if st.session_state.preferred_sectors:
            base += f" Given your interest in {', '.join(st.session_state.preferred_sectors)}, focus liquidity and research there."
        return base + " Want me to suggest a simple rule set (e.g. only buy after a 10-15% pullback from recent high)?"
    
    if "portfolio" in msg or "holdings" in msg or "how am i" in msg:
        if not st.session_state.holdings:
            return "You're still fully in cash ($5,000). Good starting point — we can build positions deliberately."
        summary = ", ".join([f"{t} ({h['shares']} sh)" for t, h in st.session_state.holdings.items()])
        return f"Current holdings: {summary}. Cash: ${st.session_state.cash:,.0f}. Total ~${total_value:,.0f}. Risk appetite: {st.session_state.risk_appetite}."
    
    if any(w in msg for w in ["buy", "suggest", "recommend", "what to buy"]):
        return "I don't give real buy/sell recommendations — this is paper trading practice. Tell me more about your thesis on a specific ticker or sector and I can help you think through position size and risk relative to your $5k account."
    
    # Default conversational
    replies = [
        "Interesting. How does that fit with the risk level you're comfortable with right now?",
        "With only $5k, concentration matters a lot. Are you thinking of putting a bigger slice into one idea or spreading it?",
        "Want to talk through a specific ticker you're watching?",
        f"Noted. Risk appetite is currently set to {st.session_state.risk_appetite}. Anything else on your mind about the portfolio?"
    ]
    return random.choice(replies)

# --- Sidebar ---
with st.sidebar:
    st.title("📈 Paper Broker")
    st.metric("Cash", f"${st.session_state.cash:,.0f}")
    st.write(f"**Risk:** {st.session_state.risk_appetite}")
    if st.session_state.preferred_sectors:
        st.write(f"**Focus:** {', '.join(st.session_state.preferred_sectors)}")
    
    if st.button("Reset Portfolio & Chat"):
        st.session_state.cash = 5000.0
        st.session_state.holdings = {}
        st.session_state.transactions = []
        st.session_state.chat_history = [st.session_state.chat_history[0]]
        st.session_state.risk_appetite = "Not set"
        st.session_state.preferred_sectors = []
        st.rerun()

    # Export
    portfolio_json = {
        "cash": st.session_state.cash,
        "holdings": st.session_state.holdings,
        "transactions": st.session_state.transactions,
        "watchlist": st.session_state.watchlist,
        "risk_appetite": st.session_state.risk_appetite,
        "preferred_sectors": st.session_state.preferred_sectors,
        "chat_history": st.session_state.chat_history,
    }
    st.download_button("Download State", data=json.dumps(portfolio_json, indent=2), file_name="paper_broker.json", mime="application/json")

# --- Main Tabs ---
st.title("Paper Trading Simulator")
st.caption("Virtual $5,000 · Chat with your broker · Not financial advice · Prices may be delayed")

tab_chat, tab_trade, tab_port, tab_chart = st.tabs(["💬 Broker Chat", "Trade", "Portfolio", "Charts"])

with tab_chat:
    st.subheader("Chat with your virtual stockbroker")
    for msg in st.session_state.chat_history:
        with st.chat_message(msg["role"]):
            st.markdown(msg["content"])
    
    if prompt := st.chat_input("Talk risk, strategy, sectors, portfolio..."):
        st.session_state.chat_history.append({"role": "user", "content": prompt})
        reply = broker_reply(prompt)
        st.session_state.chat_history.append({"role": "assistant", "content": reply})
        st.rerun()

with tab_trade:
    st.subheader("Watchlist & Execute")
    new_ticker = st.text_input("Add ticker", "").upper().strip()
    if st.button("Add to watchlist") and new_ticker and new_ticker not in st.session_state.watchlist:
        st.session_state.watchlist.append(new_ticker)
        st.rerun()

    for ticker in st.session_state.watchlist:
        price = get_price(ticker)
        col1, col2, col3, col4 = st.columns([2, 1.5, 1.5, 1])
        col1.write(f"**{ticker}**")
        col2.write(f"${price:,.2f}" if price else "N/A")
        action = col3.selectbox("Action", ["Buy", "Sell"], key=f"act_{ticker}", label_visibility="collapsed")
        shares = col4.number_input("Qty", min_value=0.0, step=1.0, key=f"qty_{ticker}", label_visibility="collapsed")
        if st.button(f"{action} {ticker}", key=f"ex_{ticker}"):
            if not price or shares <= 0:
                st.error("Need valid price and quantity")
            else:
                cost = price * shares
                if action == "Buy":
                    if cost > st.session_state.cash:
                        st.error("Not enough cash")
                    else:
                        st.session_state.cash -= cost
                        if ticker in st.session_state.holdings:
                            h = st.session_state.holdings[ticker]
                            tot = h["shares"] + shares
                            h["avg_cost"] = (h["avg_cost"] * h["shares"] + cost) / tot
                            h["shares"] = tot
                        else:
                            st.session_state.holdings[ticker] = {"shares": shares, "avg_cost": price}
                        st.session_state.transactions.append({"time": datetime.now().isoformat(), "ticker": ticker, "action": "BUY", "shares": shares, "price": price, "total": cost})
                        st.success(f"Bought {shares} {ticker}")
                        st.rerun()
                else:
                    if ticker not in st.session_state.holdings or st.session_state.holdings[ticker]["shares"] < shares:
                        st.error("Not enough shares")
                    else:
                        st.session_state.cash += cost
                        st.session_state.holdings[ticker]["shares"] -= shares
                        if st.session_state.holdings[ticker]["shares"] <= 0.001:
                            del st.session_state.holdings[ticker]
                        st.session_state.transactions.append({"time": datetime.now().isoformat(), "ticker": ticker, "action": "SELL", "shares": shares, "price": price, "total": cost})
                        st.success(f"Sold {shares} {ticker}")
                        st.rerun()

with tab_port:
    st.subheader("Portfolio")
    total_value = st.session_state.cash
    rows = []
    for ticker, h in st.session_state.holdings.items():
        price = get_price(ticker)
        if price:
            value = price * h["shares"]
            pnl = (price - h["avg_cost"]) * h["shares"]
            pnl_pct = (price / h["avg_cost"] - 1) * 100 if h["avg_cost"] else 0
            total_value += value
            rows.append({
                "Ticker": ticker,
                "Shares": round(h["shares"], 2),
                "Avg Cost": f"${h['avg_cost']:.2f}",
                "Price": f"${price:.2f}",
                "Value": f"${value:,.0f}",
                "P&L": f"${pnl:,.0f}",
                "P&L %": f"{pnl_pct:.1f}%",
            })
    if rows:
        st.dataframe(pd.DataFrame(rows), use_container_width=True, hide_index=True)
    else:
        st.info("All cash right now.")
    
    c1, c2, c3 = st.columns(3)
    c1.metric("Cash", f"${st.session_state.cash:,.0f}")
    c2.metric("Invested", f"${total_value - st.session_state.cash:,.0f}")
    c3.metric("Total", f"${total_value:,.0f}", delta=f"${total_value - 5000:,.0f}")

with tab_chart:
    st.subheader("Chart")
    selected = st.selectbox("Ticker", st.session_state.watchlist)
    period = st.selectbox("Period", ["1mo", "3mo", "6mo", "1y"], index=1)
    hist = get_history(selected, period)
    if hist is not None:
        fig = go.Figure(data=[go.Candlestick(x=hist.index, open=hist.Open, high=hist.High, low=hist.Low, close=hist.Close)])
        fig.update_layout(height=450, xaxis_rangeslider_visible=False)
        st.plotly_chart(fig, use_container_width=True)

st.caption("Paper trading only. Virtual broker responses are educational and rule-based. Not financial advice.")
