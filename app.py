
import streamlit as st
import pandas as pd
import plotly.express as px
from datetime import date
from io import BytesIO

# ==========================================
# PAGE CONFIGURATION
# ==========================================

st.set_page_config(
    page_title="Investment Robo Advisor",
    page_icon="📈",
    layout="wide",
    initial_sidebar_state="expanded"
)

# ==========================================
# CUSTOM CSS
# ==========================================

st.markdown("""
<style>
    .main {
        background-color: #f5f7fb;
    }

    .main-title {
        font-size: 34px;
        font-weight: 800;
        color: #17365d;
    }

    .subtitle {
        color: #64748b;
        font-size: 16px;
    }

    div[data-testid="stMetric"] {
        background-color: white;
        padding: 18px;
        border-radius: 12px;
        border: 1px solid #e2e8f0;
    }

    .disclaimer {
        background-color: #fff7ed;
        padding: 15px;
        border-left: 5px solid #f59e0b;
        border-radius: 6px;
        color: #78350f;
    }
</style>
""", unsafe_allow_html=True)

# ==========================================
# INVESTMENT PORTFOLIO MODEL
# ==========================================

PORTFOLIOS = {
    "Conservative": {
        "Stocks": 20,
        "Bonds": 60,
        "Cash": 20,
        "expected_return": 0.05,
        "low_return": 0.02,
        "high_return": 0.07,
        "description": "Focuses on capital preservation and relatively stable income.",
        "risk": "Low to moderate"
    },

    "Moderate": {
        "Stocks": 50,
        "Bonds": 40,
        "Cash": 10,
        "expected_return": 0.07,
        "low_return": 0.03,
        "high_return": 0.10,
        "description": "Balances long-term growth with portfolio stability.",
        "risk": "Moderate"
    },

    "Aggressive": {
        "Stocks": 80,
        "Bonds": 15,
        "Cash": 5,
        "expected_return": 0.09,
        "low_return": 0.04,
        "high_return": 0.13,
        "description": "Prioritizes long-term growth and accepts higher volatility.",
        "risk": "High"
    }
}

ASSET_DETAILS = {
    "Stocks": "Diversified equity funds or stock index funds",
    "Bonds": "Government bonds or diversified bond funds",
    "Cash": "Savings accounts or money market instruments"
}

# ==========================================
# FUTURE VALUE CALCULATOR
# ==========================================

def calculate_future_value(
    initial_investment,
    monthly_contribution,
    annual_return,
    years
):
    monthly_rate = annual_return / 12
    months = years * 12

    if monthly_rate == 0:
        return initial_investment + monthly_contribution * months

    initial_value = (
        initial_investment * (1 + monthly_rate) ** months
    )

    contribution_value = (
        monthly_contribution *
        (((1 + monthly_rate) ** months - 1) / monthly_rate)
    )

    return initial_value + contribution_value


# ==========================================
# SIDEBAR
# ==========================================

st.sidebar.title("📈 Robo Advisor")

st.sidebar.markdown("---")

page = st.sidebar.radio(
    "Navigation",
    [
        "Investment Advisor",
        "Portfolio Analysis",
        "About"
    ]
)

st.sidebar.markdown("---")

st.sidebar.caption(
    "Basic educational investment planning tool"
)

# ==========================================
# MAIN PAGE
# ==========================================

