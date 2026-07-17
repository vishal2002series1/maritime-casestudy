"""Vessel Detail Page — US-06 through US-12, US-19/20, provenance."""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent.parent.parent))

import streamlit as st
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
import json

from backend.services import api_gateway
from backend.config import ROLE_ACCESS, COMMERCIAL_ROLES, SAFETY_CATEGORIES
from backend.llm.client import is_configured as llm_configured
from backend.llm.services import summarize_vessel_evidence, explain_anomaly, recommend_options, interpret_messages

st.set_page_config(page_title="Vessel Detail — FDSS", page_icon="🚢", layout="wide")


@st.cache_resource
def initialize_data():
    return api_gateway.initialize_store()


store = initialize_data()

# Vessel selection
overview = api_gateway.get_fleet_overview(store)
vessel_options = {v["vessel_id"]: f"{v['vessel_name']} ({v['vessel_type']}) — Score: {v['attention_score']}"
                  for v in overview}

default_idx = 0
if "selected_vessel_id" in st.session_state:
    ids = list(vessel_options.keys())
    if st.session_state["selected_vessel_id"] in ids:
        default_idx = ids.index(st.session_state["selected_vessel_id"])

selected_id = st.selectbox("Select Vessel", options=list(vessel_options.keys()),
                           format_func=lambda x: vessel_options[x], index=default_idx)

data = api_gateway.get_vessel_detail(store, selected_id)
if not data:
    st.error("Vessel not found")
    st.stop()

vessel = data["vessel"]
st.title(f"🔍 {vessel['vessel_name']}")
st.caption(f"IMO: {vessel['imo_number']} · MMSI: {vessel['mmsi']} · Type: {vessel['vessel_type']} · "
           f"Flag: {vessel['flag_state']} · Class: {vessel['class_society']}")

role = st.session_state.get("active_role", "FOC_OPERATOR")

# --- AI Actions (Azure OpenAI) ---
if llm_configured():
    ai_col1, ai_col2, ai_col3 = st.columns(3)
    with ai_col1:
        if st.button("🤖 AI Summary", use_container_width=True):
            with st.spinner("Generating AI evidence summary..."):
                summary = summarize_vessel_evidence(store, selected_id)
                if summary:
                    st.session_state[f"vessel_ai_summary_{selected_id}"] = summary
    with ai_col2:
        if st.button("💡 AI Options", use_container_width=True):
            if data["exposures"]:
                top = data["exposures"][0]
                exp_text = f"{top['rule_name']} ({top['severity']}): {top.get('evidence_summaries','')}"
                with st.spinner("Generating decision options..."):
                    opts = recommend_options(store, selected_id, exp_text)
                    if opts:
                        st.session_state[f"vessel_ai_options_{selected_id}"] = opts
            else:
                st.info("No exposures to generate options for")
    with ai_col3:
        if st.button("📨 Interpret Messages", use_container_width=True):
            if data.get("messages"):
                with st.spinner("Interpreting fleet messages..."):
                    result = interpret_messages(data["messages"][:10])
                    if result:
                        st.session_state[f"vessel_ai_messages_{selected_id}"] = result

    # Display AI results
    if f"vessel_ai_summary_{selected_id}" in st.session_state:
        with st.expander("🤖 AI Evidence Summary", expanded=True):
            st.markdown(st.session_state[f"vessel_ai_summary_{selected_id}"])
            st.caption("AI-generated — verify against source evidence. Advisory only (C-OA-01).")
    if f"vessel_ai_options_{selected_id}" in st.session_state:
        with st.expander("💡 AI Decision Options", expanded=False):
            st.markdown(st.session_state[f"vessel_ai_options_{selected_id}"])
            st.caption("Human authority required for all decisions (C-OA-05).")
    if f"vessel_ai_messages_{selected_id}" in st.session_state:
        with st.expander("📨 AI Message Interpretation", expanded=False):
            st.markdown(st.session_state[f"vessel_ai_messages_{selected_id}"])
            st.caption("AI interpretation of unstructured messages — verify against source.")

