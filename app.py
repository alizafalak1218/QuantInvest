
import streamlit as st
import pandas as pd
import numpy as np
import sqlite3
import plotly.express as px
import plotly.graph_objects as go
import urllib.request
import json
import io
from pathlib import Path
from datetime import date, datetime, timedelta

# ============================================================
# QUANTINVEST | FINANCIAL INTELLIGENCE PLATFORM
# Fresh application: independent database, no old project data
# All stored financial values are in PKR.
# ============================================================

st.set_page_config(
    page_title="QuantInvest | Financial Intelligence",
    page_icon="📊",
    layout="wide",
    initial_sidebar_state="expanded"
)

APP_DIR = Path(__file__).resolve().parent
DB_PATH = APP_DIR / "quantinvest_final.db"
BASE_CURRENCY = "PKR"

# ------------------------------------------------------------
# INTERNATIONAL CURRENCY LIST
# ------------------------------------------------------------

CURRENCIES = {
    "AED": "UAE Dirham", "AFN": "Afghan Afghani",
    "ALL": "Albanian Lek", "AMD": "Armenian Dram",
    "ANG": "Netherlands Antillean Guilder", "AOA": "Angolan Kwanza",
    "ARS": "Argentine Peso", "AUD": "Australian Dollar",
    "AWG": "Aruban Florin", "AZN": "Azerbaijani Manat",
    "BAM": "Bosnia-Herzegovina Convertible Mark",
    "BBD": "Barbadian Dollar", "BDT": "Bangladeshi Taka",
    "BGN": "Bulgarian Lev", "BHD": "Bahraini Dinar",
    "BIF": "Burundian Franc", "BMD": "Bermudian Dollar",
    "BND": "Brunei Dollar", "BOB": "Bolivian Boliviano",
    "BRL": "Brazilian Real", "BSD": "Bahamian Dollar",
    "BTN": "Bhutanese Ngultrum", "BWP": "Botswana Pula",
    "BYN": "Belarusian Ruble", "BZD": "Belize Dollar",
    "CAD": "Canadian Dollar", "CDF": "Congolese Franc",
    "CHF": "Swiss Franc", "CLP": "Chilean Peso",
    "CNY": "Chinese Yuan", "COP": "Colombian Peso",
    "CRC": "Costa Rican Colón", "CUP": "Cuban Peso",
    "CVE": "Cape Verdean Escudo", "CZK": "Czech Koruna",
    "DJF": "Djiboutian Franc", "DKK": "Danish Krone",
    "DOP": "Dominican Peso", "DZD": "Algerian Dinar",
    "EGP": "Egyptian Pound", "ERN": "Eritrean Nakfa",
    "ETB": "Ethiopian Birr", "EUR": "Euro",
    "FJD": "Fijian Dollar", "FKP": "Falkland Islands Pound",
    "GBP": "British Pound", "GEL": "Georgian Lari",
    "GHS": "Ghanaian Cedi", "GIP": "Gibraltar Pound",
    "GMD": "Gambian Dalasi", "GNF": "Guinean Franc",
    "GTQ": "Guatemalan Quetzal", "GYD": "Guyanese Dollar",
    "HKD": "Hong Kong Dollar", "HNL": "Honduran Lempira",
    "HTG": "Haitian Gourde", "HUF": "Hungarian Forint",
    "IDR": "Indonesian Rupiah", "ILS": "Israeli New Shekel",
    "INR": "Indian Rupee", "IQD": "Iraqi Dinar",
    "IRR": "Iranian Rial", "ISK": "Icelandic Krona",
    "JMD": "Jamaican Dollar", "JOD": "Jordanian Dinar",
    "JPY": "Japanese Yen", "KES": "Kenyan Shilling",
    "KGS": "Kyrgyzstani Som", "KHR": "Cambodian Riel",
    "KMF": "Comorian Franc", "KPW": "North Korean Won",
    "KRW": "South Korean Won", "KWD": "Kuwaiti Dinar",
    "KYD": "Cayman Islands Dollar", "KZT": "Kazakhstani Tenge",
    "LAK": "Lao Kip", "LBP": "Lebanese Pound",
    "LKR": "Sri Lankan Rupee", "LRD": "Liberian Dollar",
    "LSL": "Lesotho Loti", "LYD": "Libyan Dinar",
    "MAD": "Moroccan Dirham", "MDL": "Moldovan Leu",
    "MGA": "Malagasy Ariary", "MKD": "Macedonian Denar",
    "MMK": "Myanmar Kyat", "MNT": "Mongolian Tugrik",
    "MOP": "Macanese Pataca", "MRU": "Mauritanian Ouguiya",
    "MUR": "Mauritian Rupee", "MVR": "Maldivian Rufiyaa",
    "MWK": "Malawian Kwacha", "MXN": "Mexican Peso",
    "MYR": "Malaysian Ringgit", "MZN": "Mozambican Metical",
    "NAD": "Namibian Dollar", "NGN": "Nigerian Naira",
    "NIO": "Nicaraguan Córdoba", "NOK": "Norwegian Krone",
    "NPR": "Nepalese Rupee", "NZD": "New Zealand Dollar",
    "OMR": "Omani Rial", "PAB": "Panamanian Balboa",
    "PEN": "Peruvian Sol", "PGK": "Papua New Guinean Kina",
    "PHP": "Philippine Peso", "PKR": "Pakistani Rupee",
    "PLN": "Polish Zloty", "PYG": "Paraguayan Guarani",
    "QAR": "Qatari Riyal", "RON": "Romanian Leu",
    "RSD": "Serbian Dinar", "RUB": "Russian Ruble",
    "RWF": "Rwandan Franc", "SAR": "Saudi Riyal",
    "SBD": "Solomon Islands Dollar", "SCR": "Seychellois Rupee",
    "SDG": "Sudanese Pound", "SEK": "Swedish Krona",
    "SGD": "Singapore Dollar", "SHP": "Saint Helena Pound",
    "SLE": "Sierra Leonean Leone", "SLL": "Sierra Leonean Leone",
    "SOS": "Somali Shilling", "SRD": "Surinamese Dollar",
    "SSP": "South Sudanese Pound", "STN": "São Tomé Dobra",
    "SYP": "Syrian Pound", "SZL": "Eswatini Lilangeni",
    "THB": "Thai Baht", "TJS": "Tajikistani Somoni",
    "TMT": "Turkmenistani Manat", "TND": "Tunisian Dinar",
    "TOP": "Tongan Paʻanga", "TRY": "Turkish Lira",
    "TTD": "Trinidad and Tobago Dollar", "TWD": "New Taiwan Dollar",
    "TZS": "Tanzanian Shilling", "UAH": "Ukrainian Hryvnia",
    "UGX": "Ugandan Shilling", "USD": "US Dollar",
    "UYU": "Uruguayan Peso", "UZS": "Uzbekistani Som",
    "VES": "Venezuelan Bolívar", "VND": "Vietnamese Dong",
    "VUV": "Vanuatu Vatu", "WST": "Samoan Tala",
    "XAF": "Central African CFA Franc",
    "XCD": "East Caribbean Dollar",
    "XOF": "West African CFA Franc",
    "XPF": "CFP Franc", "YER": "Yemeni Rial",
    "ZAR": "South African Rand", "ZMW": "Zambian Kwacha",
    "ZWL": "Zimbabwean Dollar"
}

# ------------------------------------------------------------
# DATABASE
# ------------------------------------------------------------

def get_connection():
    return sqlite3.connect(DB_PATH, check_same_thread=False)

def initialize_database():
    with get_connection() as con:
        cur = con.cursor()
        cur.execute("""
            CREATE TABLE IF NOT EXISTS projects (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                name TEXT NOT NULL,
                industry TEXT,
                investment REAL,
                revenue REAL,
                expenses REAL,
                growth REAL,
                discount_rate REAL,
                duration INTEGER,
                created_at TEXT
            )
        """)
        cur.execute("""
            CREATE TABLE IF NOT EXISTS holdings (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                asset TEXT NOT NULL,
                category TEXT,
                quantity REAL,
                purchase_price REAL,
                current_price REAL,
                created_at TEXT
            )
        """)
        cur.execute("""
            CREATE TABLE IF NOT EXISTS actuals (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                project_id INTEGER,
                record_date TEXT,
                income REAL,
                expenses REAL,
                notes TEXT
            )
        """)
        cur.execute("""
            CREATE TABLE IF NOT EXISTS cashflows (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                project_id INTEGER,
                period INTEGER,
                amount REAL
            )
        """)
        con.commit()

