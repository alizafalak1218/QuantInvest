
import sqlite3
from pathlib import Path
from datetime import datetime

import numpy as np
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
import streamlit as st

# Optional libraries
try:
    import yfinance as yf
except ImportError:
    yf = None

try:
    from reportlab.lib import colors
    from reportlab.lib.pagesizes import A4, landscape
    from reportlab.platypus import (
        SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle
    )
    from reportlab.lib.styles import getSampleStyleSheet
    PDF_AVAILABLE = True
except ImportError:
    PDF_AVAILABLE = False

try:
    from scipy import stats
except ImportError:
    stats = None


# ==========================================================
# QUANTINVEST | FINANCIAL INTELLIGENCE PLATFORM
# Existing database is preserved. No database deletion.
# ==========================================================

st.set_page_config(
    page_title="QuantInvest | Financial Intelligence",
    page_icon="📊",
    layout="wide",
    initial_sidebar_state="expanded"
)

BASE_DIR = Path(__file__).resolve().parent
DB_PATH = BASE_DIR / "quantinvest.db"

NAVY = "#142B4A"
BLUE = "#2878B5"
TEAL = "#159D9A"
LIGHT_BG = "#F3F6FA"
TEXT = "#24364B"


# ---------------------- DESIGN ----------------------------

st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700;800&display=swap');