# --- Active Exposures ---
if data["exposures"]:
    st.subheader("⚠️ Active Exposures")
    for exp in data["exposures"]:
        sev_colors = {"CRITICAL": "red", "HIGH": "orange", "MEDIUM": "yellow", "LOW": "green"}
        sev_icon = {"CRITICAL": "🔴", "HIGH": "🟠", "MEDIUM": "🟡", "LOW": "🟢"}.get(exp["severity"], "⚪")

        with st.container(border=True):
            c1, c2 = st.columns([4, 1])
            with c1:
                st.markdown(f"{sev_icon} **{exp['rule_name']}** — {exp['domain']}")
                summaries = json.loads(exp["evidence_summaries"]) if isinstance(exp["evidence_summaries"], str) else []
                for s in summaries:
                    st.markdown(f"  📎 {s}")
                authorities = json.loads(exp["authority_roles"]) if isinstance(exp["authority_roles"], str) else []
                if authorities:
                    st.caption(f"🔑 Authority required: **{', '.join(authorities)}**")
            with c2:
                if exp["decision_window_minutes"]:
                    h = exp["decision_window_minutes"] / 60
                    st.metric("Decision Window", f"{h:.0f}h" if h >= 1 else f"{exp['decision_window_minutes']}m")

            # Decision buttons (US-19, US-20)
            bcol1, bcol2, bcol3 = st.columns(3)
            with bcol1:
                if st.button("✅ Record Decision", key=f"dec_{exp['exposure_id']}"):
                    st.session_state[f"show_decision_{exp['exposure_id']}"] = True
            with bcol2:
                is_safety = bool(exp.get("is_safety_category"))
                is_commercial = role in COMMERCIAL_ROLES
                defer_disabled = is_safety and is_commercial
                if st.button("⏸️ Defer", key=f"def_{exp['exposure_id']}",
                             disabled=defer_disabled,
                             help="Commercial roles cannot defer safety events (C-SC-02)" if defer_disabled else None):
                    st.session_state[f"show_defer_{exp['exposure_id']}"] = True
            with bcol3:
                if st.button("🔺 Escalate to DPA", key=f"esc_{exp['exposure_id']}"):
                    decision_id = api_gateway.record_decision(
                        vessel_id=selected_id,
                        condition_ref=exp["exposure_id"],
                        decision_text=f"Escalated to DPA: {exp['rule_name']}",
                        decision_type="ESCALATE",
                        evidence_ids=json.loads(exp["evidence_ids"]) if isinstance(exp["evidence_ids"], str) else [],
                        authority_role="DPA",
                        operator_id=st.session_state.get("operator_id", "unknown"),
                        operator_role=role,
                    )
                    st.success(f"Escalation recorded: {decision_id}")

            # Decision recording form
            if st.session_state.get(f"show_decision_{exp['exposure_id']}"):
                with st.form(f"form_dec_{exp['exposure_id']}"):
                    st.markdown("**Record Decision**")
                    dec_text = st.text_area("Decision & Rationale")
                    dec_type = st.selectbox("Decision Type", ["PROCEED", "REJECT"])
                    auth = st.text_input("Authority Role", value=authorities[0] if authorities else "")
                    if st.form_submit_button("Submit Decision"):
                        did = api_gateway.record_decision(
                            vessel_id=selected_id, condition_ref=exp["exposure_id"],
                            decision_text=dec_text, decision_type=dec_type,
                            evidence_ids=json.loads(exp["evidence_ids"]) if isinstance(exp["evidence_ids"], str) else [],
                            authority_role=auth,
                            operator_id=st.session_state.get("operator_id", "unknown"),
                            operator_role=role,
                        )
                        st.success(f"Decision recorded: {did}")
                        st.session_state[f"show_decision_{exp['exposure_id']}"] = False

            # Deferral form (US-20)
            if st.session_state.get(f"show_defer_{exp['exposure_id']}"):
                with st.form(f"form_def_{exp['exposure_id']}"):
                    st.markdown("**Record Deferral**")
                    defer_reason = st.text_area("Deferral Reason")
                    defer_hours = st.number_input("Deferral Duration (hours)", min_value=1, max_value=72, value=12)
                    if st.form_submit_button("Submit Deferral"):
                        from datetime import datetime, timedelta
                        expires = (datetime.utcnow() + timedelta(hours=defer_hours)).isoformat() + "Z"
                        did = api_gateway.record_decision(
                            vessel_id=selected_id, condition_ref=exp["exposure_id"],
                            decision_text=f"Deferred: {defer_reason}", decision_type="DEFER",
                            evidence_ids=json.loads(exp["evidence_ids"]) if isinstance(exp["evidence_ids"], str) else [],
                            authority_role=role,
                            operator_id=st.session_state.get("operator_id", "unknown"),
                            operator_role=role,
                            deferral_reason=defer_reason, deferral_expires=expires,
                        )
                        st.success(f"Deferral recorded (expires in {defer_hours}h): {did}")
                        st.session_state[f"show_defer_{exp['exposure_id']}"] = False

