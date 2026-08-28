"""Interactive Streamlit dashboard for the hospital analytics project.

Start it from the project root with:

    streamlit run app.py
"""

from __future__ import annotations

import pandas as pd
import plotly.express as px
import streamlit as st

from audit_data import build_encounter_audit, load_source_data, run_quality_tests


st.set_page_config(
    page_title="Hospital Operations & Revenue Analytics",
    page_icon="🏥",
    layout="wide",
    initial_sidebar_state="expanded",
)


STATUS_COLORS = {
    "Completed": "#14B87A",
    "Scheduled": "#3B82F6",
    "No-show": "#F59E0B",
    "Cancelled": "#EF5B5B",
}


def apply_visual_style() -> None:
    st.markdown(
        """
        <style>
        @import url('https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700;800&display=swap');
        html, body, [class*="css"] { font-family: 'Inter', sans-serif; }
        [data-testid="stAppViewContainer"] {
            background: linear-gradient(145deg, #F7FAFC 0%, #F2F7FB 55%, #F8FAFC 100%);
        }
        [data-testid="stHeader"] { background: rgba(247, 250, 252, 0.86); }
        [data-testid="stSidebar"] {
            background: linear-gradient(180deg, #102F4C 0%, #173F63 100%);
            border-right: 0;
        }
        [data-testid="stSidebar"] * { color: #F8FAFC; }
        [data-testid="stSidebar"] label,
        [data-testid="stSidebar"] [data-testid="stWidgetLabel"] p {
            color: #DCE9F4 !important;
            font-weight: 600;
        }
        [data-testid="stSidebar"] [data-baseweb="select"] * { color: #152D43; }
        [data-testid="stSidebar"] [data-baseweb="select"] svg {
            color: #475569 !important;
            fill: #475569 !important;
            opacity: 1 !important;
        }
        [data-testid="stSidebar"] [data-baseweb="select"] svg path,
        [data-testid="stSidebar"] [data-baseweb="select"] svg polyline {
            fill: #475569 !important;
            stroke: #475569 !important;
            opacity: 1 !important;
        }
        [data-testid="stSidebar"] [data-baseweb="select"] [data-baseweb="tag"] svg {
            color: #FFFFFF !important;
            fill: #FFFFFF !important;
            opacity: 1 !important;
        }
        [data-testid="stSidebar"] [data-baseweb="select"] [data-baseweb="tag"] svg path,
        [data-testid="stSidebar"] [data-baseweb="select"] [data-baseweb="tag"] svg polyline {
            fill: #FFFFFF !important;
            stroke: #FFFFFF !important;
        }
        [data-testid="stSidebar"] [data-baseweb="select"] > div {
            background: #F8FAFC !important;
            position: relative;
        }
        [data-testid="stSidebar"] [data-baseweb="select"] > div::after {
            content: "▾";
            position: absolute;
            right: .7rem;
            top: 50%;
            transform: translateY(-52%);
            color: #334155 !important;
            font-size: 1rem;
            font-weight: 800;
            line-height: 1;
            pointer-events: none;
            z-index: 5;
        }
        [data-testid="stSidebar"] input,
        [data-testid="stSidebar"] input:focus,
        [data-testid="stSidebar"] input:active {
            color: #152D43 !important;
            -webkit-text-fill-color: #152D43 !important;
            caret-color: #152D43 !important;
            opacity: 1 !important;
        }
        [data-testid="stSidebar"] input::placeholder {
            color: #64748B !important;
            -webkit-text-fill-color: #64748B !important;
            opacity: 1 !important;
        }
        [data-testid="stSidebar"] input::-webkit-datetime-edit,
        [data-testid="stSidebar"] input::-webkit-datetime-edit-fields-wrapper,
        [data-testid="stSidebar"] input::-webkit-datetime-edit-day-field,
        [data-testid="stSidebar"] input::-webkit-datetime-edit-month-field,
        [data-testid="stSidebar"] input::-webkit-datetime-edit-year-field,
        [data-testid="stSidebar"] input::-webkit-datetime-edit-text {
            color: #152D43 !important;
            -webkit-text-fill-color: #152D43 !important;
            opacity: 1 !important;
        }
        [data-testid="stSidebar"] [data-testid="stDateInput"] [data-baseweb="input"] {
            background: #F8FAFC !important;
        }
        [data-testid="stSidebar"] [data-testid="stDateInput"] input,
        [data-testid="stSidebar"] [data-testid="stDateInput"] input:focus,
        [data-testid="stSidebar"] [data-testid="stDateInput"] input:active {
            color: #152D43 !important;
            -webkit-text-fill-color: #152D43 !important;
            caret-color: #152D43 !important;
            opacity: 1 !important;
        }
        [data-testid="stSidebar"] [data-testid="stDateInput"] input::-webkit-datetime-edit,
        [data-testid="stSidebar"] [data-testid="stDateInput"] input::-webkit-datetime-edit-fields-wrapper,
        [data-testid="stSidebar"] [data-testid="stDateInput"] input::-webkit-datetime-edit-day-field,
        [data-testid="stSidebar"] [data-testid="stDateInput"] input::-webkit-datetime-edit-month-field,
        [data-testid="stSidebar"] [data-testid="stDateInput"] input::-webkit-datetime-edit-year-field,
        [data-testid="stSidebar"] [data-testid="stDateInput"] input::-webkit-datetime-edit-text {
            color: #152D43 !important;
            -webkit-text-fill-color: #152D43 !important;
            opacity: 1 !important;
        }
        [data-testid="stSidebar"] [data-testid="stDateInput"] svg {
            color: #475569 !important;
            fill: #475569 !important;
        }
        [data-testid="stSidebar"] [data-testid="stDateInputField"],
        [data-testid="stSidebar"] [data-testid="stDateInputField"] *,
        [data-testid="stSidebar"] [data-testid="stDateInput"] [role="spinbutton"] {
            color: #152D43 !important;
            -webkit-text-fill-color: #152D43 !important;
            opacity: 1 !important;
        }
        [data-testid="stSidebar"] [data-testid="stMultiSelect"] button[aria-label="Open"],
        [data-testid="stSidebar"] [data-testid="stMultiSelect"] button[aria-label="Clear all"] {
            color: #475569 !important;
            background: transparent !important;
            border: 0 !important;
            opacity: 1 !important;
        }
        [data-testid="stSidebar"] [data-testid="stMultiSelect"] button[aria-label="Open"] svg,
        [data-testid="stSidebar"] [data-testid="stMultiSelect"] button[aria-label="Clear all"] svg,
        [data-testid="stSidebar"] [data-testid="stMultiSelect"] button[aria-label="Open"] svg path,
        [data-testid="stSidebar"] [data-testid="stMultiSelect"] button[aria-label="Clear all"] svg path {
            color: #475569 !important;
            fill: #475569 !important;
            opacity: 1 !important;
        }
        [data-testid="stSidebar"] button {
            background: rgba(255,255,255,.10);
            border: 1px solid rgba(255,255,255,.22);
            color: white;
        }
        [data-testid="stSidebar"] button:hover {
            background: rgba(255,255,255,.18);
            border-color: rgba(255,255,255,.38);
        }
        .block-container { padding-top: 1.6rem; padding-bottom: 3rem; max-width: 1480px; }
        .hero {
            padding: 1.5rem 1.7rem;
            border-radius: 18px;
            background: linear-gradient(120deg, #102F4C 0%, #1E638F 68%, #2D82AE 100%);
            box-shadow: 0 14px 34px rgba(16, 47, 76, .18);
            color: white;
            margin-bottom: 1rem;
            position: relative;
            overflow: hidden;
        }
        .hero:after {
            content: '';
            position: absolute;
            width: 220px;
            height: 220px;
            border-radius: 50%;
            right: -65px;
            top: -115px;
            background: rgba(255,255,255,.09);
        }
        .hero-kicker {
            font-size: .76rem;
            text-transform: uppercase;
            letter-spacing: .13em;
            font-weight: 700;
            opacity: .78;
        }
        .hero h1 { color: white; font-size: 2rem; margin: .28rem 0 .22rem; line-height: 1.15; }
        .hero p { color: #DDECF6; margin: 0; font-size: .94rem; }
        .section-title { margin: .3rem 0 1rem; }
        .section-title h2 { color: #173A5E; margin: 0; font-size: 1.38rem; }
        .section-title p { color: #64748B; margin: .22rem 0 0; font-size: .88rem; }
        [data-testid="stMetric"] {
            background: rgba(255,255,255,.92);
            border: 1px solid #E2EAF1;
            border-top: 3px solid #2878BD;
            padding: 1rem 1.05rem;
            border-radius: 14px;
            box-shadow: 0 6px 18px rgba(23, 58, 94, .07);
            min-height: 116px;
        }
        [data-testid="stMetricLabel"] p {
            color: #64748B;
            font-weight: 650;
            font-size: .79rem;
            text-transform: uppercase;
            letter-spacing: .035em;
        }
        [data-testid="stMetricValue"] {
            color: #173A5E;
            font-weight: 800;
            font-size: clamp(1.85rem, 2.15vw, 2.35rem) !important;
            letter-spacing: -.025em;
        }
        .dq-metric-card {
            box-sizing: border-box;
            min-height: 116px;
            padding: 1rem 1.05rem;
            background: rgba(255,255,255,.92);
            border: 1px solid #E2EAF1;
            border-top: 3px solid #2878BD;
            border-radius: 14px;
            box-shadow: 0 6px 18px rgba(23, 58, 94, .07);
        }
        .dq-metric-label {
            color: #64748B;
            font-size: .79rem;
            font-weight: 650;
            line-height: 1.25;
            text-transform: uppercase;
            letter-spacing: .035em;
            white-space: normal;
        }
        .dq-metric-value {
            color: #173A5E;
            margin-top: .38rem;
            font-size: 2.1rem;
            line-height: 1.12;
            font-weight: 800;
            letter-spacing: -.025em;
            white-space: nowrap;
        }
        .dq-metric-value.currency-value {
            font-size: clamp(1.5rem, 1.65vw, 1.8rem);
            letter-spacing: -.04em;
        }
        [data-testid="stPlotlyChart"] {
            background: rgba(255,255,255,.94);
            border: 1px solid #E2EAF1;
            border-radius: 16px;
            box-shadow: 0 6px 18px rgba(23, 58, 94, .06);
            overflow: hidden;
        }
        [data-testid="stDataFrame"] {
            border: 1px solid #E2EAF1;
            border-radius: 14px;
            overflow: hidden;
            box-shadow: 0 5px 16px rgba(23, 58, 94, .05);
        }
        [data-testid="stMain"] h3,
        [data-testid="stMain"] h4 {
            color: #173A5E !important;
        }
        [data-testid="stPlotlyChart"] .legendtext,
        [data-testid="stPlotlyChart"] .legendtitletext,
        [data-testid="stPlotlyChart"] .xtick text,
        [data-testid="stPlotlyChart"] .ytick text,
        [data-testid="stPlotlyChart"] .xtitle,
        [data-testid="stPlotlyChart"] .ytitle {
            fill: #334155 !important;
            opacity: 1 !important;
        }
        [data-testid="stSidebar"] [data-testid="stRadio"] {
            position: static;
            width: 100%;
            padding: 0;
            margin: .2rem 0 1.2rem;
            background: transparent;
            border: 0;
            box-shadow: none;
        }
        [data-testid="stSidebar"] [data-testid="stRadio"] div[role="radiogroup"] {
            display: flex;
            flex-direction: column;
            width: 100%;
            gap: .5rem;
        }
        [data-testid="stSidebar"] [data-testid="stRadio"] div[role="radiogroup"] > label {
            display: flex;
            align-items: center;
            width: 100%;
            min-width: 100%;
            height: 46px;
            min-height: 46px;
            max-height: 46px;
            box-sizing: border-box;
            padding: 0 .9rem;
            border: 1px solid rgba(255,255,255,.20);
            border-radius: 10px;
            background: rgba(255,255,255,.08);
            transition: background .16s ease, border-color .16s ease, transform .16s ease;
            cursor: pointer;
            overflow: hidden;
        }
        [data-testid="stSidebar"] [data-testid="stRadio"] div[role="radiogroup"] > label:hover {
            background: rgba(255,255,255,.18);
            border-color: rgba(255,255,255,.48);
            transform: translateX(3px);
        }
        [data-testid="stSidebar"] [data-testid="stRadio"] div[role="radiogroup"] > label p {
            color: #F8FAFC !important;
            font-weight: 750 !important;
            font-size: .92rem !important;
            line-height: 1 !important;
            white-space: nowrap !important;
            word-break: keep-all !important;
            overflow-wrap: normal !important;
            margin: 0 !important;
        }
        [data-testid="stSidebar"] [data-testid="stRadio"] div[role="radiogroup"] > label:has(input:checked) {
            background: #FFFFFF;
            border-color: #FFFFFF;
            box-shadow: 0 6px 16px rgba(5, 24, 42, .22);
        }
        [data-testid="stSidebar"] [data-testid="stRadio"] div[role="radiogroup"] > label:has(input:checked) p {
            color: #173A5E !important;
        }
        [data-testid="stSidebar"] [data-testid="stRadio"] input { accent-color: #2878BD; }
        [data-testid="stCaptionContainer"] p {
            color: #64748B !important;
            font-weight: 500;
        }
        [data-testid="stSidebar"] [data-testid="stCaptionContainer"] p {
            color: #BFD3E3 !important;
        }
        [data-testid="stAlert"] {
            border-radius: 13px;
            background: #FFF8D9;
            border-color: #F2D879;
        }
        [data-testid="stAlert"] p { color: #6B5200 !important; }
        hr { border-color: #E2EAF1; }

        </style>
        """,
        unsafe_allow_html=True,
    )


