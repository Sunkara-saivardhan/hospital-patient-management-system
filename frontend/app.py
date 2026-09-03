import streamlit as st
import requests
import pandas as pd
from datetime import date, time
import os
from dotenv import load_dotenv

load_dotenv()
# =====================================================
# CONFIG
# =====================================================
API_URL = os.getenv("API_URL","http://127.0.0.1:8000")

st.set_page_config(page_title="Hospital Management System", page_icon="🏥", layout="wide")

# ---------- Custom CSS ----------
st.markdown("""
<style>
    .main-title {
        font-size: 38px; font-weight: bold; text-align: center;
        color: #2EC1; margin-bottom: 5px;
    }
    .sub-title {
        text-align: center; color: #7F8C8D; font-size: 16px; margin-bottom: 25px;
    }
    div[data-testid="stMetric"] {
        background: linear-gradient(135deg, #1f2937 0%, #374151 100%);
        padding: 20px; border-radius: 10px;
        box-shadow: 0 4px 12px rgba(0,0,0,0.3);
    }
    div[data-testid="stMetricValue"] { color: #2E86C1; }
    div[data-testid="stMetricLabel"] { color: #9CA3AF !important; }
</style>
""", unsafe_allow_html=True)

# =====================================================
# API HELP — every request goes through these
# =====================================================
@st.cache_data(ttl=30)
def api_get(path: str):
    try:
        res = requests.get(f"{API_URL}{path}", timeout=60)
        return res.json() if res.ok else {"__error__": res.text}
    except requests.exceptions.ConnectionError:
        return {"__error__": "Cannot reach backend. Is the server running?"}

def api_write(method: str, path: str, payload=None):
    """POST / PUT / DELETE with unified error handling"""
    try:
        res = requests.request(method, f"{API_URL}{path}", json=payload, timeout=60)
        return res.ok, (res.json() if res.ok else _extract_error(res))
    except requests.exceptions.ConnectionError:
        return False, "Cannot reach backend. Is the server running?"

def _extract_error(res):
    """Fast errors come as {"detail": "..."} or {"detail": [{...}]} (422)"""
    try:
        detail = res.json().get("detail", res.text)
        if isinstance(detail, list):
            return "; ".join(f"{d['loc'][-1]}: {d['msg']}" for d in detail)
        return detail
    except Exception:
        return res.text


# =====================================================
# REUSABLE FIELD RENDERER (kills the copy-paste)
# =====================================================
def render_fields(fields, prefix, existing: dict | None = None):
    """Render widgets for the given fields. Returns payload dict."""
    payload = {}
    for field in fields:
        key = f"{prefix}_{field}"
        val = (existing or {}).get(field)

        if field in ("age", "patient_id", "doctor_id"):
            payload[field] = st.number_input(
                field.replace("_", " ").upper(), min_value=0,
                value=val or 0, key=key)

        elif field == "gender":
            idx = ["Male", "Female", "Other"].index(val) if val in ("Male", "Female", "Other") else 0
            payload[field] = st.selectbox("GENDER", ["Male", "Female", "Other"], index=idx, key=key)

        elif field == "status":
            opts = ["booked", "completed", "cancelled"]
            idx = opts.index(val) if val in opts else 0
            payload[field] = st.selectbox("STATUS", opts, index=idx, key=key)

        elif field == "appointment_date":
            d = val if isinstance(val, date) else date.today()
            payload[field] = st.date_input("APPOINTMENT DATE", value=d, key=key).strftime("%Y-%m-%d")

        elif field == "appointment_time":
            t = val if isinstance(val, time) else time(9, 0)
            payload[field] = st.time_input("APPOINTMENT TIME", value=t, key=key).strftime("%H:%M:%S")

        else:
            payload[field] = st.text_input(field.replace("_", " ").upper(),
                                           value=val or "", key=key)
    return payload