# --- Evidence Tabs (US-06) ---
st.subheader("📁 Evidence Investigation")
tabs = st.tabs(["Timeline", "Telemetry", "Bunker & Fuel", "Crew", "Cargo & Reefer",
                 "Certificates", "Port Notices", "Emissions", "Cyber", "Messages", "Ontology"])

# Tab 0: Timeline (US-07)
with tabs[0]:
    st.markdown("**Voyage & Port-Call Timeline** — planned vs. actual (US-07)")
    events = []
    for v in data["voyages"]:
        if v.get("planned_departure_utc"):
            events.append({"Time": v["planned_departure_utc"], "Type": "Voyage Departure (Planned)",
                           "Detail": f"{v['voyage_id']}: {v.get('origin_port', '?')} → {v.get('destination_port', '?')}",
                           "Source": "VOYAGE"})
        if v.get("latest_eta"):
            events.append({"Time": v["latest_eta"], "Type": "Voyage ETA (Latest)",
                           "Detail": f"{v['voyage_id']}: {v.get('destination_port', '?')}",
                           "Source": "VOYAGE"})
    for pc in data["port_calls"]:
        if pc.get("eta_reported"):
            events.append({"Time": pc["eta_reported"], "Type": f"Port Call ({pc.get('call_type', '?')})",
                           "Detail": f"{pc['port_code']} — {pc.get('service_plan', '')}",
                           "Source": f"VOYAGE (basis: {pc.get('eta_time_basis', 'unknown')})"})
    for inc in data["incidents"]:
        events.append({"Time": inc.get("event_date", ""), "Type": "Incident",
                       "Detail": f"{inc['severity_band']}: {inc['summary']}",
                       "Source": "INCIDENT"})

    if events:
        df_events = pd.DataFrame(events).sort_values("Time")
        st.dataframe(df_events, use_container_width=True, hide_index=True)

        # Provenance note on each event
        with st.expander("ℹ️ Provenance — timestamps & source systems (US-24)"):
            st.markdown("Each timeline event shows its **source system** and **time basis**. "
                       "Events with `LOCAL_REPORTED` time basis may have timezone ambiguity.")
    else:
        st.info("No timeline events available")

# Tab 1: Telemetry (US-06)
with tabs[1]:
    st.markdown("**Engine Telemetry** — trends + work orders side-by-side (US-06)")
    if data["engine_telemetry"]:
        df_tel = pd.DataFrame(data["engine_telemetry"])
        tags = df_tel["equipment_tag"].unique().tolist()
        selected_tags = st.multiselect("Equipment Tags", tags, default=tags[:3] if len(tags) >= 3 else tags)

        if selected_tags:
            df_filtered = df_tel[df_tel["equipment_tag"].isin(selected_tags)]
            fig = px.line(df_filtered, x="event_time_utc", y="value", color="equipment_tag",
                         title="Telemetry Readings Over Time")
            fig.update_layout(xaxis_title="Time (UTC)", yaxis_title="Value")
            st.plotly_chart(fig, use_container_width=True)

            # Source provenance
            with st.expander("ℹ️ Telemetry provenance"):
                st.caption(f"Source: ENG_HIST | Records: {len(df_filtered)} | "
                          f"Latency: event_time vs received_time may differ by 2-19 min")

            # AI Anomaly explanation
            if llm_configured() and selected_tags:
                if st.button("🤖 Explain Telemetry Pattern", key="ai_telem"):
                    stats = df_filtered.groupby("equipment_tag")["value"].agg(["mean", "max", "min", "count"])
                    anomaly_desc = f"Tags: {', '.join(selected_tags)}. Stats:\n{stats.to_string()}"
                    with st.spinner("Analyzing telemetry pattern..."):
                        explanation = explain_anomaly(store, selected_id, anomaly_desc)
                        if explanation:
                            st.info(explanation)
                            st.caption("AI analysis — does not constitute a technical determination (C-OA-02).")
    else:
        st.info("No telemetry data")

    # Work orders alongside
    if data["work_orders"]:
        st.markdown("**Open Work Orders** (from PMS)")
        df_wo = pd.DataFrame(data["work_orders"])
        st.dataframe(df_wo[["work_order_id", "asset", "work_description", "priority", "status",
                           "due_date", "required_spare_part"]],
                    use_container_width=True, hide_index=True)