if page == "Investment Advisor":

    st.markdown(
        '<div class="main-title">Investment Robo Advisor</div>',
        unsafe_allow_html=True
    )

    st.markdown(
        '<div class="subtitle">'
        'Smart portfolio allocation based on your investment goals '
        'and risk tolerance.'
        '</div>',
        unsafe_allow_html=True
    )

    st.write("")

    # --------------------------------------
    # INVESTMENT INPUTS
    # --------------------------------------

    st.subheader("1. Investor Profile")

    col1, col2 = st.columns(2)

    with col1:
        investor_name = st.text_input(
            "Investor Name",
            placeholder="Enter your name"
        )

        investment_amount = st.number_input(
            "Initial Investment Amount",
            min_value=1000.0,
            value=100000.0,
            step=5000.0
        )

        monthly_contribution = st.number_input(
            "Monthly Investment Contribution",
            min_value=0.0,
            value=5000.0,
            step=1000.0
        )

    with col2:
        investment_years = st.slider(
            "Investment Period (Years)",
            min_value=1,
            max_value=40,
            value=10
        )

        risk_tolerance = st.selectbox(
            "Risk Tolerance",
            ["Conservative", "Moderate", "Aggressive"]
        )

        currency = st.selectbox(
            "Currency",
            ["PKR", "USD", "GBP", "EUR", "INR"]
        )

    st.markdown("---")

    # --------------------------------------
    # INVESTMENT RECOMMENDATION
    # --------------------------------------

    st.subheader("2. Recommended Investment Portfolio")

    portfolio = PORTFOLIOS[risk_tolerance]

    if st.button(
        "Generate Investment Recommendation",
        type="primary",
        use_container_width=True
    ):

        # Calculate investment projections

        initial = investment_amount
        monthly = monthly_contribution
        years = investment_years

        expected_value = calculate_future_value(
            initial,
            monthly,
            portfolio["expected_return"],
            years
        )

        low_value = calculate_future_value(
            initial,
            monthly,
            portfolio["low_return"],
            years
        )

        high_value = calculate_future_value(
            initial,
            monthly,
            portfolio["high_return"],
            years
        )

        total_invested = initial + (monthly * years * 12)

        estimated_gain = expected_value - total_invested

        # Save results in session state

        st.session_state["results"] = {
            "name": investor_name,
            "initial": initial,
            "monthly": monthly,
            "years": years,
            "risk": risk_tolerance,
            "currency": currency,
            "expected": expected_value,
            "low": low_value,
            "high": high_value,
            "invested": total_invested,
            "gain": estimated_gain
        }

    # --------------------------------------
    # DISPLAY RESULTS
    # --------------------------------------

    if "results" in st.session_state:

        results = st.session_state["results"]

        # Always use the saved portfolio for saved inputs
        selected_portfolio = PORTFOLIOS[results["risk"]]

        st.success(
            "Portfolio recommendation generated successfully!"
        )

        st.markdown(
            f"### Hello, {results['name'] or 'Investor'}!"
        )

        st.info(selected_portfolio["description"])

        # Financial metrics

        st.subheader("3. Investment Projection")

        col1, col2, col3, col4 = st.columns(4)

        with col1:
            st.metric(
                "Total Investment",
                f"{results['currency']} {results['invested']:,.0f}"
            )

        with col2:
            st.metric(
                "Projected Value",
                f"{results['currency']} {results['expected']:,.0f}"
            )

        with col3:
            st.metric(
                "Estimated Gain",
                f"{results['currency']} {results['gain']:,.0f}"
            )

        with col4:
            st.metric(
                "Risk Category",
                results["risk"]
            )

        # ----------------------------------
        # SCENARIO ANALYSIS
        # ----------------------------------

        st.subheader("4. Investment Scenarios")

        scenario_data = pd.DataFrame({
            "Scenario": [
                "Lower-return scenario",
                "Expected-return scenario",
                "Higher-return scenario"
            ],
            "Estimated Value": [
                results["low"],
                results["expected"],
                results["high"]
            ]
        })

        scenario_data["Estimated Value"] = (
            scenario_data["Estimated Value"].round(2)
        )

        st.dataframe(
            scenario_data.style.format({
                "Estimated Value": "{:,.2f}"
            }),
            use_container_width=True,
            hide_index=True
        )

        st.caption(
            "Scenarios use constant illustrative annual return "
            "assumptions and are not forecasts."
        )

        # ----------------------------------
        # PORTFOLIO ALLOCATION
        # ----------------------------------

        st.subheader("5. Recommended Asset Allocation")

        allocation_data = pd.DataFrame({
            "Asset": ["Stocks", "Bonds", "Cash"],
            "Allocation (%)": [
                selected_portfolio["Stocks"],
                selected_portfolio["Bonds"],
                selected_portfolio["Cash"]
            ]
        })

        col1, col2 = st.columns([1, 1])

        with col1:

            fig = px.pie(
                allocation_data,
                names="Asset",
                values="Allocation (%)",
                hole=0.45,
                color="Asset",
                color_discrete_map={
                    "Stocks": "#2563eb",
                    "Bonds": "#16a34a",
                    "Cash": "#f59e0b"
                },
                title="Portfolio Distribution"
            )

            fig.update_traces(
                textposition="inside",
                textinfo="percent+label"
            )

            st.plotly_chart(
                fig,
                use_container_width=True
            )

        with col2:

            allocation_display = allocation_data.copy()

            allocation_display["Investment Amount"] = (
                allocation_display["Allocation (%)"] / 100
            ) * results["initial"]

            allocation_display["Suggested Investment Type"] = (
                allocation_display["Asset"].map(ASSET_DETAILS)
            )

            st.dataframe(
                allocation_display,
                use_container_width=True,
                hide_index=True
            )

            st.write(
                f"**Portfolio Risk:** "
                f"{selected_portfolio['risk']}"
            )

        # ----------------------------------
        # DOWNLOAD PORTFOLIO
        # ----------------------------------

        st.subheader("6. Download Investment Plan")

        download_data = allocation_display.copy()

        download_data["Currency"] = results["currency"]
        download_data["Investor"] = results["name"]
        download_data["Risk Profile"] = results["risk"]

        csv = download_data.to_csv(index=False).encode("utf-8")

        st.download_button(
            label="📥 Download Portfolio as CSV",
            data=csv,
            file_name="investment_portfolio.csv",
            mime="text/csv",
            use_container_width=True
        )

        st.markdown("---")

        st.markdown(
            '<div class="disclaimer">'
            '<b>Investment Disclaimer:</b> This application provides '
            'educational portfolio illustrations only. It does not '
            'provide personalized financial advice, guarantee returns, '
            'or account for inflation, taxes, fees, or market volatility. '
            'Actual investments can lose value. Consult a qualified '
            'financial professional before making investment decisions.'
            '</div>',
            unsafe_allow_html=True
        )