def read_table(table):
    with get_connection() as con:
        return pd.read_sql_query(f"SELECT * FROM {table}", con)

def execute_sql(query, values=()):
    with get_connection() as con:
        con.execute(query, values)
        con.commit()

initialize_database()

# ------------------------------------------------------------
# DEMONSTRATION DATA
# Clearly labelled sample records; only inserted into new DB.
# ------------------------------------------------------------

def seed_demo_data():
    with get_connection() as con:
        count = con.execute("SELECT COUNT(*) FROM projects").fetchone()[0]
        if count == 0:
            demo_projects = [
                ("Solar Energy Venture", "Energy", 5000000, 2400000,
                 1250000, 12, 15, 5, datetime.now().isoformat()),
                ("Retail Expansion", "Retail", 2500000, 1500000,
                 900000, 10, 14, 4, datetime.now().isoformat()),
                ("Technology Startup", "Technology", 4000000, 2200000,
                 1300000, 18, 16, 5, datetime.now().isoformat())
            ]
            con.executemany("""
                INSERT INTO projects
                (name,industry,investment,revenue,expenses,growth,
                 discount_rate,duration,created_at)
                VALUES (?,?,?,?,?,?,?,?,?)
            """, demo_projects)

        count = con.execute("SELECT COUNT(*) FROM holdings").fetchone()[0]
        if count == 0:
            demo_holdings = [
                ("Apple", "Equity", 10, 170, 190, datetime.now().isoformat()),
                ("Microsoft", "Equity", 8, 350, 410, datetime.now().isoformat()),
                ("Gold", "Commodity", 5, 20000, 22500, datetime.now().isoformat()),
                ("Government Bonds", "Fixed Income", 20, 1000, 1040,
                 datetime.now().isoformat())
            ]
            con.executemany("""
                INSERT INTO holdings
                (asset,category,quantity,purchase_price,current_price,created_at)
                VALUES (?,?,?,?,?,?)
            """, demo_holdings)
        con.commit()

seed_demo_data()

# ------------------------------------------------------------
# EXCHANGE RATES
# API provides units of selected currency per 1 PKR.
# No invented fallback exchange rates.
# ------------------------------------------------------------

@st.cache_data(ttl=3600, show_spinner=False)
def fetch_rates():
    url = "https://open.er-api.com/v6/latest/PKR"
    try:
        request = urllib.request.Request(
            url, headers={"User-Agent": "QuantInvest/1.0"}
        )
        with urllib.request.urlopen(request, timeout=8) as response:
            payload = json.loads(response.read().decode("utf-8"))
        if payload.get("result") == "success":
            return payload.get("rates", {}), payload.get("time_last_update_utc", "")
    except Exception:
        pass
    return {}, ""

rates, rate_timestamp = fetch_rates()

# ------------------------------------------------------------
# FINANCIAL FUNCTIONS
# ------------------------------------------------------------

def to_base(amount, currency):
    if currency == BASE_CURRENCY:
        return float(amount)
    rate = rates.get(currency)
    if not rate:
        return None
    return float(amount) / float(rate)

def from_base(amount):
    if selected_currency == BASE_CURRENCY:
        return float(amount)
    rate = rates.get(selected_currency)
    if not rate:
        return None
    return float(amount) * float(rate)

def money(amount):
    converted = from_base(amount)
    if converted is None:
        return f"Rate unavailable ({selected_currency})"
    return f"{selected_currency} {converted:,.2f}"

def display_amount(amount):
    """Convert a stored PKR amount into the selected display currency."""
    converted = from_base(amount)
    return float(converted) if converted is not None else np.nan

def display_frame(frame, columns):
    """Return a copy with selected financial columns in display currency."""
    result = frame.copy()
    for column in columns:
        if column in result.columns:
            result[column] = result[column].apply(display_amount)
    return result

def npv(rate, cashflows):
    return sum(cf / ((1 + rate) ** i) for i, cf in enumerate(cashflows))

def calculate_irr(cashflows):
    try:
        if not (any(x < 0 for x in cashflows)
                and any(x > 0 for x in cashflows)):
            return None
        low, high = -0.99, 10.0
        for _ in range(200):
            mid = (low + high) / 2
            value = npv(mid, cashflows)
            if abs(value) < 0.000001:
                return mid
            if value > 0:
                low = mid
            else:
                high = mid
        return mid
    except Exception:
        return None

def feasibility_metrics(investment, revenue, expenses, discount, years,
                        revenue_growth=0, expense_growth=0):
    """Appraisal using annual revenue/expense growth assumptions."""
    current_revenue = float(revenue)
    current_expenses = float(expenses)
    operating_flows = []
    for period in range(int(years)):
        if period > 0:
            current_revenue *= 1 + float(revenue_growth) / 100
            current_expenses *= 1 + float(expense_growth) / 100
        operating_flows.append(current_revenue - current_expenses)
    flows = [-float(investment)] + operating_flows
    project_npv = npv(float(discount) / 100, flows)
    irr = calculate_irr(flows)
    pi = (project_npv + float(investment)) / float(investment) if investment else 0
    cumulative = -float(investment)
    payback = None
    for period, cashflow in enumerate(operating_flows, start=1):
        previous = cumulative
        cumulative += cashflow
        if cumulative >= 0 and cashflow > 0:
            payback = period - 1 + (-previous / cashflow)
            break
    annual_profit = float(revenue) - float(expenses)
    return project_npv, irr, pi, payback, annual_profit

def discounted_payback_period(investment, operating_cashflows, discount_rate):
    """Interpolated period when discounted inflows recover initial investment."""
    rate = float(discount_rate) / 100
    cumulative = -float(investment)
    for period, cashflow in enumerate(operating_cashflows, start=1):
        discounted = float(cashflow) / ((1 + rate) ** period)
        previous = cumulative
        cumulative += discounted
        if cumulative >= 0 and discounted > 0:
            return period - 1 + max(0.0, min(1.0, -previous / discounted))
    return None

def build_cashflow_schedule(investment, revenue, expenses, revenue_growth,
                            expense_growth, discount_rate, years, start_year):
    """Annual forecast including initial investment and discounted/cumulative flows."""
    rows = [{
        "Period": 0, "Year": int(start_year) - 1,
        "Revenue": 0.0, "Expenses": 0.0, "Operating Cash Flow": 0.0,
        "Initial Investment": -float(investment),
        "Net Project Cash Flow": -float(investment),
        "Discount Factor": 1.0, "Discounted Cash Flow": -float(investment),
        "Cumulative Cash Flow": -float(investment),
        "Cumulative Discounted Cash Flow": -float(investment)
    }]
    rev, exp = float(revenue), float(expenses)
    cumulative, cumulative_discounted = -float(investment), -float(investment)
    rate = float(discount_rate) / 100
    operating_flows = []
    for period in range(1, int(years) + 1):
        if period > 1:
            rev *= 1 + float(revenue_growth) / 100
            exp *= 1 + float(expense_growth) / 100
        operating = rev - exp
        factor = 1 / ((1 + rate) ** period)
        discounted = operating * factor
        cumulative += operating
        cumulative_discounted += discounted
        operating_flows.append(operating)
        rows.append({
            "Period": period, "Year": int(start_year) + period - 1,
            "Revenue": rev, "Expenses": exp, "Operating Cash Flow": operating,
            "Initial Investment": 0.0, "Net Project Cash Flow": operating,
            "Discount Factor": factor, "Discounted Cash Flow": discounted,
            "Cumulative Cash Flow": cumulative,
            "Cumulative Discounted Cash Flow": cumulative_discounted
        })
    return pd.DataFrame(rows), operating_flows

def operating_break_even(annual_revenue, annual_expenses):
    """Break-even revenue assuming entered expenses are the cost base."""
    revenue, expenses = float(annual_revenue), float(annual_expenses)
    margin = (revenue - expenses) / revenue if revenue > 0 else None
    return expenses, margin

def style_chart(fig):
    fig.update_layout(
        template="plotly_dark" if st.session_state.theme == "Dark" else "plotly_white",
        paper_bgcolor="rgba(0,0,0,0)",
        plot_bgcolor="rgba(0,0,0,0)",
        font=dict(family="Arial", size=13),
        margin=dict(l=20, r=20, t=45, b=20),
        legend_title_text=""
    )
    return fig

# ------------------------------------------------------------
# VISUAL DESIGN
# ------------------------------------------------------------