# Tab 2: Bunker (US-09)
with tabs[2]:
    st.markdown("**Bunker & Fuel Reconciliation** (US-09)")
    if data["bunker_deliveries"]:
        st.markdown("**Deliveries**")
        df_bd = pd.DataFrame(data["bunker_deliveries"])
        display_cols = ["delivery_id", "port_code", "delivery_time", "supplier", "fuel_grade",
                       "ordered_quantity_tonnes", "delivered_quantity_tonnes",
                       "vessel_received_quantity_tonnes", "sample_id"]
        available_cols = [c for c in display_cols if c in df_bd.columns]
        st.dataframe(df_bd[available_cols], use_container_width=True, hide_index=True)

        # Highlight discrepancies (US-25: conflict visibility)
        for _, row in df_bd.iterrows():
            delivered = row.get("delivered_quantity_tonnes")
            received = row.get("vessel_received_quantity_tonnes")
            if delivered and received and delivered > 0:
                diff = abs(delivered - received) / delivered * 100
                if diff > 2.0:
                    st.warning(f"🔴 CONFLICTED: {row['delivery_id']} — delivered {delivered:.1f}t "
                              f"vs received {received:.1f}t ({diff:.1f}% variance). "
                              f"Both values shown (C-EI-03).")

    if data["fuel_lab_results"]:
        st.markdown("**Lab Results**")
        df_lab = pd.DataFrame(data["fuel_lab_results"])
        st.dataframe(df_lab[["lab_result_id", "sample_id", "test_name", "test_value",
                            "unit", "exercise_limit", "result_issued_at"]],
                    use_container_width=True, hide_index=True)
        # Highlight exceedances
        for _, row in df_lab.iterrows():
            if row.get("exercise_limit") and row.get("test_value"):
                if row["test_value"] > row["exercise_limit"]:
                    st.error(f"⚠️ {row['test_name']}: {row['test_value']} EXCEEDS limit {row['exercise_limit']} "
                            f"(sample {row['sample_id']})")
        # Pending lab results
        pending_samples = set(d.get("sample_id") for d in data["bunker_deliveries"] if d.get("sample_id"))
        lab_samples = set(r.get("sample_id") for r in data["fuel_lab_results"])
        missing = pending_samples - lab_samples
        if missing:
            st.warning(f"Pending lab confirmation for samples: {', '.join(missing)} (C-EI-04)")

    if data["bunker_inventory"]:
        st.markdown("**Current Inventory (ROB)**")
        df_inv = pd.DataFrame(data["bunker_inventory"])
        st.dataframe(df_inv[["tank_id", "fuel_grade", "rob_tonnes", "measurement_method",
                            "temperature_c", "density_kg_m3", "snapshot_time"]],
                    use_container_width=True, hide_index=True)
        with st.expander("ℹ️ Measurement method note"):
            st.caption("Different measurement methods (SOUNDING, FLOWMETER_BALANCE, TANK_GAUGE) "
                      "may produce different readings for the same tank. "
                      "Both values shown when conflicting (C-EI-03).")