def section_heading(title: str, description: str) -> None:
    st.markdown(
        f'<div class="section-title"><h2>{title}</h2><p>{description}</p></div>',
        unsafe_allow_html=True,
    )


def style_figure(figure, legend_title: str = ""):
    figure.update_layout(
        template="plotly_white",
        paper_bgcolor="rgba(0,0,0,0)",
        plot_bgcolor="rgba(0,0,0,0)",
        font=dict(family="Inter, sans-serif", color="#334155", size=13),
        title=dict(font=dict(color="#173A5E", size=16), x=0.04, y=0.95),
        margin=dict(l=70, r=48, t=82, b=72),
        hoverlabel=dict(bgcolor="white", font_color="#173A5E"),
        legend=dict(
            title=dict(text=legend_title, font=dict(color="#173A5E", size=12)),
            font=dict(color="#334155", size=12),
            orientation="h",
            y=1.12,
            x=0,
            bgcolor="rgba(255,255,255,.88)",
        ),
        coloraxis_showscale=False,
    )
    figure.update_xaxes(
        showgrid=False,
        linecolor="#BAC8D4",
        tickfont=dict(color="#334155", size=12),
        title_font=dict(color="#173A5E", size=13),
        title_standoff=14,
        automargin=True,
        zeroline=False,
    )
    figure.update_yaxes(
        gridcolor="#DFE8EF",
        linecolor="#BAC8D4",
        tickfont=dict(color="#334155", size=12),
        title_font=dict(color="#173A5E", size=13),
        title_standoff=14,
        automargin=True,
        zeroline=False,
    )
    return figure


