import pandas as pd
import streamlit as st

st.set_page_config(page_title="Invest Kaar", page_icon="📈", layout="wide")

# ---------- Session state ----------
if "trades" not in st.session_state:
    st.session_state.trades = []


def money(value: float) -> str:
    sign = "-" if value < 0 else ""
    return f"{sign}{abs(value):,.2f}"


# ---------- Header ----------
st.title("📈 Invest Kaar")
st.caption("Track your investments and see your total profit and loss.")

# ---------- Sidebar: add investment ----------
with st.sidebar:
    st.header("➕ Add Investment")
    name = st.text_input("Asset / Stock name", placeholder="e.g. Engro, Gold, BTC")
    quantity = st.number_input("Quantity", min_value=0.0, value=1.0, step=1.0)
    buy_price = st.number_input("Buy price (per unit)", min_value=0.0, value=100.0, step=1.0)
    current_price = st.number_input("Current / Sell price (per unit)", min_value=0.0, value=100.0, step=1.0)
    fees = st.number_input("Fees / Charges (total)", min_value=0.0, value=0.0, step=1.0)

    if st.button("Add Investment", use_container_width=True, type="primary"):
        if not name.strip():
            st.error("Please enter a name.")
        elif quantity <= 0:
            st.error("Quantity must be greater than 0.")
        else:
            st.session_state.trades.append(
                {
                    "Name": name.strip(),
                    "Quantity": quantity,
                    "Buy Price": buy_price,
                    "Current Price": current_price,
                    "Fees": fees,
                }
            )
            st.success(f"{name.strip()} added.")

    if st.session_state.trades and st.button("🗑️ Clear all", use_container_width=True):
        st.session_state.trades = []
        st.rerun()

# ---------- Calculations ----------
if not st.session_state.trades:
    st.info("No investments yet. Add your first one from the sidebar.")
    st.stop()

df = pd.DataFrame(st.session_state.trades)
df["Invested"] = df["Quantity"] * df["Buy Price"] + df["Fees"]
df["Current Value"] = df["Quantity"] * df["Current Price"]
df["Profit/Loss"] = df["Current Value"] - df["Invested"]
df["Return %"] = (df["Profit/Loss"] / df["Invested"].replace(0, pd.NA) * 100).fillna(0)

total_invested = df["Invested"].sum()
total_value = df["Current Value"].sum()
total_pl = total_value - total_invested
total_return = (total_pl / total_invested * 100) if total_invested else 0.0

# ---------- Summary ----------
c1, c2, c3, c4 = st.columns(4)
c1.metric("Total Invested", money(total_invested))
c2.metric("Current Value", money(total_value))
c3.metric("Total Profit / Loss", money(total_pl), f"{total_return:.2f}%")
c4.metric("Status", "Profit ✅" if total_pl > 0 else ("Loss ❌" if total_pl < 0 else "Break-even ➖"))

# ---------- Table ----------
st.subheader("Your Investments")


def color_pl(val):
    if val > 0:
        return "color: green"
    if val < 0:
        return "color: red"
    return ""


styled = (
    df.style.format(
        {
            "Quantity": "{:,.2f}",
            "Buy Price": "{:,.2f}",
            "Current Price": "{:,.2f}",
            "Fees": "{:,.2f}",
            "Invested": "{:,.2f}",
            "Current Value": "{:,.2f}",
            "Profit/Loss": "{:,.2f}",
            "Return %": "{:.2f}%",
        }
    )
    .map(color_pl, subset=["Profit/Loss", "Return %"])
)
st.dataframe(styled, use_container_width=True)

# ---------- Chart ----------
st.subheader("Profit / Loss by Investment")
st.bar_chart(df.set_index("Name")["Profit/Loss"])

# ---------- Remove & download ----------
col_a, col_b = st.columns(2)
with col_a:
    remove = st.selectbox("Remove an investment", ["—"] + list(df.index.astype(str) + " · " + df["Name"]))
    if remove != "—" and st.button("Remove selected"):
        st.session_state.trades.pop(int(remove.split(" · ")[0]))
        st.rerun()
with col_b:
    st.download_button(
        "⬇️ Download as CSV",
        df.to_csv(index=False).encode("utf-8"),
        file_name="invest_kaar_report.csv",
        mime="text/csv",
    )
