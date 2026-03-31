import streamlit as st
from snowflake.snowpark.context import get_active_session

session = get_active_session()

st.set_page_config(page_title="Rehab Dashboard", layout="wide")

st.title("Rehab Dashboard")

# ---------- LOAD ----------
df = session.sql("""
SELECT *
FROM REHAB_REFERRALS
ORDER BY ID DESC
""").to_pandas()

if df.empty:
    st.warning("ยังไม่มีข้อมูล")
    st.stop()

# ---------- FILTER ----------
col1,col2 = st.columns(2)

search = col1.text_input("ค้นหาเลขบัตร")
status_filter = col2.selectbox(
"สถานะ",
["ทั้งหมด","ส่งต่อแล้ว","นัดแล้ว","กำลังรักษา","ติดตามผล","เสร็จสิ้น"]
)

filtered = df.copy()

if search:
    filtered = filtered[
        filtered["STUDENT_ID"].astype(str).str.contains(search)
    ]

if status_filter!="ทั้งหมด":
    filtered = filtered[filtered["STATUS"]==status_filter]

# ---------- LIST ----------
st.subheader("📋 รายการเคส")

for _,row in filtered.iterrows():

    label=f"{row['STUDENT_ID']} | {row['TIMESTAMP']} | {row['STATUS']}"

    if st.button(label,key=row["ID"]):
        st.session_state["selected"]=row["ID"]

# ---------- DETAIL ----------
if "selected" in st.session_state:

    case_id=st.session_state["selected"]

    row=session.sql(f"""
    SELECT * FROM REHAB_REFERRALS
    WHERE ID={case_id}
    """).to_pandas().iloc[0]

    st.divider()
    st.write(row)

    new_status=st.selectbox(
        "สถานะ",
        ["ส่งต่อแล้ว","นัดแล้ว","กำลังรักษา","ติดตามผล","เสร็จสิ้น"]
    )

    rehab_plan=st.text_area("แผนกายภาพ",value=row["REHAB_PLAN"])
    home_exercise=st.text_area("Home Exercise",value=row["HOME_EXERCISE"])

    pain_score=st.slider("Pain Score",0,10,
        int(row["PAIN_SCORE"]) if str(row["PAIN_SCORE"]).isdigit() else 0)

    outcome=st.text_area("Outcome",value=row["OUTCOME"])

    if st.button("💾 บันทึกการอัปเดต"):

        session.sql(f"""
        UPDATE REHAB_REFERRALS
        SET
            STATUS='{new_status}',
            REHAB_PLAN='{rehab_plan}',
            HOME_EXERCISE='{home_exercise}',
            PAIN_SCORE='{pain_score}',
            OUTCOME='{outcome}'
        WHERE ID={case_id}
        """).collect()

        st.success("✅ อัปเดตแล้ว")
        st.rerun()