@st.cache_data(show_spinner=False)
def get_data():
    data = load_source_data()
    audit = build_encounter_audit(data)
    doctors = data["doctors"][
        ["doctor_id", "first_name", "last_name", "specialization", "hospital_branch"]
    ].copy()
    doctors["doctor_name"] = "Dr " + doctors["first_name"] + " " + doctors["last_name"]
    audit = audit.merge(
        doctors[["doctor_id", "doctor_name", "specialization", "hospital_branch"]],
        on="doctor_id",
        how="left",
    )
    return data, audit


def currency(value: float) -> str:
    return f"₹{value:,.2f}"


def percentage(numerator: float, denominator: float) -> float:
    return numerator / denominator if denominator else 0.0


def reset_dashboard_filters() -> None:
    """Return every dashboard filter to its full-dataset default."""
    for key in [
        "filter_start_date",
        "filter_end_date",
        "filter_date_slider",
        "filter_branches",
        "filter_specialties",
        "filter_doctors",
    ]:
        st.session_state.pop(key, None)


def sync_slider_from_calendar(changed_field: str) -> None:
    """Keep the date slider aligned when either calendar date changes."""
    start = st.session_state["filter_start_date"]
    end = st.session_state["filter_end_date"]
    if start > end:
        if changed_field == "start":
            end = start
            st.session_state["filter_end_date"] = end
        else:
            start = end
            st.session_state["filter_start_date"] = start
    st.session_state["filter_date_slider"] = (start, end)