if "theme" not in st.session_state:
    st.session_state.theme = "Dark"

dark = st.session_state.theme == "Dark"
bg = "#0B1220" if dark else "#F3F6FC"
panel = "#131F33" if dark else "#FFFFFF"
text_color = "#F1F5F9" if dark else "#172033"
muted = "#9BAAC0" if dark else "#667085"

st.markdown(f"""
<style>
.stApp {{
    background: {bg};
    color: {text_color};
}}
[data-testid="stSidebar"] {{
    background: {panel};
    border-right: 1px solid {"#26364D" if dark else "#E4E9F2"};
}}
h1, h2, h3 {{
    color: {text_color} !important;
    font-weight: 750 !important;
}}
p, label, span, div {{
    font-family: Arial, sans-serif;
}}
div[data-testid="stMetric"] {{
    background: {panel};
    border: 1px solid {"#26364D" if dark else "#E4E9F2"};
    border-radius: 13px;
    padding: 13px 14px;
    min-width: 0;
}}
div[data-testid="stMetricValue"] {{
    color: {text_color} !important;
    font-weight: 750;
    font-size: clamp(0.95rem, 1.55vw, 1.45rem) !important;
    line-height: 1.25;
    overflow-wrap: anywhere;
    white-space: normal;
}}
div[data-testid="stMetricLabel"] {{
    color: {text_color} !important;
    font-weight: 650 !important;
}}
[data-testid="stSidebar"] [data-testid="stMarkdownContainer"],
[data-testid="stSidebar"] label,
[data-testid="stSidebar"] p,
[data-testid="stSidebar"] span {{
    color: {"#F1F5F9" if dark else "#172033"} !important;
    opacity: 1 !important;
}}
[data-testid="stSidebar"] [role="radiogroup"] label,
[data-testid="stSidebar"] [role="radiogroup"] label p {{
    color: {"#F1F5F9" if dark else "#172033"} !important;
    font-weight: 600 !important;
}}
.stButton > button {{
    border-radius: 9px;
    font-weight: 650;
    min-height: 42px;
}}
div[data-testid="stDataFrame"] {{
    border: 1px solid {"#26364D" if dark else "#E4E9F2"};
    border-radius: 10px;
}}
.small-muted {{
    color: {muted};
    font-size: 13px;
}}
.hero {{
    padding: 22px 24px;
    border-radius: 16px;
    background: linear-gradient(115deg, #142B4D, #263D68, #174A59);
    color: white;
    margin-bottom: 18px;
}}
.hero h1 {{ color: white !important; margin-bottom: 4px; }}
.hero p {{ color: #D6E4F5; margin: 0; }}

/* High-contrast dashboard and reliable KPI wrapping */
[data-testid="stSidebar"] ,
[data-testid="stSidebar"] * {{
    color: #F1F5F9 !important;
    opacity: 1 !important;
}}
[data-testid="stSidebar"] [data-testid="stMarkdownContainer"] p,
[data-testid="stSidebar"] [data-testid="stCaptionContainer"] p,
[data-testid="stSidebar"] [data-testid="stRadio"] label,
[data-testid="stSidebar"] [data-testid="stRadio"] label p,
[data-testid="stSidebar"] [data-testid="stSelectbox"] label,
[data-testid="stSidebar"] [data-testid="stWidgetLabel"] p {{
    color: #EAF1FB !important;
    opacity: 1 !important;
    font-weight: 600 !important;
}}
[data-testid="stSidebar"] [data-testid="stRadio"] label p {{
    font-size: 0.96rem !important;
}}
[data-testid="stMetric"] {{
    min-width: 0 !important;
    overflow: visible !important;
}}
[data-testid="stMetricLabel"],
[data-testid="stMetricLabel"] * {{
    color: #C8D5E6 !important;
    opacity: 1 !important;
    font-size: 0.88rem !important;
    font-weight: 650 !important;
    line-height: 1.25 !important;
    white-space: normal !important;
}}
[data-testid="stMetricValue"],
[data-testid="stMetricValue"] *,
[data-testid="stMetricValue"] p {{
    color: #F8FAFC !important;
    font-size: clamp(0.88rem, 1.05vw, 1.12rem) !important;
    font-weight: 750 !important;
    line-height: 1.3 !important;
    letter-spacing: -0.025em !important;
    white-space: normal !important;
    overflow: visible !important;
    text-overflow: clip !important;
    overflow-wrap: anywhere !important;
    word-break: normal !important;
}}
[data-testid="stMetric"] [data-testid="stMetricValue"] {{
    display: block !important;
    width: 100% !important;
}}
[data-testid="stCaptionContainer"] p,
.stCaption {{
    color: #AEBBD0 !important;
    opacity: 1 !important;
}}
[data-testid="stToolbar"] {{
    background: transparent !important;
}}

</style>
""", unsafe_allow_html=True)

# ------------------------------------------------------------
# SIDEBAR
# ------------------------------------------------------------

with st.sidebar:
    st.markdown("## 📊 QuantInvest")
    st.caption("Financial Intelligence Platform")
    st.divider()

    page = st.radio(
        "WORKSPACE",
        [
            "Executive Dashboard",
            "Business Feasibility",
            "Cash Flow Forecast",
            "Scenario & Sensitivity",
            "Investment Comparison",
            "Portfolio Management",
            "Project Performance",
            "Financial Reports",
            "Settings"
        ]
    )

    st.divider()
    st.markdown("### 🌍 Display Currency")

    priority_currencies = [
        "PKR", "USD", "AED", "SAR", "QAR", "KWD", "BHD", "OMR",
        "GBP", "EUR", "INR", "CNY", "CAD", "AUD", "JPY"
    ]
    currency_options = priority_currencies + sorted(
        code for code in CURRENCIES if code not in priority_currencies
    )
    selected_currency = st.selectbox(
        "Choose currency",
        currency_options,
        index=currency_options.index("PKR"),
        format_func=lambda code: f"{code} — {CURRENCIES[code]}",
        key="currency_selector"
    )

    if selected_currency != "PKR" and selected_currency not in rates:
        st.warning(
            "A live exchange rate for this currency is currently unavailable. "
            "Displayed conversions are disabled until a rate is available."
        )
    elif rate_timestamp:
        st.caption(f"Rate data updated: {rate_timestamp}")

    st.divider()
    st.session_state.theme = st.selectbox(
        "Appearance", ["Dark", "Light"],
        index=0 if st.session_state.theme == "Dark" else 1
    )
    st.caption("QuantInvest | Demo Edition")

# ------------------------------------------------------------
# LOAD DATA
# ------------------------------------------------------------

projects = read_table("projects")
holdings = read_table("holdings")
actuals = read_table("actuals")

total_investment = projects["investment"].sum() if not projects.empty else 0
total_revenue = projects["revenue"].sum() if not projects.empty else 0
total_expenses = projects["expenses"].sum() if not projects.empty else 0
total_profit = total_revenue - total_expenses

portfolio_value = (
    (holdings["quantity"] * holdings["current_price"]).sum()
    if not holdings.empty else 0
)
portfolio_cost = (
    (holdings["quantity"] * holdings["purchase_price"]).sum()
    if not holdings.empty else 0
)
portfolio_gain = portfolio_value - portfolio_cost

# ------------------------------------------------------------
# PAGE HEADER
# ------------------------------------------------------------

st.markdown("""
<div class="hero">
    <h1>QuantInvest</h1>
    <p>Integrated Business Investment & Portfolio Intelligence System</p>
</div>
""", unsafe_allow_html=True)

st.caption(
    f"Workspace: {page}  |  All displayed financial amounts: {selected_currency}"
)

# ============================================================
# 1. EXECUTIVE DASHBOARD
# ============================================================