# Tab 3: Crew (US-11) — role-restricted
with tabs[3]:
    allowed = ROLE_ACCESS.get("crew_detail", set())
    if role in allowed:
        st.markdown("**Crew Assignments & Rest Hours** (US-11)")
        if data["crew"]:
            df_crew = pd.DataFrame(data["crew"])
            st.dataframe(df_crew, use_container_width=True, hide_index=True)
            st.caption("Personal identifiers minimized (C-SP-01) — only crew_ref, rank, and assignment shown")

            # Rest hours
            if data["hours_of_rest"]:
                st.markdown("**Hours of Rest** (rolling compliance)")
                df_rest = pd.DataFrame(data["hours_of_rest"])
                # Flag low rest hours
                low_rest = df_rest[df_rest["rest_hours_24h"] < 10.0] if "rest_hours_24h" in df_rest.columns else pd.DataFrame()
                if not low_rest.empty:
                    st.warning(f"⚠️ {len(low_rest)} rest records below 10h/24h threshold (STCW)")
                st.dataframe(df_rest.head(30), use_container_width=True, hide_index=True)
        else:
            st.info("No crew data available")
    else:
        st.warning("🔒 Crew data restricted to Crewing Manager, DPA, and Fleet Director roles (SEC-06)")

# Tab 4: Cargo & Reefer (US-10)
with tabs[4]:
    st.markdown("**Cargo Manifest & Reefer Status** (US-10)")
    if data["cargo"]:
        st.markdown(f"**Cargo Items** ({len(data['cargo'])} records)")
        df_cargo = pd.DataFrame(data["cargo"])
        st.dataframe(df_cargo[["cargo_unit_id", "cargo_type", "load_port", "discharge_port",
                              "declared_weight_tonnes", "stow_location", "special_handling"]].head(20),
                    use_container_width=True, hide_index=True)

    if data["reefer_status"]:
        st.markdown("**Reefer Container Status**")
        df_reefer = pd.DataFrame(data["reefer_status"])
        st.dataframe(df_reefer[["container_id", "setpoint_c", "supply_temperature_c",
                               "return_temperature_c", "power_status", "alarm_code",
                               "event_time_utc"]].head(20),
                    use_container_width=True, hide_index=True)

    if data["dangerous_goods"]:
        st.markdown("**Dangerous Goods Declarations**")
        df_dg = pd.DataFrame(data["dangerous_goods"])
        st.dataframe(df_dg[["declaration_id", "un_number", "proper_shipping_name",
                           "imdg_class", "packing_group", "stow_location"]],
                    use_container_width=True, hide_index=True)

# Tab 5: Certificates (US-08)
with tabs[5]:
    st.markdown("**Certificates & Survey Status** (US-08)")
    if data["certificates"]:
        df_cert = pd.DataFrame(data["certificates"])
        st.dataframe(df_cert[["certificate_id", "certificate_type", "issuing_authority",
                             "valid_from", "valid_to", "survey_window_start", "survey_window_end",
                             "document_status"]],
                    use_container_width=True, hide_index=True)
        # Flag expiring certificates
        from dateutil.parser import parse as parse_dt
        for _, c in df_cert.iterrows():
            if c.get("valid_to"):
                try:
                    exp_date = parse_dt(c["valid_to"])
                    ref = parse_dt("2026-06-12T23:59:59Z")
                    if exp_date < ref:
                        days = (ref - exp_date).days
                        st.error(f"🔴 {c['certificate_type']} expired or expiring within window "
                                f"(valid_to: {c['valid_to']}, {days} days before window end)")
                except Exception:
                    pass
    else:
        st.info("No certificate data")

# Tab 6: Port Notices (US-12)
with tabs[6]:
    st.markdown("**Port Notices & Agent Messages** (US-12)")
    if data["port_notices"]:
        for pn in data["port_notices"]:
            with st.container(border=True):
                st.markdown(f"**{pn.get('port_code', '?')}** — {pn.get('subject', 'No subject')}")
                st.markdown(pn.get("message", ""))
                st.caption(f"Revision: {pn.get('revision', '?')} · Time: {pn.get('message_time', '?')} · "
                          f"Agent: {pn.get('agent_reference', '?')}")
                if "UTC" not in str(pn.get("message_time", "")):
                    st.warning("⚠️ Message time may not include UTC offset (C-EI-01)")
    else:
        st.info("No port notices for this vessel's ports")