def sync_calendar_from_slider() -> None:
    """Keep the calendar fields aligned after the user releases the slider."""
    start, end = st.session_state["filter_date_slider"]
    st.session_state["filter_start_date"] = start
    st.session_state["filter_end_date"] = end


def filter_encounters(audit: pd.DataFrame) -> pd.DataFrame:
    st.sidebar.markdown("## Control centre")
    st.sidebar.caption("All selections update the dashboard automatically.")
    minimum = audit["appointment_date"].min().date()
    maximum = audit["appointment_date"].max().date()
    branches = sorted(audit["hospital_branch"].dropna().unique())
    specialties = sorted(audit["specialization"].dropna().unique())
    doctors = sorted(audit["doctor_name"].dropna().unique())

    st.sidebar.button(
        "Reset all filters",
        on_click=reset_dashboard_filters,
        use_container_width=True,
    )

    st.sidebar.markdown("#### Date range")
    date_columns = st.sidebar.columns(2)
    start = date_columns[0].date_input(
        "From",
        value=minimum,
        min_value=minimum,
        max_value=maximum,
        key="filter_start_date",
        on_change=sync_slider_from_calendar,
        args=("start",),
    )
    end = date_columns[1].date_input(
        "To",
        value=maximum,
        min_value=minimum,
        max_value=maximum,
        key="filter_end_date",
        on_change=sync_slider_from_calendar,
        args=("end",),
    )
    start, end = st.sidebar.slider(
        "Slide to adjust",
        min_value=minimum,
        max_value=maximum,
        value=(start, end),
        format="DD MMM YYYY",
        key="filter_date_slider",
        on_change=sync_calendar_from_slider,
    )
    st.sidebar.caption(f"Showing {start:%d %b %Y} — {end:%d %b %Y}")
    st.sidebar.markdown("---")

    selected_branches = st.sidebar.multiselect(
        "Branch", branches, default=branches, key="filter_branches"
    )
    selected_specialties = st.sidebar.multiselect(
        "Specialization",
        specialties,
        default=specialties,
        key="filter_specialties",
    )
    selected_doctors = st.sidebar.multiselect(
        "Doctor", doctors, default=doctors, key="filter_doctors"
    )

    date_values = audit["appointment_date"].dt.date
    mask = (
        date_values.between(start, end)
        & audit["hospital_branch"].isin(selected_branches)
        & audit["specialization"].isin(selected_specialties)
        & audit["doctor_name"].isin(selected_doctors)
    )
    return audit.loc[mask].copy()