if page == "Executive Dashboard":
    st.subheader("Executive Overview")
    st.caption("A consolidated view of projects, investments and portfolio performance.")

    c1, c2, c3, c4 = st.columns(4)
    c1.metric("Total Project Investment", money(total_investment))
    c2.metric("Projected Revenue", money(total_revenue))
    c3.metric("Projected Net Profit", money(total_profit))
    c4.metric("Portfolio Value", money(portfolio_value))

    c5, c6, c7 = st.columns(3)
    c5.metric("Portfolio Gain / Loss", money(portfolio_gain))
    c6.metric("Active Projects", len(projects))
    c7.metric("Portfolio Assets", len(holdings))

    st.divider()
    left, right = st.columns(2)

    with left:
        st.markdown("#### Project Investment Allocation")
        if not projects.empty:
            chart_projects = display_frame(projects, ["investment"])
            if chart_projects["investment"].notna().all():
                fig = px.pie(
                    chart_projects, names="name", values="investment",
                    hole=0.55, title=f"Investment distribution ({selected_currency})"
                )
                st.plotly_chart(style_chart(fig), use_container_width=True)
            else:
                st.warning("Chart conversion is unavailable for this currency.")
        else:
            st.info("Add a project to see investment allocation.")

    with right:
        st.markdown("#### Project Revenue vs Expenses")
        if not projects.empty:
            chart_projects = display_frame(projects, ["revenue", "expenses"])
            if chart_projects[["revenue", "expenses"]].notna().all().all():
                chart_data = chart_projects.melt(
                    id_vars="name",
                    value_vars=["revenue", "expenses"],
                    var_name="Metric", value_name="Amount"
                )
                fig = px.bar(
                    chart_data, x="name", y="Amount", color="Metric",
                    barmode="group",
                    title=f"Projected financial performance ({selected_currency})"
                )
                st.plotly_chart(style_chart(fig), use_container_width=True)
            else:
                st.warning("Chart conversion is unavailable for this currency.")
        else:
            st.info("Project data will appear here.")

    st.markdown("#### Project Summary")
    if not projects.empty:
        display = projects[[
            "name", "industry", "investment", "revenue", "expenses"
        ]].copy()
        for col in ["investment", "revenue", "expenses"]:
            display[col] = display[col].apply(money)
        st.dataframe(display, use_container_width=True, hide_index=True)

    st.info(
        "Demonstration data is included so you can preview the dashboard. "
        "Replace it with your own project and portfolio records."
    )

# ============================================================
# 2. BUSINESS FEASIBILITY ANALYZER
# ============================================================

elif page == "Business Feasibility":
    st.subheader("Business Feasibility Analyzer")
    st.write("Evaluate a business idea using core investment appraisal methods.")

    with st.form("feasibility_form"):
        name = st.text_input("Business / Project Name")
        industry = st.selectbox(
            "Industry",
            ["Technology", "Energy", "Retail", "Manufacturing",
             "Real Estate", "Healthcare", "Agriculture", "Other"]
        )
        a, b = st.columns(2)
        investment_input = a.number_input(
            f"Initial Investment ({selected_currency})",
            min_value=0.0, value=100000.0, step=1000.0
        )
        revenue_input = b.number_input(
            f"Expected Annual Revenue ({selected_currency})",
            min_value=0.0, value=80000.0, step=1000.0
        )
        c, d, e = st.columns(3)
        expenses_input = c.number_input(
            f"Annual Expenses ({selected_currency})",
            min_value=0.0, value=40000.0, step=1000.0
        )
        growth = d.number_input("Annual Revenue Growth (%)", 0.0, 100.0, 10.0)
        discount = e.number_input("Discount Rate (%)", 0.0, 100.0, 12.0)
        years = st.slider("Project Duration (years)", 1, 20, 5)

        submitted = st.form_submit_button("Calculate Feasibility", type="primary")

    if submitted:
        investment = to_base(investment_input, selected_currency)
        revenue = to_base(revenue_input, selected_currency)
        expenses = to_base(expenses_input, selected_currency)

        if not name.strip():
            st.error("Please enter a project name.")
        elif None in (investment, revenue, expenses):
            st.error("Cannot calculate: live conversion rate is unavailable.")
        elif investment <= 0:
            st.error("Initial investment must be greater than zero.")
        else:
            result = feasibility_metrics(
                investment, revenue, expenses, discount, years,
                growth, 0
            )
            project_npv, irr, pi, payback, annual_profit = result

            execute_sql("""
                INSERT INTO projects
                (name,industry,investment,revenue,expenses,growth,
                 discount_rate,duration,created_at)
                VALUES (?,?,?,?,?,?,?,?,?)
            """, (
                name.strip(), industry, investment, revenue, expenses,
                growth, discount, years, datetime.now().isoformat()
            ))

            st.success("Feasibility analysis calculated and project saved.")
            x1, x2, x3, x4 = st.columns(4)
            x1.metric("NPV", money(project_npv))
            x2.metric("IRR", f"{irr * 100:.2f}%" if irr is not None else "N/A")
            x3.metric("Profitability Index", f"{pi:.2f}")
            x4.metric(
                "Payback Period",
                f"{payback:.2f} years" if payback is not None else "N/A"
            )
            st.metric("Estimated Annual Operating Profit", money(annual_profit))
            be_revenue, op_margin = operating_break_even(revenue, expenses)
            be1, be2 = st.columns(2)
            be1.metric("Operating Break-Even Revenue / Year", money(be_revenue))
            be2.metric(
                "Operating Margin",
                f"{op_margin * 100:.2f}%" if op_margin is not None else "N/A"
            )
            st.caption(
                "Break-even treats entered annual expenses as the cost threshold "
                "to cover; fixed and variable costs are not separated."
            )

            if project_npv > 0 and irr is not None and irr * 100 > discount:
                st.success("The project passes these selected financial tests.")
            else:
                st.warning(
                    "The project does not pass all selected financial tests. "
                    "Review the assumptions before making a decision."
                )

            st.caption(
                "NPV and IRR apply the saved annual revenue-growth assumption while "
                "holding annual expenses constant. Taxes, working capital, depreciation, "
                "financing structure and terminal value are not included."
            )

    st.divider()
    st.markdown("#### Saved Projects")
    if not projects.empty:
        saved_display = projects[[
            "id", "name", "industry", "investment", "revenue",
            "expenses", "duration"
        ]].copy()
        for col in ["investment", "revenue", "expenses"]:
            saved_display[col] = saved_display[col].apply(money)
        st.dataframe(saved_display, use_container_width=True, hide_index=True)

# ============================================================
# 3. CASH FLOW FORECASTING
# ============================================================