# ==========================================
# PORTFOLIO ANALYSIS PAGE
# ==========================================

elif page == "Portfolio Analysis":

    st.title("📊 Portfolio Analysis")

    st.write(
        "Compare the three illustrative investment strategies."
    )

    comparison = pd.DataFrame({
        "Asset": ["Stocks", "Bonds", "Cash"],
        "Conservative": [20, 60, 20],
        "Moderate": [50, 40, 10],
        "Aggressive": [80, 15, 5]
    })

    st.dataframe(
        comparison,
        use_container_width=True,
        hide_index=True
    )

    chart_data = comparison.melt(
        id_vars="Asset",
        var_name="Risk Profile",
        value_name="Allocation (%)"
    )

    fig = px.bar(
        chart_data,
        x="Risk Profile",
        y="Allocation (%)",
        color="Asset",
        barmode="stack",
        title="Investment Strategy Comparison",
        color_discrete_map={
            "Stocks": "#2563eb",
            "Bonds": "#16a34a",
            "Cash": "#f59e0b"
        }
    )

    st.plotly_chart(
        fig,
        use_container_width=True
    )

    st.subheader("Strategy Details")

    for name, data in PORTFOLIOS.items():

        with st.expander(f"{name} Portfolio"):

            st.write(data["description"])

            st.write(
                f"Risk Level: {data['risk']}"
            )

            st.write(
                f"Illustrative annual return assumption: "
                f"{data['expected_return'] * 100:.1f}%"
            )

            st.write({
                "Stocks": f"{data['Stocks']}%",
                "Bonds": f"{data['Bonds']}%",
                "Cash": f"{data['Cash']}%"
            })


# ==========================================
# ABOUT PAGE
# ==========================================

elif page == "About":

    st.title("About Investment Robo Advisor")

    st.write("""
    The Investment Robo Advisor is a basic automated portfolio
    allocation application developed using Python and Streamlit.

    Its purpose is to demonstrate how automated investment
    allocation and financial projections can work.

    ### Key Features

    - Risk-based investment allocation
    - Conservative, Moderate and Aggressive strategies
    - Future investment value calculator
    - Investment scenario analysis
    - Portfolio allocation visualization
    - CSV portfolio export

    ### Technology Stack

    - Python
    - Streamlit
    - Pandas
    - Plotly

    ### Methodology

    The application uses predefined portfolio allocation rules
    and illustrative annual return assumptions.

    It does not use machine learning, live market data,
    brokerage integrations or automatic trading.

    ### Important Notice

    This is an educational prototype, not a regulated
    investment advisory service.
    """)

    st.markdown("---")

    st.caption(
        f"Investment Robo Advisor | Version 1.0 | {date.today()}"
    )