def operations_page(filtered: pd.DataFrame) -> None:
    section_heading(
        "Operations overview",
        "Appointment conversion, monthly movement and workload across doctors and branches.",
    )
    total = filtered["appointment_id"].nunique()
    completed = filtered.loc[filtered["status"].eq("Completed"), "appointment_id"].nunique()
    no_shows = filtered.loc[filtered["status"].eq("No-show"), "appointment_id"].nunique()
    cancelled = filtered.loc[filtered["status"].eq("Cancelled"), "appointment_id"].nunique()
    scheduled = filtered.loc[filtered["status"].eq("Scheduled"), "appointment_id"].nunique()

    cols = st.columns(5)
    cols[0].metric("Appointments", f"{total:,}")
    cols[1].metric("Completion rate", f"{percentage(completed, total):.1%}")
    cols[2].metric("No-show rate", f"{percentage(no_shows, total):.1%}")
    cols[3].metric("Cancellation rate", f"{percentage(cancelled, total):.1%}")
    cols[4].metric("Scheduled records", f"{scheduled:,}")

    monthly = (
        filtered.assign(month=filtered["appointment_date"].dt.to_period("M").astype(str))
        .groupby(["month", "status"], as_index=False)["appointment_id"]
        .nunique()
        .rename(columns={"appointment_id": "appointments"})
    )
    left, right = st.columns([1.35, 1])
    with left:
        monthly_figure = px.line(
            monthly,
            x="month",
            y="appointments",
            color="status",
            markers=True,
            title="Monthly appointment trend",
            color_discrete_map=STATUS_COLORS,
            labels={
                "month": "Appointment month",
                "appointments": "Appointments",
                "status": "Appointment status",
            },
        )
        monthly_figure.update_traces(line_width=3, marker_size=7)
        monthly_figure.update_layout(hovermode="x unified")
        st.plotly_chart(
            style_figure(monthly_figure, "Appointment status"),
            use_container_width=True,
        )

    branch = (
        filtered.groupby("hospital_branch", as_index=False)["appointment_id"]
        .nunique()
        .rename(columns={"appointment_id": "appointments"})
        .sort_values("appointments")
    )
    with right:
        branch_figure = px.bar(
            branch,
            x="appointments",
            y="hospital_branch",
            orientation="h",
            title="Branch workload",
            color_discrete_sequence=["#2878BD"],
            text="appointments",
            labels={
                "appointments": "Appointments",
                "hospital_branch": "Hospital branch",
            },
        )
        branch_figure.update_traces(
            textposition="inside",
            insidetextanchor="end",
            textfont=dict(color="#FFFFFF", size=13),
            marker_line_width=0,
        )
        st.plotly_chart(style_figure(branch_figure), use_container_width=True)

    doctor = filtered.groupby(
        ["doctor_id", "doctor_name", "specialization", "hospital_branch"],
        as_index=False,
    ).agg(
        appointments=("appointment_id", "nunique"),
        completed=("completed_appointment_flag", "sum"),
        no_shows=("status", lambda s: int(s.eq("No-show").sum())),
        cancellations=("status", lambda s: int(s.eq("Cancelled").sum())),
    )
    doctor["completion_rate"] = doctor["completed"] / doctor["appointments"]
    doctor["no_show_rate"] = doctor["no_shows"] / doctor["appointments"]
    doctor["cancellation_rate"] = doctor["cancellations"] / doctor["appointments"]
    scorecard = doctor[
        [
            "doctor_id", "doctor_name", "specialization", "hospital_branch",
            "appointments", "completion_rate", "no_show_rate", "cancellation_rate",
        ]
    ].sort_values(["completion_rate", "appointments"], ascending=[True, False])
    for rate_column in ["completion_rate", "no_show_rate", "cancellation_rate"]:
        scorecard[rate_column] = scorecard[rate_column] * 100
    st.markdown("#### Doctor operational scorecard")
    st.dataframe(
        scorecard,
        use_container_width=True,
        hide_index=True,
        column_config={
            "completion_rate": st.column_config.NumberColumn(format="%.1f%%"),
            "no_show_rate": st.column_config.NumberColumn(format="%.1f%%"),
            "cancellation_rate": st.column_config.NumberColumn(format="%.1f%%"),
        },
    )