elif page == "Cash Flow Forecast":
    st.subheader("Cash Flow Forecasting")
    if projects.empty:
        st.info("Create a project in Business Feasibility first.")
    else:
        project_name = st.selectbox("Select project", projects["name"].tolist())
        project = projects[projects["name"] == project_name].iloc[0]

        start_year = st.number_input(
            "Forecast starting year", min_value=2020,
            max_value=2100, value=date.today().year
        )
        periods = st.slider(
            "Forecast periods", 1, 20, max(1, min(20, int(project["duration"])))
        )
        growth_rate = st.slider(
            "Revenue growth assumption (%)", -50, 100,
            max(-50, min(100, int(project["growth"])))
        )
        expense_growth = st.slider("Expense growth assumption (%)", -50, 100, 5)

        forecast, operating_flows = build_cashflow_schedule(
            project["investment"], project["revenue"], project["expenses"],
            growth_rate, expense_growth, project["discount_rate"],
            periods, int(start_year)
        )
        forecast_npv = float(forecast["Discounted Cash Flow"].sum())
        forecast_irr = calculate_irr(
            [-float(project["investment"])] + operating_flows
        )
        discounted_pb = discounted_payback_period(
            project["investment"], operating_flows, project["discount_rate"]
        )
        simple_pb = None
        running_cash = -float(project["investment"])
        for period, cashflow in enumerate(operating_flows, start=1):
            previous_cash = running_cash
            running_cash += cashflow
            if running_cash >= 0 and cashflow > 0:
                simple_pb = period - 1 + (-previous_cash / cashflow)
                break

        forecast_display = display_frame(
            forecast, [
                "Revenue", "Expenses", "Operating Cash Flow",
                "Initial Investment", "Net Project Cash Flow",
                "Discounted Cash Flow", "Cumulative Cash Flow",
                "Cumulative Discounted Cash Flow"
            ]
        )
        st.dataframe(
            forecast_display.style.format({
                col: "{:,.2f}" for col in forecast_display.columns
                if col not in ["Period", "Year"]
            }),
            use_container_width=True,
            hide_index=True
        )

        st.markdown("#### Forecast Appraisal")
        f1, f2, f3, f4 = st.columns(4)
        f1.metric("Forecast NPV", money(forecast_npv))
        f2.metric(
            "Forecast IRR",
            f"{forecast_irr * 100:.2f}%" if forecast_irr is not None else "N/A"
        )
        f3.metric(
            "Simple Payback",
            f"{simple_pb:.2f} years" if simple_pb is not None else "Not recovered"
        )
        f4.metric(
            "Discounted Payback",
            f"{discounted_pb:.2f} years" if discounted_pb is not None else "Not recovered"
        )
        be_revenue, op_margin = operating_break_even(
            project["revenue"], project["expenses"]
        )
        b1, b2 = st.columns(2)
        b1.metric("Operating Break-Even Revenue / Year", money(be_revenue))
        b2.metric(
            "Operating Margin",
            f"{op_margin * 100:.2f}%" if op_margin is not None else "N/A"
        )
        st.caption(
            "Break-even assumes the entered annual expenses are the cost threshold "
            "to cover. Fixed and variable costs are not separately modelled."
        )

        fig = go.Figure()
        fig.add_trace(go.Scatter(
            x=forecast_display["Year"], y=forecast_display["Revenue"],
            name="Revenue", mode="lines+markers"
        ))
        fig.add_trace(go.Scatter(
            x=forecast_display["Year"], y=forecast_display["Expenses"],
            name="Expenses", mode="lines+markers"
        ))
        fig.add_trace(go.Bar(
            x=forecast_display["Year"], y=forecast_display["Net Project Cash Flow"],
            name="Net Project Cash Flow", opacity=0.45
        ))
        fig.update_layout(title=f"Projected Cash Flow ({selected_currency})")
        st.plotly_chart(style_chart(fig), use_container_width=True)

        recovery_display = display_frame(
            forecast,
            ["Cumulative Cash Flow", "Cumulative Discounted Cash Flow"]
        )
        recovery_fig = go.Figure()
        recovery_fig.add_trace(go.Scatter(
            x=forecast["Period"], y=recovery_display["Cumulative Cash Flow"],
            name="Cumulative Cash Flow", mode="lines+markers"
        ))
        recovery_fig.add_trace(go.Scatter(
            x=forecast["Period"],
            y=recovery_display["Cumulative Discounted Cash Flow"],
            name="Cumulative Discounted Cash Flow", mode="lines+markers"
        ))
        recovery_fig.add_hline(y=0, line_dash="dash")
        recovery_fig.update_layout(
            title=f"Investment Recovery Profile ({selected_currency})",
            xaxis_title="Period"
        )
        st.plotly_chart(style_chart(recovery_fig), use_container_width=True)

        st.metric(
            "Total Forecast Operating Cash Flow",
            money(sum(operating_flows))
        )
        csv_forecast = forecast_display.copy()
        csv_forecast["Discount Factor"] = forecast["Discount Factor"]
        csv_forecast["Currency"] = selected_currency
        st.download_button(
            "Download Forecast CSV",
            csv_forecast.to_csv(index=False).encode("utf-8"),
            file_name="quantinvest_detailed_cashflow_forecast.csv",
            mime="text/csv"
        )

# ============================================================
# 4. SCENARIO & SENSITIVITY ANALYSIS
# ============================================================

elif page == "Scenario & Sensitivity":
    st.subheader("Scenario & Sensitivity Analysis")
    if projects.empty:
        st.info("Create a project first.")
    else:
        selected = st.selectbox("Select project", projects["name"].tolist())
        project = projects[projects["name"] == selected].iloc[0]

        base_revenue = float(project["revenue"])
        base_expenses = float(project["expenses"])
        investment = float(project["investment"])
        years = int(project["duration"])
        discount = float(project["discount_rate"]) / 100

        scenarios = [
            ("Optimistic", 1.20, 1.05),
            ("Base Case", 1.00, 1.00),
            ("Pessimistic", 0.80, 1.15)
        ]

        results = []
        for label, revenue_factor, expense_factor in scenarios:
            profit = base_revenue * revenue_factor - base_expenses * expense_factor
            flows = [-investment] + [profit] * years
            results.append({
                "Scenario": label,
                "Revenue": base_revenue * revenue_factor,
                "Expenses": base_expenses * expense_factor,
                "Annual Profit": profit,
                "NPV": npv(discount, flows)
            })

        scenario_df = pd.DataFrame(results)
        scenario_display = display_frame(
            scenario_df, ["Revenue", "Expenses", "Annual Profit", "NPV"]
        )
        st.markdown("#### Scenario Comparison")
        st.dataframe(
            scenario_display.style.format({
                "Revenue": "{:,.2f}", "Expenses": "{:,.2f}",
                "Annual Profit": "{:,.2f}", "NPV": "{:,.2f}"
            }),
            use_container_width=True, hide_index=True
        )

        fig = px.bar(
            scenario_display, x="Scenario", y="NPV", color="Scenario",
            title=f"NPV under different scenarios ({selected_currency})"
        )
        st.plotly_chart(style_chart(fig), use_container_width=True)

        st.markdown("#### Revenue Sensitivity")
        changes = [-30, -20, -10, 0, 10, 20, 30]
        sensitivity = []
        for change in changes:
            adjusted_revenue = base_revenue * (1 + change / 100)
            profit = adjusted_revenue - base_expenses
            sensitivity.append({
                "Revenue Change (%)": change,
                "NPV": npv(discount, [-investment] + [profit] * years)
            })

        sens_df = display_frame(pd.DataFrame(sensitivity), ["NPV"])
        fig = px.line(
            sens_df, x="Revenue Change (%)", y="NPV",
            markers=True,
            title=f"Impact of revenue changes on NPV ({selected_currency})"
        )
        st.plotly_chart(style_chart(fig), use_container_width=True)

# ============================================================
# 5. INVESTMENT COMPARISON
# ============================================================

elif page == "Investment Comparison":
    st.subheader("Investment Comparison")
    if len(projects) < 2:
        st.info("Add at least two projects to compare investment opportunities.")
    else:
        chosen = st.multiselect(
            "Choose projects to compare",
            projects["name"].tolist(),
            default=projects["name"].tolist()[:2]
        )

        comparison = projects[projects["name"].isin(chosen)].copy()
        if not comparison.empty:
            comparison["Annual Profit"] = (
                comparison["revenue"] - comparison["expenses"]
            )
            comparison["NPV"] = comparison.apply(
                lambda r: feasibility_metrics(
                    r["investment"], r["revenue"], r["expenses"],
                    r["discount_rate"], int(r["duration"]),
                    r["growth"], 0
                )[0], axis=1
            )
            comparison["Profitability Index"] = (
                comparison["NPV"] + comparison["investment"]
            ) / comparison["investment"].replace(0, np.nan)
            comparison["IRR"] = comparison.apply(
                lambda r: calculate_irr(
                    [-float(r["investment"])] + build_cashflow_schedule(
                        r["investment"], r["revenue"], r["expenses"],
                        r["growth"], 0, r["discount_rate"],
                        int(r["duration"]), 1
                    )[1]
                ), axis=1
            )
            comparison["Simple Payback"] = comparison.apply(
                lambda r: (
                    feasibility_metrics(
                        r["investment"], r["revenue"], r["expenses"],
                        r["discount_rate"], int(r["duration"]),
                        r["growth"], 0
                    )[3]
                ), axis=1
            )
            comparison["Discounted Payback"] = comparison.apply(
                lambda r: discounted_payback_period(
                    r["investment"],
                    build_cashflow_schedule(
                        r["investment"], r["revenue"], r["expenses"],
                        r["growth"], 0, r["discount_rate"],
                        int(r["duration"]), 1
                    )[1],
                    r["discount_rate"]
                ), axis=1
            )
            comparison["Break-Even Revenue"] = comparison["expenses"]
            comparison["Operating Margin"] = comparison.apply(
                lambda r: (
                    (r["revenue"] - r["expenses"]) / r["revenue"]
                    if r["revenue"] > 0 else np.nan
                ), axis=1
            )
            comparison["NPV Rank"] = comparison["NPV"].rank(
                ascending=False, method="min"
            ).astype(int)

            display = comparison[[
                "name", "investment", "revenue", "expenses",
                "Annual Profit", "NPV", "IRR", "Profitability Index",
                "Simple Payback", "Discounted Payback",
                "Break-Even Revenue", "Operating Margin", "NPV Rank"
            ]].copy()

            for col in [
                "investment", "revenue", "expenses", "Annual Profit", "NPV"
            ]:
                display[col] = display[col].apply(money)

            display["Profitability Index"] = comparison[
                "Profitability Index"
            ].map(lambda x: f"{x:.2f}" if pd.notna(x) else "N/A")
            display["IRR"] = comparison["IRR"].map(
                lambda x: f"{x * 100:.2f}%" if pd.notna(x) else "N/A"
            )
            for col in ["Simple Payback", "Discounted Payback"]:
                display[col] = comparison[col].map(
                    lambda x: f"{x:.2f} years" if pd.notna(x) else "Not recovered"
                )
            display["Break-Even Revenue"] = comparison[
                "Break-Even Revenue"
            ].apply(money)
            display["Operating Margin"] = comparison["Operating Margin"].map(
                lambda x: f"{x * 100:.2f}%" if pd.notna(x) else "N/A"
            )

            st.dataframe(display, use_container_width=True, hide_index=True)
            st.caption(
                "Comparison uses each project's saved revenue-growth assumption and "
                "holds annual expenses constant. Break-even revenue assumes annual "
                "expenses are the cost threshold."
            )

            comparison_display = display_frame(
                comparison,
                ["investment", "revenue", "expenses", "Annual Profit", "NPV",
                 "Break-Even Revenue"]
            )
            fig = px.bar(
                comparison_display, x="name", y="NPV", color="name",
                title=f"Project NPV comparison ({selected_currency})"
            )
            st.plotly_chart(style_chart(fig), use_container_width=True)

            csv_comparison = comparison_display.copy()
            csv_comparison["IRR (%)"] = comparison["IRR"] * 100
            csv_comparison["Operating Margin (%)"] = comparison["Operating Margin"] * 100
            csv_comparison["Currency"] = selected_currency
            st.download_button(
                "Download Comparison Report (CSV)",
                csv_comparison.to_csv(index=False).encode("utf-8"),
                file_name="quantinvest_comparison_report.csv",
                mime="text/csv"
            )