html, body, [class*="css"] {
    font-family: 'Inter', sans-serif;
}
.stApp {
    background: #F3F6FA;
}
[data-testid="stSidebar"] {
    background: #142B4A;
}
[data-testid="stSidebar"] * {
    color: white !important;
}
.main-title {
    color: #142B4A;
    font-size: 32px;
    font-weight: 800;
    margin-bottom: 2px;
}
.sub-title {
    color: #66788D;
    font-size: 14px;
    margin-bottom: 24px;
}
.section-title {
    color: #142B4A;
    font-size: 21px;
    font-weight: 750;
    margin-top: 10px;
}
.kpi {
    background: white;
    border: 1px solid #E2E8F0;
    border-radius: 13px;
    padding: 18px;
    box-shadow: 0 3px 12px rgba(20,43,74,0.04);
    min-height: 110px;
}
.kpi-label {
    color: #718096;
    font-size: 12px;
    font-weight: 600;
    text-transform: uppercase;
}
.kpi-value {
    color: #142B4A;
    font-size: 25px;
    font-weight: 800;
    margin-top: 9px;
}
.kpi-note {
    color: #718096;
    font-size: 12px;
    margin-top: 4px;
}
div[data-testid="stMetric"] {
    background: white;
    padding: 14px;
    border-radius: 12px;
    border: 1px solid #E2E8F0;
}
.stButton > button {
    background: #2878B5;
    color: white;
    border-radius: 8px;
    border: none;
    font-weight: 650;
}
.stButton > button:hover {
    background: #142B4A;
    color: white;
}
hr {
    border-color: #DFE6EF;
}
</style>
""", unsafe_allow_html=True)


# ---------------------- DATABASE --------------------------

def connect_db():
    return sqlite3.connect(DB_PATH)


def table_columns(conn, table):
    return {
        row[1]: row
        for row in conn.execute(f"PRAGMA table_info({table})").fetchall()
    }


def ensure_column(conn, table, column, definition):
    cols = table_columns(conn, table)
    if column not in cols:
        conn.execute(
            f"ALTER TABLE {table} ADD COLUMN {column} {definition}"
        )


def initialize_database():
    with connect_db() as conn:
        conn.execute("""
            CREATE TABLE IF NOT EXISTS holdings (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                ticker TEXT,
                company TEXT,
                shares REAL DEFAULT 0,
                avg_cost REAL DEFAULT 0,
                current_price REAL DEFAULT 0,
                sector TEXT,
                asset_class TEXT
            )
        """)

        conn.execute("""
            CREATE TABLE IF NOT EXISTS watchlist (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                ticker TEXT,
                company TEXT,
                price REAL DEFAULT 0,
                change_pct REAL DEFAULT 0
            )
        """)

        # Add missing standard columns without dropping existing data.
        holding_columns = {
            "ticker": "TEXT",
            "company": "TEXT",
            "shares": "REAL DEFAULT 0",
            "avg_cost": "REAL DEFAULT 0",
            "current_price": "REAL DEFAULT 0",
            "sector": "TEXT",
            "asset_class": "TEXT"
        }

        watch_columns = {
            "ticker": "TEXT",
            "company": "TEXT",
            "price": "REAL DEFAULT 0",
            "change_pct": "REAL DEFAULT 0"
        }

        for col, definition in holding_columns.items():
            ensure_column(conn, "holdings", col, definition)

        for col, definition in watch_columns.items():
            ensure_column(conn, "watchlist", col, definition)

        # Copy common legacy column names into standard columns if needed.
        aliases = {
            "ticker": ["symbol", "stock", "security"],
            "company": ["name", "company_name"],
            "shares": ["quantity", "units"],
            "avg_cost": ["average_cost", "purchase_price", "cost"],
            "current_price": ["market_price", "price"],
            "sector": ["industry"],
            "asset_class": ["type"]
        }

        cols = table_columns(conn, "holdings")
        for standard, alternatives in aliases.items():
            for old in alternatives:
                if old in cols:
                    conn.execute(
                        f"""
                        UPDATE holdings
                        SET {standard} = {old}
                        WHERE ({standard} IS NULL OR {standard} = '')
                        AND {old} IS NOT NULL
                        """
                    )
                    break

        watch_aliases = {
            "ticker": ["symbol", "stock"],
            "company": ["name", "company_name"],
            "price": ["current_price", "market_price"],
            "change_pct": ["change", "daily_change"]
        }

        cols = table_columns(conn, "watchlist")
        for standard, alternatives in watch_aliases.items():
            for old in alternatives:
                if old in cols:
                    conn.execute(
                        f"""
                        UPDATE watchlist
                        SET {standard} = {old}
                        WHERE ({standard} IS NULL OR {standard} = 0 OR {standard} = '')
                        AND {old} IS NOT NULL
                        """
                    )
                    break

        count = conn.execute(
            "SELECT COUNT(*) FROM holdings"
        ).fetchone()[0]

        if count == 0:
            demo = [
                ("AAPL", "Apple Inc.", 10, 175, 190, "Technology", "Equities"),
                ("MSFT", "Microsoft Corp.", 8, 350, 420, "Technology", "Equities"),
                ("NVDA", "NVIDIA Corp.", 5, 700, 900, "Technology", "Equities"),
                ("AMZN", "Amazon.com Inc.", 7, 160, 185, "Consumer", "Equities"),
                ("TSLA", "Tesla Inc.", 4, 220, 200, "Automotive", "Equities")
            ]
            conn.executemany("""
                INSERT INTO holdings
                (ticker, company, shares, avg_cost, current_price, sector, asset_class)
                VALUES (?, ?, ?, ?, ?, ?, ?)
            """, demo)

        watch_count = conn.execute(
            "SELECT COUNT(*) FROM watchlist"
        ).fetchone()[0]

        if watch_count == 0:
            watch_demo = [
                ("AAPL", "Apple Inc.", 190, 1.25),
                ("MSFT", "Microsoft Corp.", 420, 0.85),
                ("NVDA", "NVIDIA Corp.", 900, 2.10),
                ("AMZN", "Amazon.com Inc.", 185, -0.45),
                ("TSLA", "Tesla Inc.", 200, -1.20)
            ]
            conn.executemany("""
                INSERT INTO watchlist (ticker, company, price, change_pct)
                VALUES (?, ?, ?, ?)
            """, watch_demo)


initialize_database()


# ---------------------- DATA FUNCTIONS -------------------

def load_holdings():
    with connect_db() as conn:
        df = pd.read_sql_query("SELECT * FROM holdings", conn)

    for col, default in {
        "ticker": "",
        "company": "",
        "shares": 0,
        "avg_cost": 0,
        "current_price": 0,
        "sector": "Unclassified",
        "asset_class": "Equities"
    }.items():
        if col not in df.columns:
            df[col] = default

    for col in ["shares", "avg_cost", "current_price"]:
        df[col] = pd.to_numeric(df[col], errors="coerce").fillna(0)

    df["ticker"] = df["ticker"].fillna("").astype(str)
    df["company"] = df["company"].fillna("").astype(str)
    df["sector"] = df["sector"].fillna("Unclassified")
    df["asset_class"] = df["asset_class"].fillna("Equities")

    df["invested"] = df["shares"] * df["avg_cost"]
    df["market_value"] = df["shares"] * df["current_price"]
    df["gain_loss"] = df["market_value"] - df["invested"]
    df["return_pct"] = np.where(
        df["invested"] != 0,
        df["gain_loss"] / df["invested"] * 100,
        0
    )
    return df


def save_holdings(df):
    required = [
        "ticker", "company", "shares", "avg_cost",
        "current_price", "sector", "asset_class"
    ]

    with connect_db() as conn:
        cols = table_columns(conn, "holdings")
        conn.execute("DELETE FROM holdings")

        for _, row in df.iterrows():
            values = {
                "ticker": str(row.get("ticker", "")),
                "company": str(row.get("company", "")),
                "shares": float(row.get("shares", 0) or 0),
                "avg_cost": float(row.get("avg_cost", 0) or 0),
                "current_price": float(row.get("current_price", 0) or 0),
                "sector": str(row.get("sector", "Unclassified")),
                "asset_class": str(row.get("asset_class", "Equities"))
            }

            insert_data = {}
            for col, info in cols.items():
                if col in values:
                    insert_data[col] = values[col]
                elif col == "id" or info[5] is not None or info[3] == 0:
                    continue
                else:
                    insert_data[col] = ""

            names = list(insert_data.keys())
            placeholders = ", ".join(["?"] * len(names))
            sql = (
                f"INSERT INTO holdings ({', '.join(names)}) "
                f"VALUES ({placeholders})"
            )
            conn.execute(sql, [insert_data[n] for n in names])


def load_watchlist():
    with connect_db() as conn:
        df = pd.read_sql_query("SELECT * FROM watchlist", conn)

    for col, default in {
        "ticker": "", "company": "", "price": 0, "change_pct": 0
    }.items():
        if col not in df.columns:
            df[col] = default

    df["price"] = pd.to_numeric(df["price"], errors="coerce").fillna(0)
    df["change_pct"] = pd.to_numeric(
        df["change_pct"], errors="coerce"
    ).fillna(0)
    return df


def money(value):
    return f"${value:,.2f}"


def kpi_card(label, value, note=""):
    st.markdown(
        f"""
        <div class="kpi">
            <div class="kpi-label">{label}</div>
            <div class="kpi-value">{value}</div>
            <div class="kpi-note">{note}</div>
        </div>
        """,
        unsafe_allow_html=True
    )


def get_market_prices(tickers):
    if yf is None:
        return {}

    prices = {}
    for ticker in tickers:
        try:
            data = yf.Ticker(ticker).history(period="5d")
            if not data.empty:
                prices[ticker] = float(data["Close"].dropna().iloc[-1])
        except Exception:
            continue
    return prices


def make_excel(df):
    import io
    output = io.BytesIO()
    with pd.ExcelWriter(output, engine="openpyxl") as writer:
        df.to_excel(writer, index=False, sheet_name="Portfolio")
    return output.getvalue()


def make_pdf(df, total_value, invested, gain):
    import io
    output = io.BytesIO()

    doc = SimpleDocTemplate(
        output,
        pagesize=landscape(A4),
        rightMargin=25,
        leftMargin=25,
        topMargin=25,
        bottomMargin=25
    )

    styles = getSampleStyleSheet()
    story = [
        Paragraph("QUANTINVEST | Portfolio Report", styles["Title"]),
        Spacer(1, 10),
        Paragraph(
            f"Generated: {datetime.now().strftime('%d %B %Y, %H:%M')}",
            styles["Normal"]
        ),
        Spacer(1, 12),
        Paragraph(
            f"Portfolio Value: {money(total_value)} | "
            f"Invested Capital: {money(invested)} | "
            f"Gain/Loss: {money(gain)}",
            styles["Heading2"]
        ),
        Spacer(1, 15)
    ]

    columns = [
        "ticker", "company", "shares", "avg_cost",
        "current_price", "market_value", "gain_loss", "return_pct"
    ]
    table_df = df[columns].copy()
    data = [[
        "Ticker", "Company", "Shares", "Avg Cost",
        "Current Price", "Market Value", "Gain/Loss", "Return %"
    ]]

    for _, row in table_df.iterrows():
        data.append([
            str(row["ticker"]),
            str(row["company"])[:25],
            f"{row['shares']:,.2f}",
            f"${row['avg_cost']:,.2f}",
            f"${row['current_price']:,.2f}",
            f"${row['market_value']:,.2f}",
            f"${row['gain_loss']:,.2f}",
            f"{row['return_pct']:,.2f}%"
        ])

    table = Table(data, repeatRows=1)
    table.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor(NAVY)),
        ("TEXTCOLOR", (0, 0), (-1, 0), colors.white),
        ("GRID", (0, 0), (-1, -1), 0.4, colors.HexColor("#D9E2EC")),
        ("PADDING", (0, 0), (-1, -1), 7),
        ("FONTSIZE", (0, 0), (-1, -1), 8),
        ("ROWBACKGROUNDS", (0, 1), (-1, -1), [
            colors.white, colors.HexColor("#F1F5F9")
        ])
    ]))
    story.append(table)
    doc.build(story)
    return output.getvalue()


# ---------------------- SIDEBAR ---------------------------

with st.sidebar:
    st.markdown("## 📊 QUANTINVEST")
    st.caption("FINANCIAL INTELLIGENCE PLATFORM")
    st.divider()

    page = st.radio(
        "NAVIGATION",
        [
            "Executive Overview",
            "Portfolio Analytics",
            "Market Watch",
            "Risk Analytics",
            "Investment Research",
            "Reports",
            "Settings"
        ]
    )

    st.divider()
    st.caption("QuantInvest | Academic Project")
    st.caption("Data may include illustrative sample values.")


# ---------------------- MAIN DATA -------------------------

df = load_holdings()
watch = load_watchlist()

total_value = df["market_value"].sum()
invested = df["invested"].sum()
gain = total_value - invested
return_pct = (gain / invested * 100) if invested else 0
asset_count = len(df)


# ==========================================================
# 1. EXECUTIVE OVERVIEW
# ==========================================================

if page == "Executive Overview":

    st.markdown('<div class="main-title">Executive Overview</div>',
                unsafe_allow_html=True)
    st.markdown(
        '<div class="sub-title">Your portfolio at a glance | '
        'Financial Intelligence Dashboard</div>',
        unsafe_allow_html=True
    )

    st.caption(
        f"Last dashboard update: {datetime.now().strftime('%d %b %Y, %H:%M')}"
    )

    c1, c2, c3, c4 = st.columns(4)
    with c1:
        kpi_card("Portfolio Value", money(total_value), "Current recorded value")
    with c2:
        kpi_card("Invested Capital", money(invested), "Recorded purchase cost")
    with c3:
        kpi_card("Net Gain / Loss", money(gain), f"{return_pct:.2f}% return")
    with c4:
        kpi_card("Total Assets", str(asset_count), "Holdings in database")

    st.markdown('<div class="section-title">Portfolio Composition</div>',
                unsafe_allow_html=True)

    left, right = st.columns([1.1, 1])

    with left:
        if not df.empty and total_value > 0:
            allocation = df.groupby("sector", as_index=False)[
                "market_value"
            ].sum()
            fig = px.pie(
                allocation,
                names="sector",
                values="market_value",
                hole=0.62,
                title="Asset Allocation by Sector"
            )
            fig.update_layout(
                paper_bgcolor="white",
                plot_bgcolor="white",
                legend_title="Sector"
            )
            st.plotly_chart(fig, use_container_width=True)
        else:
            st.info("Add holdings to view portfolio allocation.")

    with right:
        if not df.empty:
            chart_df = df.sort_values("market_value", ascending=True)
            fig = px.bar(
                chart_df,
                x="market_value",
                y="ticker",
                orientation="h",
                title="Holding Market Values",
                text_auto=".2s"
            )
            fig.update_layout(
                paper_bgcolor="white",
                plot_bgcolor="white",
                xaxis_title="Market Value ($)",
                yaxis_title=""
            )
            st.plotly_chart(fig, use_container_width=True)

    st.markdown('<div class="section-title">Portfolio Snapshot</div>',
                unsafe_allow_html=True)

    display_cols = [
        "ticker", "company", "shares", "current_price",
        "market_value", "gain_loss", "return_pct"
    ]
    st.dataframe(
        df[display_cols].rename(columns={
            "ticker": "Ticker",
            "company": "Company",
            "shares": "Shares",
            "current_price": "Current Price",
            "market_value": "Market Value",
            "gain_loss": "Gain / Loss",
            "return_pct": "Return %"
        }),
        use_container_width=True,
        hide_index=True
    )

    st.info(
        "Data note: portfolio values are calculated from prices stored in "
        "your database. They are not automatically live unless you refresh "
        "market prices in Market Watch."
    )


# ==========================================================
# 2. PORTFOLIO ANALYTICS
# ==========================================================

elif page == "Portfolio Analytics":

    st.markdown('<div class="main-title">Portfolio Analytics</div>',
                unsafe_allow_html=True)
    st.markdown(
        '<div class="sub-title">Holdings, performance and allocation analysis</div>',
        unsafe_allow_html=True
    )

    c1, c2, c3, c4 = st.columns(4)
    with c1:
        kpi_card("Market Value", money(total_value))
    with c2:
        kpi_card("Cost Basis", money(invested))
    with c3:
        kpi_card("Unrealized P/L", money(gain))
    with c4:
        kpi_card("Portfolio Return", f"{return_pct:.2f}%")

    st.markdown("### Holdings Management")
    st.caption("Edit the table and click Save Changes to update the database.")

    editable_cols = [
        "ticker", "company", "shares", "avg_cost",
        "current_price", "sector", "asset_class"
    ]

    edited = st.data_editor(
        df[editable_cols],
        use_container_width=True,
        num_rows="dynamic",
        hide_index=True,
        column_config={
            "ticker": st.column_config.TextColumn("Ticker"),
            "company": st.column_config.TextColumn("Company"),
            "shares": st.column_config.NumberColumn("Shares", min_value=0),
            "avg_cost": st.column_config.NumberColumn("Average Cost", min_value=0),
            "current_price": st.column_config.NumberColumn("Current Price", min_value=0),
            "sector": st.column_config.TextColumn("Sector"),
            "asset_class": st.column_config.SelectboxColumn(
                "Asset Class",
                options=["Equities", "Bonds", "ETF", "Cash", "Other"]
            )
        }
    )

    if st.button("💾 Save Portfolio Changes"):
        try:
            edited = edited.copy()
            for col in ["shares", "avg_cost", "current_price"]:
                edited[col] = pd.to_numeric(
                    edited[col], errors="coerce"
                ).fillna(0).clip(lower=0)

            edited["ticker"] = edited["ticker"].fillna("").astype(str).str.upper()
            edited = edited[edited["ticker"].str.strip() != ""]

            save_holdings(edited)
            st.success("Portfolio changes saved successfully.")
            st.rerun()
        except Exception as e:
            st.error(f"Unable to save changes: {e}")

    st.divider()
    left, right = st.columns(2)

    with left:
        if not df.empty and total_value > 0:
            sector_df = df.groupby("sector", as_index=False)[
                "market_value"
            ].sum()
            fig = px.pie(
                sector_df, names="sector", values="market_value",
                hole=0.5, title="Sector Allocation"
            )
            st.plotly_chart(fig, use_container_width=True)

    with right:
        if not df.empty:
            fig = px.bar(
                df,
                x="ticker",
                y="gain_loss",
                color="gain_loss",
                title="Profit / Loss by Holding",
                labels={"gain_loss": "Gain / Loss ($)", "ticker": "Ticker"}
            )
            st.plotly_chart(fig, use_container_width=True)

    st.markdown("### Portfolio Concentration")
    if total_value > 0 and not df.empty:
        concentration = df.copy()
        concentration["weight_pct"] = (
            concentration["market_value"] / total_value * 100
        )
        top_weight = concentration["weight_pct"].max()
        hhi = (concentration["weight_pct"] ** 2).sum()

        a, b = st.columns(2)
        a.metric("Largest Holding Weight", f"{top_weight:.2f}%")
        b.metric("Concentration Index (HHI)", f"{hhi:.2f}")

        st.caption(
            "HHI is the sum of squared portfolio weights expressed in "
            "percentage points. It is a concentration indicator, not a "
            "complete risk assessment."
        )


# ==========================================================
# 3. MARKET WATCH
# ==========================================================

elif page == "Market Watch":

    st.markdown('<div class="main-title">Market Watch</div>',
                unsafe_allow_html=True)
    st.markdown(
        '<div class="sub-title">Monitor selected securities and market prices</div>',
        unsafe_allow_html=True
    )

    st.warning(
        "Prices already stored in your database may be sample values. "
        "Use Refresh Live Prices to request recent Yahoo Finance prices."
    )

    if st.button("🔄 Refresh Live Prices"):
        if yf is None:
            st.error("yfinance is not installed. Install it using pip install yfinance.")
        else:
            with st.spinner("Fetching recent market prices..."):
                prices = get_market_prices(watch["ticker"].dropna().tolist())
                holding_prices = get_market_prices(df["ticker"].dropna().tolist())

                try:
                    with connect_db() as conn:
                        for ticker, price in prices.items():
                            conn.execute(
                                "UPDATE watchlist SET price=? WHERE ticker=?",
                                (price, ticker)
                            )
                        for ticker, price in holding_prices.items():
                            conn.execute(
                                "UPDATE holdings SET current_price=? WHERE ticker=?",
                                (price, ticker)
                            )
                    st.success(
                        f"Updated {len(prices)} watchlist prices and "
                        f"{len(holding_prices)} holding prices."
                    )
                    st.rerun()
                except Exception as e:
                    st.error(f"Price update failed: {e}")

    watch = load_watchlist()

    if not watch.empty:
        st.dataframe(
            watch[["ticker", "company", "price", "change_pct"]].rename(
                columns={
                    "ticker": "Ticker",
                    "company": "Company",
                    "price": "Price ($)",
                    "change_pct": "Daily Change (%)"
                }
            ),
            use_container_width=True,
            hide_index=True
        )

        fig = px.bar(
            watch,
            x="ticker",
            y="change_pct",
            color="change_pct",
            title="Watchlist Daily Percentage Change",
            labels={"ticker": "Ticker", "change_pct": "Change (%)"}
        )
        st.plotly_chart(fig, use_container_width=True)

    st.markdown("### Add a Security to Watchlist")

    with st.form("add_watch"):
        col1, col2 = st.columns(2)
        ticker = col1.text_input("Ticker Symbol").upper().strip()
        company = col2.text_input("Company Name")
        price = col1.number_input("Price ($)", min_value=0.0, value=0.0)
        change = col2.number_input("Daily Change (%)", value=0.0)
        submitted = st.form_submit_button("Add to Watchlist")

        if submitted:
            if not ticker:
                st.error("Enter a ticker symbol.")
            else:
                try:
                    with connect_db() as conn:
                        conn.execute("""
                            INSERT INTO watchlist (ticker, company, price, change_pct)
                            VALUES (?, ?, ?, ?)
                        """, (ticker, company, price, change))
                    st.success(f"{ticker} added to watchlist.")
                    st.rerun()
                except Exception as e:
                    st.error(f"Unable to add security: {e}")


# ==========================================================
# 4. RISK ANALYTICS
# ==========================================================

elif page == "Risk Analytics":

    st.markdown('<div class="main-title">Risk Analytics</div>',
                unsafe_allow_html=True)
    st.markdown(
        '<div class="sub-title">Portfolio exposure and illustrative risk analysis</div>',
        unsafe_allow_html=True
    )

    st.warning(
        "The risk calculations below use an illustrative monthly return "
        "series, not your actual historical portfolio returns. Treat the "
        "results as a demonstration of analytical methods."
    )

    # Illustrative monthly returns for demonstration only.
    monthly_returns = np.array([
        0.025, -0.012, 0.031, 0.018, -0.008, 0.027,
        0.014, -0.019, 0.035, 0.021, -0.006, 0.029
    ])

    benchmark_returns = np.array([
        0.018, -0.009, 0.024, 0.013, -0.004, 0.020,
        0.011, -0.014, 0.027, 0.016, -0.003, 0.022
    ])

    risk_free_rate = st.slider(
        "Annual Risk-Free Rate (%)", 0.0, 15.0, 3.0, 0.5
    ) / 100

    annual_return = np.prod(1 + monthly_returns) ** 1 - 1
    annual_volatility = np.std(monthly_returns, ddof=1) * np.sqrt(12)
    sharpe = (
        (annual_return - risk_free_rate) / annual_volatility
        if annual_volatility > 0 else 0
    )

    beta = (
        np.cov(monthly_returns, benchmark_returns)[0, 1]
        / np.var(benchmark_returns, ddof=1)
        if np.var(benchmark_returns, ddof=1) > 0 else 0
    )

    wealth = np.cumprod(1 + monthly_returns)
    running_max = np.maximum.accumulate(wealth)
    drawdown = wealth / running_max - 1
    max_drawdown = drawdown.min()

    var_95 = np.percentile(monthly_returns, 5)
    cvar_95 = monthly_returns[monthly_returns <= var_95].mean()

    c1, c2, c3 = st.columns(3)
    c1.metric("Annualized Volatility", f"{annual_volatility * 100:.2f}%")
    c2.metric("Illustrative Sharpe Ratio", f"{sharpe:.2f}")
    c3.metric("Illustrative Beta", f"{beta:.2f}")

    c4, c5, c6 = st.columns(3)
    c4.metric("Annualized Return", f"{annual_return * 100:.2f}%")
    c5.metric("Maximum Drawdown", f"{max_drawdown * 100:.2f}%")
    c6.metric("Monthly 95% VaR", f"{var_95 * 100:.2f}%")

    st.markdown("### Illustrative Portfolio Growth")
    growth_df = pd.DataFrame({
        "Month": pd.date_range(
            end=datetime.today(), periods=12, freq="ME"
        ),
        "Portfolio": wealth,
        "Benchmark": np.cumprod(1 + benchmark_returns)
    })

    fig = go.Figure()
    fig.add_trace(go.Scatter(
        x=growth_df["Month"], y=growth_df["Portfolio"],
        name="Illustrative Portfolio", mode="lines+markers"
    ))
    fig.add_trace(go.Scatter(
        x=growth_df["Month"], y=growth_df["Benchmark"],
        name="Illustrative Benchmark", mode="lines"
    ))
    fig.update_layout(
        title="Illustrative Growth of $1",
        yaxis_title="Growth Multiple",
        paper_bgcolor="white",
        plot_bgcolor="white"
    )
    st.plotly_chart(fig, use_container_width=True)

    st.markdown("### Drawdown Analysis")
    drawdown_df = pd.DataFrame({
        "Month": growth_df["Month"],
        "Drawdown": drawdown * 100
    })
    fig = px.area(
        drawdown_df,
        x="Month",
        y="Drawdown",
        title="Illustrative Drawdown (%)"
    )
    st.plotly_chart(fig, use_container_width=True)

    st.markdown("### Tail Risk")
    r1, r2 = st.columns(2)
    r1.metric("Monthly 95% VaR", f"{var_95 * 100:.2f}%")
    r2.metric("Monthly 95% CVaR", f"{cvar_95 * 100:.2f}%")

    st.caption(
        "VaR estimates the 5th-percentile monthly return. CVaR estimates "
        "the average return in the observations at or below that threshold. "
        "Both are based on the illustrative sample series."
    )


# ==========================================================
# 5. INVESTMENT RESEARCH
# ==========================================================

elif page == "Investment Research":

    st.markdown('<div class="main-title">Investment Research</div>',
                unsafe_allow_html=True)
    st.markdown(
        '<div class="sub-title">Fundamental financial ratio analysis</div>',
        unsafe_allow_html=True
    )

    st.info(
        "Enter a company's financial figures to calculate selected "
        "fundamental ratios. This is an educational analysis tool, not "
        "investment advice."
    )

    with st.form("research_form"):
        company = st.text_input("Company Name", "Sample Company")
        col1, col2 = st.columns(2)

        revenue = col1.number_input(
            "Revenue ($)", min_value=0.0, value=1000000.0
        )
        net_income = col2.number_input(
            "Net Income ($)", value=150000.0
        )
        total_assets = col1.number_input(
            "Total Assets ($)", min_value=0.0, value=2000000.0
        )
        equity = col2.number_input(
            "Shareholders' Equity ($)", min_value=0.0, value=1000000.0
        )
        total_debt = col1.number_input(
            "Total Debt ($)", min_value=0.0, value=400000.0
        )
        operating_income = col2.number_input(
            "Operating Income ($)", value=200000.0
        )

        analyze = st.form_submit_button("Analyze Financial Ratios")

    if analyze:
        net_margin = net_income / revenue * 100 if revenue else 0
        roa = net_income / total_assets * 100 if total_assets else 0
        roe = net_income / equity * 100 if equity else 0
        debt_equity = total_debt / equity if equity else np.nan
        operating_margin = (
            operating_income / revenue * 100 if revenue else 0
        )

        st.markdown(f"### Financial Analysis: {company}")

        c1, c2, c3 = st.columns(3)
        c1.metric("Net Profit Margin", f"{net_margin:.2f}%")
        c2.metric("Return on Assets", f"{roa:.2f}%")
        c3.metric("Return on Equity", f"{roe:.2f}%")

        c4, c5 = st.columns(2)
        c4.metric(
            "Debt-to-Equity",
            f"{debt_equity:.2f}" if np.isfinite(debt_equity) else "N/A"
        )
        c5.metric("Operating Margin", f"{operating_margin:.2f}%")

        ratio_df = pd.DataFrame({
            "Ratio": [
                "Net Profit Margin",
                "Return on Assets",
                "Return on Equity",
                "Operating Margin"
            ],
            "Value (%)": [
                net_margin, roa, roe, operating_margin
            ]
        })

        fig = px.bar(
            ratio_df,
            x="Ratio",
            y="Value (%)",
            title="Fundamental Ratio Overview",
            text_auto=".2f"
        )
        st.plotly_chart(fig, use_container_width=True)

        st.dataframe(ratio_df, use_container_width=True, hide_index=True)

        st.caption(
            "Ratios depend on the accuracy and accounting definitions of "
            "the input figures. Compare companies within similar industries "
            "and reporting periods."
        )


# ==========================================================
# 6. REPORTS
# ==========================================================

elif page == "Reports":

    st.markdown('<div class="main-title">Reports & Exports</div>',
                unsafe_allow_html=True)
    st.markdown(
        '<div class="sub-title">Generate professional portfolio reports</div>',
        unsafe_allow_html=True
    )

    st.markdown("### Portfolio Summary")

    c1, c2, c3 = st.columns(3)
    c1.metric("Portfolio Value", money(total_value))
    c2.metric("Invested Capital", money(invested))
    c3.metric("Net Gain / Loss", money(gain))

    report_df = df[[
        "ticker", "company", "shares", "avg_cost",
        "current_price", "market_value", "gain_loss",
        "return_pct", "sector", "asset_class"
    ]].copy()

    st.dataframe(report_df, use_container_width=True, hide_index=True)

    st.markdown("### Download Reports")

    col1, col2, col3 = st.columns(3)

    with col1:
        st.download_button(
            "⬇ Download CSV",
            report_df.to_csv(index=False).encode("utf-8"),
            file_name="quantinvest_portfolio.csv",
            mime="text/csv",
            use_container_width=True
        )

    with col2:
        st.download_button(
            "⬇ Download Excel",
            make_excel(report_df),
            file_name="quantinvest_portfolio.xlsx",
            mime="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
            use_container_width=True
        )

    with col3:
        if PDF_AVAILABLE:
            pdf_data = make_pdf(
                df, total_value, invested, gain
            )
            st.download_button(
                "⬇ Download PDF",
                pdf_data,
                file_name="quantinvest_portfolio_report.pdf",
                mime="application/pdf",
                use_container_width=True
            )
        else:
            st.warning("Install reportlab to enable PDF reports.")


# ==========================================================
# 7. SETTINGS
# ==========================================================

elif page == "Settings":

    st.markdown('<div class="main-title">Settings & Data Management</div>',
                unsafe_allow_html=True)
    st.markdown(
        '<div class="sub-title">Manage your data and application preferences</div>',
        unsafe_allow_html=True
    )

    st.markdown("### Database Information")

    st.write(f"**Database:** `{DB_PATH.name}`")
    st.write(f"**Database location:** `{DB_PATH}`")
    st.write(f"**Holdings records:** {len(df)}")
    st.write(f"**Watchlist records:** {len(watch)}")

    st.success("Your existing database is connected.")

    st.markdown("### Download Database Backup")

    if DB_PATH.exists():
        st.download_button(
            "⬇ Download Database Backup",
            DB_PATH.read_bytes(),
            file_name="quantinvest_database_backup.db",
            mime="application/x-sqlite3"
        )

    st.divider()
    st.markdown("### Import Portfolio CSV")

    uploaded = st.file_uploader(
        "Upload a CSV containing ticker, company, shares, avg_cost and current_price",
        type=["csv"]
    )

    if uploaded is not None:
        try:
            import_df = pd.read_csv(uploaded)
            required_cols = [
                "ticker", "company", "shares",
                "avg_cost", "current_price"
            ]

            missing = [
                col for col in required_cols
                if col not in import_df.columns
            ]

            if missing:
                st.error("Missing columns: " + ", ".join(missing))
            else:
                st.dataframe(import_df, use_container_width=True)

                if st.button("Import and Replace Holdings"):
                    for col, default in {
                        "sector": "Unclassified",
                        "asset_class": "Equities"
                    }.items():
                        if col not in import_df.columns:
                            import_df[col] = default

                    save_holdings(import_df)
                    st.success("Portfolio imported successfully.")
                    st.rerun()

        except Exception as e:
            st.error(f"Could not read CSV: {e}")

    st.divider()
    st.markdown("### Application Information")

    st.write("**Application:** QuantInvest")
    st.write("**Platform:** Streamlit")
    st.write("**Database:** SQLite")
    st.write("**Analytics:** Pandas, NumPy, SciPy and Plotly")
    st.write("**Reporting:** CSV, Excel and PDF")
    st.write("**Market data:** Optional Yahoo Finance connection")

    st.caption(
        "Keep your database backup in a safe location. Importing a CSV "
        "replaces the current holdings records."
    )


# ---------------------- FOOTER ----------------------------

st.divider()
st.markdown(
    """
    <div style="text-align:center; color:#718096; font-size:12px;">
        QUANTINVEST | FINANCIAL INTELLIGENCE PLATFORM<br>
        Academic Project • Data analysis and educational research
    </div>
    """,
    unsafe_allow_html=True
)