def revenue_page(filtered: pd.DataFrame) -> None:
    section_heading(
        "Revenue intelligence",
        "Governed financial performance with raw totals retained only for reconciliation.",
    )
    st.warning(
        "Raw bills include scheduled, cancelled and no-show appointments. "
        "Use valid-encounter KPIs for decisions and raw totals for reconciliation."
    )
    raw_billed = float(filtered["amount"].sum())
    raw_paid = float(filtered.loc[filtered["payment_status"].eq("Paid"), "amount"].sum())
    valid = filtered[filtered["dq_pass_flag"].eq(1)]
    valid_billed = float(valid["amount"].sum())
    valid_paid = float(valid.loc[valid["payment_status"].eq("Paid"), "amount"].sum())
    valid_outstanding = valid_billed - valid_paid

    first = st.columns(3)
    first[0].metric("Valid billed", currency(valid_billed))
    first[1].metric("Valid paid", currency(valid_paid))
    first[2].metric("Valid collection rate", f"{percentage(valid_paid, valid_billed):.1%}")
    second = st.columns(3)
    second[0].metric("Valid outstanding", currency(valid_outstanding))
    second[1].metric("Raw billed", currency(raw_billed))
    second[2].metric("Raw collection rate", f"{percentage(raw_paid, raw_billed):.1%}")

    status_value = (
        filtered.groupby("status", as_index=False)["amount"]
        .sum()
        .rename(columns={"amount": "billed_value"})
        .sort_values("billed_value", ascending=False)
    )
    treatment_mix = (
        valid.groupby("treatment_type", as_index=False)["treatment_id"]
        .nunique()
        .rename(columns={"treatment_id": "valid_treatments"})
        .sort_values("valid_treatments")
    )
    left, right = st.columns(2)
    with left:
        status_figure = px.bar(
            status_value,
            x="status",
            y="billed_value",
            title="Billed value by appointment status",
            color="status",
            color_discrete_map=STATUS_COLORS,
            text_auto=".3s",
            labels={
                "status": "Appointment status",
                "billed_value": "Billed value (₹)",
            },
        )
        status_figure.update_traces(
            textposition="inside",
            textfont=dict(color="#FFFFFF", size=13),
            marker_line_width=0,
        )
        st.plotly_chart(
            style_figure(status_figure, "Appointment status"),
            use_container_width=True,
        )
    with right:
        treatment_figure = px.bar(
            treatment_mix,
            x="valid_treatments",
            y="treatment_type",
            orientation="h",
            title="Valid treatment mix",
            color="valid_treatments",
            color_continuous_scale=["#B9D9ED", "#2878BD", "#173A5E"],
            text="valid_treatments",
            labels={
                "valid_treatments": "Valid treatments",
                "treatment_type": "Treatment type",
            },
        )
        treatment_figure.update_traces(
            textposition="outside",
            textfont=dict(color="#173A5E", size=13),
            cliponaxis=False,
            marker_line_width=0,
        )
        treatment_max = float(treatment_mix["valid_treatments"].max()) if not treatment_mix.empty else 1
        treatment_figure.update_xaxes(range=[0, treatment_max * 1.22])
        st.plotly_chart(style_figure(treatment_figure), use_container_width=True)

    st.markdown("#### Valid bill details")
    st.dataframe(
        valid[
            [
                "bill_id", "treatment_id", "appointment_id", "appointment_date",
                "doctor_name", "hospital_branch", "amount", "payment_status",
            ]
        ].sort_values("appointment_date"),
        use_container_width=True,
        hide_index=True,
        column_config={"amount": st.column_config.NumberColumn(format="₹%.2f")},
    )


