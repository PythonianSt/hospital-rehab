import streamlit as st
from datetime import datetime
import pytz
from snowflake.snowpark.context import get_active_session

# Snowflake session
session = get_active_session()

bkk = pytz.timezone("Asia/Bangkok")

st.set_page_config(page_title="ระบบส่งต่อ", layout="centered")

st.title("ระบบส่งต่อ/ติดตาม นักศึกษา")

# ---------- FORM ----------
with st.form("referral_form"):

    student_ID = st.text_input("เลขประจำตัวประชาชน (13 หลัก)")
    gender = st.selectbox("เพศ", ["ชาย","หญิง","ไม่ระบุ"])
    age = st.number_input("อายุ",15,100)
    faculty = st.selectbox("คณะ",["อบท","ศวท","วิทย์กีฬา","เกษตร","สัตวแพทย์","อื่นๆ"])

    med_history = st.text_area("ประวัติสุขภาพ")
    diagnosis = st.text_area("การวินิจฉัย")
    remark = st.text_area("หมายเหตุ")

    doctor = st.selectbox("แพทย์",["กำธร ตันติวิทยาทันต์","ท่านอื่น"])

    followup_date = st.date_input("วันนัดติดตาม")
    sessions = st.number_input("จำนวนครั้ง",1,20)

    submitted = st.form_submit_button("บันทึกข้อมูล")

# ---------- SAVE ----------
if submitted:

    if len(student_ID)!=13 or not student_ID.isdigit():
        st.error("เลขบัตรไม่ถูกต้อง")
    else:

        timestamp = datetime.now(bkk).strftime("%Y-%m-%d %H:%M:%S")

        session.sql(f"""
        INSERT INTO REHAB_REFERRALS
        (
        STUDENT_ID,TIMESTAMP,GENDER,AGE,FACULTY,
        MED_HISTORY,DIAGNOSIS,REMARK,DOCTOR,
        STATUS,FOLLOWUP_DATE,SESSIONS,
        REHAB_PLAN,HOME_EXERCISE,PAIN_SCORE,OUTCOME
        )
        VALUES(
        '{student_ID}','{timestamp}','{gender}',{age},'{faculty}',
        '{med_history}','{diagnosis}','{remark}','{doctor}',
        'ส่งต่อแล้ว','{followup_date}',{sessions},
        '','','',''
        )
        """).collect()

        st.success("✅ ส่งต่อเรียบร้อย")

# ---------- SEARCH ----------
st.divider()

search = st.text_input("ค้นหาเลขบัตร")

if search:
    df = session.sql(f"""
        SELECT *
        FROM REHAB_REFERRALS
        WHERE STUDENT_ID LIKE '%{search}%'
        ORDER BY ID DESC
    """).to_pandas()

    st.dataframe(df)