# ============================================================
# 6. PORTFOLIO MANAGEMENT
# ============================================================

elif page == "Portfolio Management":
    st.subheader("Portfolio Management")
    st.write("Record and monitor investment holdings.")

    with st.form("holding_form"):
        st.markdown("#### Add Portfolio Asset")
        asset = st.text_input("Asset name")
        category = st.selectbox(
            "Asset category",
            ["Equity", "Fixed Income", "Commodity", "Fund",
             "Real Estate", "Cash", "Other"]
        )
        q1, q2, q3 = st.columns(3)
        quantity = q1.number_input("Quantity / Units", min_value=0.0, value=1.0)
        purchase = q2.number_input(
            f"Purchase price ({selected_currency})", min_value=0.0, value=100.0
        )
        current = q3.number_input(
            f"Current price ({selected_currency})", min_value=0.0, value=110.0
        )
        add_asset = st.form_submit_button("Add Asset", type="primary")

    if add_asset:
        p_base = to_base(purchase, selected_currency)
        c_base = to_base(current, selected_currency)
        if not asset.strip():
            st.error("Enter an asset name.")
        elif quantity <= 0 or purchase <= 0 or current <= 0:
            st.error("Quantity, purchase price and current price must be greater than zero.")
        elif p_base is None or c_base is None:
            st.error("Exchange rate unavailable. Asset was not saved.")
        else:
            execute_sql("""
                INSERT INTO holdings
                (asset,category,quantity,purchase_price,current_price,created_at)
                VALUES (?,?,?,?,?,?)
            """, (
                asset.strip(), category, quantity, p_base, c_base,
                datetime.now().isoformat()
            ))
            st.success("Asset added to portfolio.")
            st.rerun()

    holdings = read_table("holdings")
    if not holdings.empty:
        holdings["Cost Value"] = holdings["quantity"] * holdings["purchase_price"]
        holdings["Market Value"] = holdings["quantity"] * holdings["current_price"]
        holdings["Gain / Loss"] = holdings["Market Value"] - holdings["Cost Value"]

        pc1, pc2, pc3 = st.columns(3)
        pc1.metric("Portfolio Cost", money(holdings["Cost Value"].sum()))
        pc2.metric("Market Value", money(holdings["Market Value"].sum()))
        pc3.metric("Unrealized Gain / Loss", money(holdings["Gain / Loss"].sum()))

        portfolio_chart = display_frame(holdings, ["Market Value"])
        if portfolio_chart["Market Value"].notna().all():
            chart = px.pie(
                portfolio_chart, names="asset", values="Market Value",
                hole=0.5, title=f"Portfolio allocation ({selected_currency})"
            )
            st.plotly_chart(style_chart(chart), use_container_width=True)
        else:
            st.warning("Portfolio chart conversion is unavailable for this currency.")

        show = holdings[[
            "id", "asset", "category", "quantity",
            "Cost Value", "Market Value", "Gain / Loss"
        ]].copy()
        for col in ["Cost Value", "Market Value", "Gain / Loss"]:
            show[col] = show[col].apply(money)
        st.dataframe(show, use_container_width=True, hide_index=True)

        delete_id = st.number_input(
            "Asset ID to delete", min_value=0, step=1, value=0
        )
        if st.button("Delete Selected Asset"):
            if delete_id in holdings["id"].tolist():
                execute_sql("DELETE FROM holdings WHERE id=?", (int(delete_id),))
                st.success("Asset deleted.")
                st.rerun()
            else:
                st.error("Enter a valid asset ID.")

# ============================================================
# 7. PROJECT PERFORMANCE TRACKING
# ============================================================

elif page == "Project Performance":
    st.subheader("Project Performance Tracking")
    if projects.empty:
        st.info("Create a project first.")
    else:
        selected = st.selectbox("Choose project", projects["name"].tolist())
        project = projects[projects["name"] == selected].iloc[0]

        st.markdown("#### Record Actual Performance")
        with st.form("actual_form"):
            record_date = st.date_input("Record date", value=date.today())
            income_input = st.number_input(
                f"Actual income ({selected_currency})", min_value=0.0, value=0.0
            )
            expense_input = st.number_input(
                f"Actual expenses ({selected_currency})", min_value=0.0, value=0.0
            )
            notes = st.text_input("Notes")
            save_actual = st.form_submit_button("Save Actual Record")

        if save_actual:
            income_base = to_base(income_input, selected_currency)
            expense_base = to_base(expense_input, selected_currency)
            if income_base is None or expense_base is None:
                st.error("Exchange rate unavailable. Record was not saved.")
            else:
                execute_sql("""
                    INSERT INTO actuals
                    (project_id,record_date,income,expenses,notes)
                    VALUES (?,?,?,?,?)
                """, (
                    int(project["id"]), record_date.isoformat(),
                    income_base, expense_base, notes
                ))
                st.success("Actual performance record saved.")
                st.rerun()

        records = read_table("actuals")
        records = records[records["project_id"] == project["id"]]

        actual_income = records["income"].sum() if not records.empty else 0
        actual_expenses = records["expenses"].sum() if not records.empty else 0

        a, b, c = st.columns(3)
        a.metric("Actual Income", money(actual_income))
        b.metric("Actual Expenses", money(actual_expenses))
        c.metric("Actual Net Result", money(actual_income - actual_expenses))

        comparison = pd.DataFrame({
            "Metric": ["Income", "Expenses"],
            "Projected": [project["revenue"], project["expenses"]],
            "Actual": [actual_income, actual_expenses]
        })
        comparison_display = display_frame(comparison, ["Projected", "Actual"])
        st.markdown("#### Projected vs Actual")
        fig = px.bar(
            comparison_display.melt(
                id_vars="Metric", var_name="Type", value_name="Amount"
            ),
            x="Metric", y="Amount", color="Type",
            barmode="group",
            title=f"Projected vs actual performance ({selected_currency})"
        )
        st.plotly_chart(style_chart(fig), use_container_width=True)

        if not records.empty:
            display = records.copy()
            display["income"] = display["income"].apply(money)
            display["expenses"] = display["expenses"].apply(money)
            st.dataframe(display, use_container_width=True, hide_index=True)

# ============================================================
# 8. FINANCIAL REPORTS
# ============================================================