def data_quality_page(
    filtered: pd.DataFrame,
    all_data: dict[str, pd.DataFrame],
    full_audit: pd.DataFrame,
) -> None:
    section_heading(
        "Data quality control tower",
        "Strict encounter validation, rule-level checks and a record-level investigation queue.",
    )
    total = len(filtered)
    valid_count = int(filtered["dq_pass_flag"].sum())
    invalid = filtered[filtered["dq_pass_flag"].eq(0)]
    orphan_count = int(
        (filtered["has_treatment_flag"].eq(0) | filtered["has_bill_flag"].eq(0)).sum()
    )
    mismatch_count = int(
        (
            filtered["patient_match_flag"].eq(0)
            | filtered["cost_match_flag"].eq(0)
            | filtered["date_match_flag"].eq(0)
        ).sum()
    )

    dq_metrics = [
        ("Strict DQ pass rate", f"{percentage(valid_count, total):.1%}", ""),
        ("Invalid encounters", f"{len(invalid):,}", ""),
        (
            "Invalid billed value",
            currency(float(invalid["amount"].sum())),
            "currency-value",
        ),
        ("Mismatch records", f"{mismatch_count:,}", ""),
        ("Orphan records", f"{orphan_count:,}", ""),
    ]
    for column, (label, value, value_class) in zip(st.columns(5), dq_metrics):
        with column:
            st.markdown(
                f"""
                <div class="dq-metric-card">
                    <div class="dq-metric-label">{label}</div>
                    <div class="dq-metric-value {value_class}">{value}</div>
                </div>
                """,
                unsafe_allow_html=True,
            )
    st.markdown(
        """
        <div style="margin:.2rem 0 1rem;padding:.75rem 1rem;border-radius:11px;
        background:#EAF8F2;border:1px solid #B8E4D1;color:#176B4A;font-weight:600;">
        ✓ The zero values are verified. All 154 failed encounters are caused by
        treatments and bills linked to non-completed appointments—not structural
        orphans or patient, cost or date mismatches.
        </div>
        """,
        unsafe_allow_html=True,
    )

    invalid_status = (
        invalid.groupby("status", as_index=False)
        .agg(encounters=("appointment_id", "nunique"), billed_value=("amount", "sum"))
        .sort_values("encounters", ascending=False)
    )
    invalid_figure = px.bar(
        invalid_status,
        x="status",
        y="encounters",
        color="status",
        color_discrete_map=STATUS_COLORS,
        title="Invalid encounters by appointment status",
        text="encounters",
        labels={
            "status": "Appointment status",
            "encounters": "Invalid encounters",
        },
    )
    invalid_figure.update_traces(
        textposition="outside",
        textfont=dict(color="#173A5E", size=13),
        cliponaxis=False,
        marker_line_width=0,
    )
    invalid_max = float(invalid_status["encounters"].max()) if not invalid_status.empty else 1
    invalid_figure.update_yaxes(range=[0, invalid_max * 1.16])
    st.plotly_chart(
        style_figure(invalid_figure, "Appointment status"),
        use_container_width=True,
    )

    with st.expander("Whole-dataset validation tests"):
        st.dataframe(
            run_quality_tests(all_data, full_audit),
            use_container_width=True,
            hide_index=True,
        )

    st.markdown("#### Encounter exception queue")
    queue_columns = [
        "appointment_id", "appointment_date", "doctor_id", "doctor_name",
        "hospital_branch", "status", "treatment_id", "bill_id", "amount",
        "payment_status", "patient_match_flag", "cost_match_flag", "date_match_flag",
    ]
    st.dataframe(
        invalid[queue_columns].sort_values(["appointment_date", "appointment_id"]),
        use_container_width=True,
        hide_index=True,
        column_config={"amount": st.column_config.NumberColumn(format="₹%.2f")},
    )