# =====================================================
# GENERIC CRUD SECTION
# =====================================================
def crud_section(title, endpoint, fields, icon="📋"):
    st.markdown(f'<div class="main-title">{icon} {title}</div>', unsafe_allow_html=True)
    tabs = st.tabs(["📋 View All", "🔍 Get By ID", "➕ Add", "✏️ Update", "🗑️ Delete"])

    # ---------------- VIEW ALL ----------------
    with tabs[0]:
        data = api_get(f"/{endpoint}")
        if "__error__" in data:
            st.error(data["__error__"])
        elif not data:
            st.info("No records yet — add one in the **Add** tab!")
        else:
            df = pd.DataFrame(data)
            st.dataframe(df, use_container_width=True, hide_index=True)
            st.caption(f"Total records: {len(df)}")

    # ---------------- GET BY ID ----------------
    with tabs[1]:
        item_id = st.number_input("Enter ID", min_value=1, step=1, key=f"get_{endpoint}")
        if st.button("Fetch", type="primary", key=f"fetch_{endpoint}"):
            res = api_get(f"/{endpoint}/{item_id}")
            if "__error__" in res:
                st.error(res["__error__"])
            else:
                st.success("Record found ✅")
                st.json(res)

    # ---------------- ADD ----------------
    with tabs[2]:
        payload = render_fields(fields, prefix=f"add_{endpoint}")
        if st.button("➕ Add Record", type="primary", key=f"add_btn_{endpoint}"):
            ok, result = api_write("POST", f"/{endpoint}", payload)
            if ok:
                st.success(f"Added successfully! (New ID: {result.get('id', '?')}) 🎉")
                st.json(result)
                api_get.clear()
            else:
                st.error(f"Failed: {result}")

    # ---------------- UPDATE ----------------
    with tabs[3]:
        item_id = st.number_input("ID to Update", min_value=1, step=1, key=f"upd_id_{endpoint}")
        existing = {}
        if st.button("Load Current Values", key=f"load_{endpoint}"):
            res = api_get(f"/{endpoint}/{item_id}")
            if "__error__" in res:
                st.error(res["__error__"])
            else:
                st.session_state[f"existing_{endpoint}"] = res
        existing = st.session_state.get(f"existing_{endpoint}", {})

        payload = render_fields(fields, prefix=f"upd_{endpoint}", existing=existing)

        if st.button("💾 Update Record", type="primary", key=f"upd_btn_{endpoint}"):
            ok, result = api_write("PUT", f"/{endpoint}/{item_id}", payload)
            if ok:
                st.success("Updated successfully 🚀")
                st.json(result if isinstance(result, dict) else {})
                api_get.clear()
            else:
                st.error(f"Failed: {result}")

    # ---------------- DELETE ----------------
    with tabs[4]:
        item_id = st.number_input("ID to Delete", min_value=1, step=1, key=f"del_{endpoint}")
        st.warning("⚠️ Deleting a PATIENT/DOCTOR also deletes ALL their APPOINTMENTS (cascade)!")
        if st.button("🗑️ Delete Record", type="primary", key=f"del_btn_{endpoint}"):
            if not st.session_state.get(f"confirm_{endpoint}"):
                st.session_state[f"confirm_{endpoint}"] = True
                st.warning("Click again to CONFIRM deletion")
            else:
                ok, result = api_write("DELETE", f"/{endpoint}/{item_id}")
                st.session_state[f"confirm_{endpoint}"] = False
                if ok:
                    st.success("Deleted successfully ✅")
                    api_get.clear()
                else:
                    st.error(f"Failed: {result}")


# =====================================================
# SIDEBAR
# =====================================================
with st.sidebar:
    st.title("🏥 Management")
    st.divider()
    menu = st.radio("Navigation",
                    ["Dashboard", "PATIENT", "DOCTOR", "APPOINTMENT"],
                    label_visibility="collapsed")
    st.divider()
    st.caption("Backend: FastAPI on Render")

# =====================================================
# PAGES
# =====================================================
if menu == "Dashboard":
    st.markdown('<div class="main-title">🏥 Hospital Patient Management System</div>',
                unsafe_allow_html=True)
    st.markdown('<div class="sub-title">Powered by FastAPI + PostgreSQL + Streamlit</div>',
                unsafe_allow_html=True)

    with st.spinner("Contacting backend... (Render free tier may take ~30s to wake up)"):
        patients     = api_get("/patients")
        doctors      = api_get("/doctors")
        appointments = api_get("/appointments")

    if any("__error__" in d for d in (patients, doctors, appointments)):
        st.error("Backend not reachable — check that the FastAPI server is running.")
    else:
        c1, c2, c3 = st.columns(3)
        c1.metric("👥 Total PATIENTS", len(patients))
        c2.metric("🩺 Total DOCTORS", len(doctors))
        c3.metric("📅 Total APPOINTMENTS", len(appointments))

        today = date.today().strftime("%Y-%m-%d")
        todays = [a for a in appointments if a.get("appointment_date") == today]
        st.subheader(f"📆 Today APPOINTMENTS ({len(todays)})")
        if todays:
            st.dataframe(pd.DataFrame(todays), use_container_width=True, hide_index=True)
        else:
            st.info("No appointments scheduled for today.")

elif menu == "PATIENT":
    crud_section("PATIENT Management", "patients",
                 ["name", "age", "gender", "email", "phone", "address", "problem"], icon="👨‍⚕️")

elif menu == "DOCTOR":
    crud_section("DOCTOR Management", "doctors",
                 ["name", "specialization", "phone"], icon="👩‍⚕️")

elif menu == "APPOINTMENT":
    crud_section("APPOINTMENT Management", "appointments",
                 ["patient_id", "doctor_id", "appointment_date", "appointment_time", "status"],
                 icon="📅")