elif page == "Financial Reports":
    st.subheader("Financial Reports")
    st.write(
        "A consolidated reporting workspace for project appraisal, "
        "cash-flow outlook, portfolio position and actual performance."
    )

    projects = read_table("projects")
    holdings = read_table("holdings")
    actuals = read_table("actuals")

    project_investment = float(projects["investment"].sum()) if not projects.empty else 0.0
    project_revenue = float(projects["revenue"].sum()) if not projects.empty else 0.0
    project_expenses = float(projects["expenses"].sum()) if not projects.empty else 0.0
    project_profit = project_revenue - project_expenses

    if not holdings.empty:
        holdings_report = holdings.copy()
        holdings_report["Cost Value"] = holdings_report["quantity"] * holdings_report["purchase_price"]
        holdings_report["Market Value"] = holdings_report["quantity"] * holdings_report["current_price"]
        holdings_report["Gain / Loss"] = holdings_report["Market Value"] - holdings_report["Cost Value"]
        portfolio_cost_report = float(holdings_report["Cost Value"].sum())
        portfolio_value_report = float(holdings_report["Market Value"].sum())
        portfolio_gain_report = portfolio_value_report - portfolio_cost_report
    else:
        holdings_report = pd.DataFrame()
        portfolio_cost_report = portfolio_value_report = portfolio_gain_report = 0.0

    r1, r2, r3, r4 = st.columns(4)
    r1.metric("Projects", len(projects))
    r2.metric("Total Investment", money(project_investment))
    r3.metric("Projected Net Profit", money(project_profit))
    r4.metric("Portfolio Market Value", money(portfolio_value_report))

    st.divider()
    st.markdown("#### 1. Executive Summary")
    summary = pd.DataFrame([
        {"Measure": "Total Project Investment", "Value": money(project_investment)},
        {"Measure": "Projected Annual Revenue", "Value": money(project_revenue)},
        {"Measure": "Projected Annual Expenses", "Value": money(project_expenses)},
        {"Measure": "Projected Annual Net Profit", "Value": money(project_profit)},
        {"Measure": "Portfolio Cost", "Value": money(portfolio_cost_report)},
        {"Measure": "Portfolio Market Value", "Value": money(portfolio_value_report)},
        {"Measure": "Portfolio Unrealized Gain / Loss", "Value": money(portfolio_gain_report)},
        {"Measure": "Number of Portfolio Assets", "Value": str(len(holdings))},
        {"Measure": "Actual Performance Records", "Value": str(len(actuals))}
    ])
    st.dataframe(summary, use_container_width=True, hide_index=True)

    st.markdown("#### 2. Project Appraisal")
    if not projects.empty:
        appraisal_rows = []
        for _, row in projects.iterrows():
            investment = float(row["investment"])
            revenue = float(row["revenue"])
            expenses = float(row["expenses"])
            years = max(1, int(row["duration"]))
            discount = float(row["discount_rate"])
            project_npv, irr, pi, payback, annual_profit = feasibility_metrics(
                investment, revenue, expenses, discount, years,
                float(row["growth"]), 0
            )
            discounted_pb = discounted_payback_period(
                investment,
                build_cashflow_schedule(
                    investment, revenue, expenses, float(row["growth"]), 0,
                    discount, years, 1
                )[1],
                discount
            )
            appraisal_rows.append({
                "Project": row["name"],
                "Industry": row["industry"],
                "Investment": money(investment),
                "Annual Revenue": money(revenue),
                "Annual Expenses": money(expenses),
                "Annual Profit": money(annual_profit),
                "NPV": money(project_npv),
                "IRR": f"{irr * 100:.2f}%" if irr is not None else "N/A",
                "Profitability Index": f"{pi:.2f}",
                "Payback (years)": f"{payback:.2f}" if payback is not None else "N/A",
                "Discounted Payback (years)": (
                    f"{discounted_pb:.2f}" if discounted_pb is not None else "Not recovered"
                ),
                "Break-Even Revenue": money(expenses),
                "Duration (years)": years
            })
        appraisal_df = pd.DataFrame(appraisal_rows)
        st.dataframe(appraisal_df, use_container_width=True, hide_index=True)
    else:
        appraisal_df = pd.DataFrame()
        st.info("No project records are available yet.")

    st.markdown("#### 3. Portfolio Position")
    if not holdings_report.empty:
        portfolio_display = holdings_report[
            ["asset", "category", "quantity", "Cost Value", "Market Value", "Gain / Loss"]
        ].copy()
        for column in ["Cost Value", "Market Value", "Gain / Loss"]:
            portfolio_display[column] = portfolio_display[column].apply(money)
        st.dataframe(portfolio_display, use_container_width=True, hide_index=True)
    else:
        st.info("No portfolio holdings are available yet.")

    st.markdown("#### 4. Actual Performance")
    if not actuals.empty:
        actual_display = actuals.copy()
        for column in ["income", "expenses"]:
            actual_display[column] = actual_display[column].apply(money)
        st.dataframe(actual_display, use_container_width=True, hide_index=True)
        actual_income_total = float(actuals["income"].sum())
        actual_expense_total = float(actuals["expenses"].sum())
        ac1, ac2, ac3 = st.columns(3)
        ac1.metric("Actual Income", money(actual_income_total))
        ac2.metric("Actual Expenses", money(actual_expense_total))
        ac3.metric("Actual Net Result", money(actual_income_total - actual_expense_total))
    else:
        st.info("No actual performance entries have been recorded.")

    st.markdown("#### 5. Export Reports")
    project_csv = projects.copy()
    for column in ["investment", "revenue", "expenses"]:
        if column in project_csv.columns:
            project_csv[column] = project_csv[column].apply(display_amount)
    project_csv["Display Currency"] = selected_currency

    if not holdings_report.empty:
        portfolio_csv = holdings_report.copy()
        for column in ["purchase_price", "current_price", "Cost Value", "Market Value", "Gain / Loss"]:
            portfolio_csv[column] = portfolio_csv[column].apply(display_amount)
        portfolio_csv["Display Currency"] = selected_currency
    else:
        portfolio_csv = holdings_report.copy()

    actual_csv = actuals.copy()
    for column in ["income", "expenses"]:
        if column in actual_csv.columns:
            actual_csv[column] = actual_csv[column].apply(display_amount)
    if not actual_csv.empty:
        actual_csv["Display Currency"] = selected_currency

    e1, e2, e3 = st.columns(3)
    e1.download_button(
        "Download Projects CSV",
        project_csv.to_csv(index=False).encode("utf-8"),
        "quantinvest_projects_report.csv", "text/csv",
        use_container_width=True
    )
    e2.download_button(
        "Download Portfolio CSV",
        portfolio_csv.to_csv(index=False).encode("utf-8"),
        "quantinvest_portfolio_report.csv", "text/csv",
        use_container_width=True
    )
    e3.download_button(
        "Download Actuals CSV",
        actual_csv.to_csv(index=False).encode("utf-8"),
        "quantinvest_actual_performance.csv", "text/csv",
        use_container_width=True
    )

    # Keep generated PDF bytes in the session so the download control remains
    # available after Streamlit reruns the script.
    if "generated_pdf_report" not in st.session_state:
        st.session_state.generated_pdf_report = None

    if st.button("Generate Professional PDF Report", type="primary"):
        st.session_state.generated_pdf_report = None
        try:
            from reportlab.lib.pagesizes import A4, landscape
            from reportlab.platypus import (
                SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle,
                PageBreak, KeepTogether
            )
            from reportlab.lib import colors
            from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
            from reportlab.lib.enums import TA_LEFT
            from reportlab.lib.units import mm

            buffer = io.BytesIO()
            doc = SimpleDocTemplate(
                buffer, pagesize=landscape(A4),
                rightMargin=13*mm, leftMargin=13*mm,
                topMargin=13*mm, bottomMargin=13*mm
            )
            styles = getSampleStyleSheet()
            styles.add(ParagraphStyle(
                name="SectionHeading", parent=styles["Heading2"],
                textColor=colors.HexColor("#203B63"), spaceBefore=10, spaceAfter=6
            ))
            styles.add(ParagraphStyle(
                name="SmallCell", parent=styles["BodyText"],
                fontSize=7, leading=9, alignment=TA_LEFT
            ))
            story = [
                Paragraph("QuantInvest | Financial Intelligence Report", styles["Title"]),
                Paragraph(
                    f"Generated: {datetime.now().strftime('%d %B %Y, %H:%M')} "
                    f"| Display currency: {selected_currency}",
                    styles["Normal"]
                ),
                Spacer(1, 8),
                Paragraph("Executive Summary", styles["SectionHeading"])
            ]

            summary_data = [["Measure", "Reported Value"]]
            summary_data.extend([[row["Measure"], row["Value"]] for _, row in summary.iterrows()])
            summary_table = Table(summary_data, colWidths=[95*mm, 75*mm], repeatRows=1)
            summary_table.setStyle(TableStyle([
                ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#203B63")),
                ("TEXTCOLOR", (0, 0), (-1, 0), colors.white),
                ("GRID", (0, 0), (-1, -1), 0.35, colors.HexColor("#B8C4D4")),
                ("ROWBACKGROUNDS", (0, 1), (-1, -1), [colors.white, colors.HexColor("#F1F5F9")]),
                ("FONTSIZE", (0, 0), (-1, -1), 8),
                ("PADDING", (0, 0), (-1, -1), 5)
            ]))
            story.append(summary_table)

            def add_pdf_table(title, headers, rows, widths=None):
                story.append(Paragraph(title, styles["SectionHeading"]))
                data = [headers] + rows
                table = Table(data, colWidths=widths, repeatRows=1, hAlign="LEFT")
                table.setStyle(TableStyle([
                    ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#203B63")),
                    ("TEXTCOLOR", (0, 0), (-1, 0), colors.white),
                    ("GRID", (0, 0), (-1, -1), 0.3, colors.HexColor("#B8C4D4")),
                    ("ROWBACKGROUNDS", (0, 1), (-1, -1), [colors.white, colors.HexColor("#F1F5F9")]),
                    ("FONTSIZE", (0, 0), (-1, -1), 7),
                    ("VALIGN", (0, 0), (-1, -1), "MIDDLE"),
                    ("PADDING", (0, 0), (-1, -1), 4)
                ]))
                story.append(table)

            project_rows = []
            for _, row in projects.iterrows():
                inv = float(row["investment"])
                rev = float(row["revenue"])
                exp = float(row["expenses"])
                yrs = max(1, int(row["duration"]))
                n, irr, pi, pb, profit = feasibility_metrics(
                    inv, rev, exp, float(row["discount_rate"]), yrs,
                    float(row["growth"]), 0
                )
                discounted_pb = discounted_payback_period(
                    inv,
                    build_cashflow_schedule(
                        inv, rev, exp, float(row["growth"]), 0,
                        float(row["discount_rate"]), yrs, 1
                    )[1],
                    float(row["discount_rate"])
                )
                project_rows.append([
                    str(row["name"]), str(row["industry"]),
                    money(inv), money(rev), money(exp), money(n),
                    f"{irr*100:.1f}%" if irr is not None else "N/A",
                    f"{pi:.2f}", f"{pb:.2f}" if pb is not None else "N/A",
                    f"{discounted_pb:.2f}" if discounted_pb is not None else "N/A",
                    money(exp)
                ])
            if not project_rows:
                project_rows = [["No project data", "-", "-", "-", "-", "-", "-", "-", "-", "-", "-"]]
            add_pdf_table(
                "Project Appraisal",
                ["Project", "Industry", "Investment", "Revenue", "Expenses",
                 "NPV", "IRR", "PI", "Payback", "Disc. Payback", "Break-Even"],
                project_rows,
                [34*mm, 20*mm, 25*mm, 25*mm, 25*mm, 25*mm, 13*mm, 12*mm, 16*mm, 18*mm, 25*mm]
            )

            portfolio_rows = []
            if not holdings_report.empty:
                for _, row in holdings_report.iterrows():
                    portfolio_rows.append([
                        str(row["asset"]), str(row["category"]),
                        f'{float(row["quantity"]):,.3f}',
                        money(row["Cost Value"]), money(row["Market Value"]),
                        money(row["Gain / Loss"])
                    ])
            if not portfolio_rows:
                portfolio_rows = [["No holdings", "-", "-", "-", "-", "-"]]
            add_pdf_table(
                "Portfolio Position",
                ["Asset", "Category", "Quantity", "Cost Value", "Market Value", "Gain / Loss"],
                portfolio_rows,
                [45*mm, 35*mm, 25*mm, 42*mm, 42*mm, 42*mm]
            )

            actual_rows = []
            if not actuals.empty:
                for _, row in actuals.iterrows():
                    actual_rows.append([
                        str(row["record_date"]), str(row["project_id"]),
                        money(row["income"]), money(row["expenses"]),
                        money(float(row["income"]) - float(row["expenses"])),
                        str(row["notes"] or "")[:70]
                    ])
            if not actual_rows:
                actual_rows = [["No actual records", "-", "-", "-", "-", "-"]]
            add_pdf_table(
                "Actual Performance Records",
                ["Date", "Project ID", "Income", "Expenses", "Net Result", "Notes"],
                actual_rows,
                [30*mm, 25*mm, 40*mm, 40*mm, 40*mm, 65*mm]
            )

            story.append(Spacer(1, 10))
            story.append(Paragraph(
                "Methodology and limitations", styles["SectionHeading"]
            ))
            story.append(Paragraph(
                "Project NPV and IRR use a simplified model with an initial investment "
                "followed by annual operating cash flows based on the saved revenue-growth "
                "assumption and constant expenses. Discounted payback is calculated from "
                "discounted forecast inflows. Break-even revenue treats annual expenses "
                "as the operating cost threshold. Taxes, working capital, depreciation, financing structure, "
                "terminal value and irregular cash-flow timing are not included unless "
                "entered separately. Portfolio values are based on user-entered quantities "
                "and prices. Currency conversions use the exchange-rate feed available "
                "when this report is generated. This report is educational decision support, "
                "not investment advice; independently verify assumptions and rates.",
                styles["BodyText"]
            ))
            doc.build(story)
            pdf_bytes = buffer.getvalue()
            if not pdf_bytes.startswith(b"%PDF-"):
                raise ValueError("The generated report is not a valid PDF file.")
            st.session_state.generated_pdf_report = pdf_bytes
            st.success("PDF report generated successfully. Use the download button below.")
        except ImportError:
            st.error("PDF package is unavailable. Run: pip install reportlab")
        except Exception as error:
            st.error(f"Could not create PDF: {error}")

    # This control is deliberately outside the Generate button condition.
    # It stays rendered on subsequent Streamlit reruns.
    if st.session_state.get("generated_pdf_report"):
        st.download_button(
            "Download Generated PDF",
            data=st.session_state.generated_pdf_report,
            file_name="quantinvest_financial_intelligence_report.pdf",
            mime="application/pdf",
            type="primary",
            key="download_generated_pdf_report",
            on_click="ignore",
            use_container_width=True
        )