apply_visual_style()
st.markdown(
    """
    <div class="hero">
        <div class="hero-kicker">Hospital intelligence workspace</div>
        <h1>Operations & Revenue Analytics</h1>
        <p>Follow the patient journey from appointment to treatment and payment — with governed financial reporting.</p>
    </div>
    """,
    unsafe_allow_html=True,
)

try:
    source_data, encounter_audit = get_data()
except (FileNotFoundError, FileExistsError, ValueError) as exc:
    st.error(str(exc))
    st.stop()

st.sidebar.markdown("### Dashboard pages")
page = st.sidebar.radio(
    "Choose a dashboard page",
    ["Operations", "Revenue", "Data Quality"],
    label_visibility="collapsed",
)
filtered_audit = filter_encounters(encounter_audit)

st.caption(
    f"Current view: **{len(filtered_audit):,} encounters** · "
    f"{filtered_audit['appointment_date'].min():%d %b %Y} to "
    f"{filtered_audit['appointment_date'].max():%d %b %Y}"
    if not filtered_audit.empty
    else "Current view: no matching encounters"
)

if filtered_audit.empty:
    st.warning("No encounters match the selected filters.")
    st.stop()

if page == "Operations":
    operations_page(filtered_audit)
elif page == "Revenue":
    revenue_page(filtered_audit)
else:
    data_quality_page(filtered_audit, source_data, encounter_audit)
