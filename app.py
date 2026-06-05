import streamlit as st
import pandas as pd
import plotly.express as px

# --------------------------------------------------
# Page Config
# --------------------------------------------------
st.set_page_config(
    page_title="Income Tax Calculator FY 2025-26",
    page_icon="💰",
    layout="wide"
)

# --------------------------------------------------
# Tax Calculation Function
# --------------------------------------------------
def calculate_income_tax(income):

    # Section 87A rebate
    if income <= 1200000:
        return {
            "tax_before_cess": 0,
            "cess": 0,
            "total_tax": 0
        }

    tax = 0

    slabs = [
        (400000, 0.00),
        (400000, 0.05),
        (400000, 0.10),
        (400000, 0.15),
        (400000, 0.20),
        (400000, 0.25),
        (float("inf"), 0.30)
    ]

    remaining_income = income

    for slab_amount, rate in slabs:
        taxable_amount = min(remaining_income, slab_amount)
        tax += taxable_amount * rate
        remaining_income -= taxable_amount

        if remaining_income <= 0:
            break

    cess = tax * 0.04

    return {
        "tax_before_cess": round(tax, 2),
        "cess": round(cess, 2),
        "total_tax": round(tax + cess, 2)
    }

# --------------------------------------------------
# Slab-wise Tax Data
# --------------------------------------------------
def get_slabwise_tax(income):

    slabs = [
        ("0 - 4 Lakh", 400000, 0.00),
        ("4 - 8 Lakh", 400000, 0.05),
        ("8 - 12 Lakh", 400000, 0.10),
        ("12 - 16 Lakh", 400000, 0.15),
        ("16 - 20 Lakh", 400000, 0.20),
        ("20 - 24 Lakh", 400000, 0.25),
        ("Above 24 Lakh", float("inf"), 0.30)
    ]

    remaining_income = income
    rows = []

    for slab_name, slab_limit, rate in slabs:

        if remaining_income <= 0:
            break

        taxable_amount = min(remaining_income, slab_limit)

        tax = taxable_amount * rate

        rows.append({
            "Slab": slab_name,
            "Tax Paid": tax
        })

        remaining_income -= taxable_amount

    return pd.DataFrame(rows)

# --------------------------------------------------
# Title
# --------------------------------------------------
st.title("💰 Income Tax Calculator")
st.subheader("New Tax Regime FY 2025-26 (AY 2026-27)")

# --------------------------------------------------
# Sidebar Inputs
# --------------------------------------------------
st.sidebar.header("Income Details")

basic_salary = st.sidebar.number_input(
    "Basic Salary (₹)",
    min_value=0.0,
    value=800000.0,
    step=10000.0
)

hra = st.sidebar.number_input(
    "HRA (₹)",
    min_value=0.0,
    value=200000.0,
    step=10000.0
)

special_allowance = st.sidebar.number_input(
    "Special Allowance (₹)",
    min_value=0.0,
    value=100000.0,
    step=10000.0
)

bonus = st.sidebar.number_input(
    "Bonus (₹)",
    min_value=0.0,
    value=50000.0,
    step=5000.0
)

other_income = st.sidebar.number_input(
    "Other Income (₹)",
    min_value=0.0,
    value=0.0,
    step=10000.0
)

st.sidebar.markdown("---")

standard_deduction = st.sidebar.number_input(
    "Standard Deduction (₹)",
    min_value=0.0,
    value=75000.0,
    step=5000.0
)

calculate = st.sidebar.button(
    "Calculate Tax",
    use_container_width=True
)

# --------------------------------------------------
# Calculate
# --------------------------------------------------
if calculate:

    gross_income = (
        basic_salary +
        hra +
        special_allowance +
        bonus +
        other_income
    )

    taxable_income = max(
        gross_income - standard_deduction,
        0
    )

    result = calculate_income_tax(taxable_income)

    # ----------------------------------------------
    # Summary Cards
    # ----------------------------------------------
    st.markdown("## Income Summary")

    c1, c2, c3 = st.columns(3)

    c1.metric(
        "Gross Income",
        f"₹ {gross_income:,.0f}"
    )

    c2.metric(
        "Taxable Income",
        f"₹ {taxable_income:,.0f}"
    )

    c3.metric(
        "Total Tax",
        f"₹ {result['total_tax']:,.0f}"
    )

    st.markdown("---")

    # ----------------------------------------------
    # Tax Breakdown
    # ----------------------------------------------
    st.markdown("## Tax Breakdown")

    col1, col2, col3 = st.columns(3)

    col1.metric(
        "Income Tax",
        f"₹ {result['tax_before_cess']:,.0f}"
    )

    col2.metric(
        "4% Cess",
        f"₹ {result['cess']:,.0f}"
    )

    col3.metric(
        "Tax Payable",
        f"₹ {result['total_tax']:,.0f}"
    )

    if taxable_income <= 1200000:
        st.success(
            "Eligible for Section 87A rebate. Tax liability is NIL."
        )

    # ----------------------------------------------
    # Detailed Table
    # ----------------------------------------------
    st.markdown("## Income Details")

    details_df = pd.DataFrame({
        "Component": [
            "Basic Salary",
            "HRA",
            "Special Allowance",
            "Bonus",
            "Other Income",
            "Gross Income",
            "Standard Deduction",
            "Taxable Income"
        ],
        "Amount (₹)": [
            basic_salary,
            hra,
            special_allowance,
            bonus,
            other_income,
            gross_income,
            standard_deduction,
            taxable_income
        ]
    })

    st.dataframe(details_df, use_container_width=True)

    # ----------------------------------------------
    # Slab-wise Chart
    # ----------------------------------------------
    st.markdown("## Slab-wise Tax Contribution")

    slab_df = get_slabwise_tax(taxable_income)

    if result["tax_before_cess"] > 0:

        fig = px.bar(
            slab_df,
            x="Tax Paid",
            y="Slab",
            orientation="h",
            text="Tax Paid",
            color="Tax Paid",
            color_continuous_scale="Blues"
        )

        fig.update_traces(
            texttemplate="₹ %{x:,.0f}",
            textposition="outside"
        )

        fig.update_layout(
            height=500,
            showlegend=False,
            xaxis_title="Tax Amount (₹)",
            yaxis_title="Tax Slab"
        )

        st.plotly_chart(
            fig,
            use_container_width=True
        )

    else:
        st.info(
            "No tax payable due to Section 87A rebate."
        )

# --------------------------------------------------
# Footer
# --------------------------------------------------
st.markdown("---")
st.caption(
    "Income Tax Calculator • New Tax Regime FY 2025-26"
)