# Tab 7: Emissions (US-37)
with tabs[7]:
    st.markdown("**Emissions Evidence** (US-37)")
    if data["emissions"]:
        df_em = pd.DataFrame(data["emissions"])
        fig = px.bar(df_em, x="record_date", y="reported_co2_tonnes", color="data_source",
                    title="Daily CO₂ Emissions by Data Source")
        st.plotly_chart(fig, use_container_width=True)
        st.dataframe(df_em[["record_date", "fuel_grade", "fuel_consumed_tonnes", "distance_nm",
                           "reported_co2_tonnes", "data_source", "submitted_at"]],
                    use_container_width=True, hide_index=True)
        with st.expander("ℹ️ Emissions provenance (US-26: derived value transparency)"):
            st.markdown("CO₂ = fuel_consumed × emission_factor. "
                       "Emission factors from `reference/emission_factors.csv`. "
                       "Data source field indicates origin: NOON_REPORT, BUNKER_BALANCE, or FLOWMETER. "
                       "**Classification: DERIVED** — formula and inputs accessible.")
    else:
        st.info("No emissions data")

    if data["ballast_water"]:
        st.markdown("**Ballast Water Operations**")
        df_bw = pd.DataFrame(data["ballast_water"])
        st.dataframe(df_bw[["operation_id", "operation_type", "volume_m3", "management_method",
                           "record_status", "operation_time"]],
                    use_container_width=True, hide_index=True)

# Tab 8: Cyber (US-34) — role-restricted
with tabs[8]:
    allowed_cyber = ROLE_ACCESS.get("cyber_events", set())
    if role in allowed_cyber:
        st.markdown("**Cyber Security Events** (US-34)")
        if data["cyber_events"]:
            df_cyber = pd.DataFrame(data["cyber_events"])
            st.dataframe(df_cyber[["event_id", "event_time", "event_type", "system_zone",
                                  "account_or_device", "source_address"]],
                        use_container_width=True, hide_index=True)

            # Overlay with vendor events (US-36)
            if data["vendor_events"]:
                st.markdown("**Vendor Service Events** (for correlation — US-36)")
                df_vendor = pd.DataFrame(data["vendor_events"])
                st.dataframe(df_vendor, use_container_width=True, hide_index=True)
        else:
            st.info("No cyber events")
    else:
        st.warning("🔒 Cyber event data restricted to Cyber/IT-OT and Fleet Director roles (SEC-10)")

# Tab 9: Messages
with tabs[9]:
    st.markdown("**Fleet Messages**")
    if data["messages"]:
        for msg in data["messages"][:20]:
            with st.container(border=True):
                st.markdown(f"**{msg.get('subject', 'No subject')}** — {msg.get('sender_role', '?')}")
                st.markdown(msg.get("body", "")[:500])
                st.caption(f"Time: {msg.get('message_time', '?')} · Source: {msg.get('source_system_msg', '?')}")
    else:
        st.info("No fleet messages")

# Tab 10: Ontology
with tabs[10]:
    st.markdown("**Ontology graph view**")
    graph = getattr(store, "ontology_graph", None)
    if not graph:
        st.warning("Ontology graph is not available")
        if getattr(store, "ontology_error", None):
            st.caption(f"Ontology error: {store.ontology_error}")
    else:
        edges = store.ontology_edges
        voyage_ids = [e.get("Target") for e in edges if e.get("Label") == "has_voyage" and e.get("Source") == selected_id]
        port_call_ids = [e.get("Target") for e in edges if e.get("Label") == "has_port_call" and e.get("Source") in voyage_ids]
        port_codes = [e.get("Target") for e in edges if e.get("Label") == "calls_port" and e.get("Source") in port_call_ids]
        exp_count = len([e for e in edges if e.get("Label") == "exposure_of" and e.get("Target") == selected_id])

        st.metric("Voyages linked", len(voyage_ids))
        st.metric("Port calls linked", len(port_call_ids))
        st.metric("Ports linked", len(set(port_codes)))
        st.metric("Exposures linked", exp_count)