# ============================================================
# 9. SETTINGS
# ============================================================

elif page == "Settings":
    st.subheader("Platform Settings")
    st.markdown("#### Currency and Exchange Rates")
    st.write(f"Internal database currency: **{BASE_CURRENCY}**")
    st.write(f"Selected display and input currency: **{selected_currency}**")
    st.caption(
        "Amounts are stored consistently in PKR internally. Values entered and "
        "displayed in the selected currency are converted using the live rate feed."
    )

    if selected_currency == BASE_CURRENCY:
        st.success("PKR is the base currency. No conversion is required.")
    elif selected_currency in rates:
        st.success(
            f"1 PKR = {rates[selected_currency]:,.6f} {selected_currency}"
        )
    else:
        st.warning("The selected currency rate is not currently available.")

    st.caption(
        f"Exchange-rate source: open.er-api.com. "
        f"Last update reported by source: {rate_timestamp or 'Unavailable'}"
    )

    if st.button("Refresh Exchange Rates"):
        fetch_rates.clear()
        st.rerun()

    st.divider()
    st.markdown("#### Database Information")
    st.write(f"Database file: `{DB_PATH.name}`")
    st.write(f"Projects stored: {len(projects)}")
    st.write(f"Portfolio assets stored: {len(holdings)}")
    st.write(f"Actual performance records: {len(actuals)}")

    st.info(
        "Your new database is separate from the previous QuantInvest project. "
        "Do not delete the database while the application is running."
    )

    st.divider()
    st.markdown("#### Demonstration Data")
    st.write(
        "The initial dashboard contains clearly labelled sample projects and "
        "portfolio assets. These are illustrative records, not real market data."
    )

    if st.button("Reset New Demo Database", type="secondary"):
        with get_connection() as con:
            con.execute("DELETE FROM actuals")
            con.execute("DELETE FROM cashflows")
            con.execute("DELETE FROM holdings")
            con.execute("DELETE FROM projects")
            con.commit()
        seed_demo_data()
        st.success("The new demo database has been reset.")
        st.rerun()

# ------------------------------------------------------------
# FOOTER
# ------------------------------------------------------------

st.divider()
st.caption(
    f"QuantInvest | Display currency: {selected_currency}. "
    "Educational financial analysis and decision-support tool. Outputs depend on "
    "user-entered assumptions and are not investment advice. Financial calculations "
    "are simplified and should be independently verified."
)
