



import os
import re
import pickle
import pandas as pd
import streamlit as st
from streamlit_option_menu import option_menu

try:
    import mysql.connector as mysql
except Exception:
    mysql = None


# PAGE CONFIG
st.set_page_config(
    page_title="Health Core Prediction",
    page_icon="🏥",
    layout="wide"
)


# CSS
def inject_css():
    st.markdown("""
    <style>
    .stApp {
        background: linear-gradient(135deg, #d9ffe8 0%, #b8ffd2 35%, #ecfff2 100%);
    }

    .main-title {
        text-align: center;
        font-size: 44px;
        font-weight: 900;
        color: #0b6b33;
        margin-top: 10px;
        animation: fadeInDown 0.8s ease-in-out;
        text-shadow: 0 2px 10px rgba(11, 107, 51, 0.10);
    }

    .sub-title {
        text-align: center;
        font-size: 18px;
        color: #24543a;
        margin-bottom: 20px;
        animation: fadeIn 1.2s ease-in-out;
        font-weight: 500;
    }

    .card {
        background: rgba(255, 255, 255, 0.78);
        backdrop-filter: blur(10px);
        padding: 26px;
        border-radius: 22px;
        box-shadow: 0 10px 28px rgba(22, 101, 52, 0.14);
        margin-bottom: 22px;
        border: 1px solid rgba(34, 139, 34, 0.12);
        animation: fadeInUp 0.8s ease-in-out;
    }

    .result-box {
        padding: 16px;
        border-radius: 14px;
        font-size: 20px;
        font-weight: 800;
        text-align: center;
        margin-top: 14px;
        animation: pulse 1.1s infinite;
        box-shadow: 0 8px 20px rgba(0,0,0,0.08);
    }

    div.stButton > button {
        width: 100%;
        border-radius: 14px;
        border: none;
        padding: 12px 16px;
        font-size: 15px;
        font-weight: 800;
        background: linear-gradient(90deg, #12b65a, #34d27a);
        color: white;
        transition: all 0.3s ease;
        box-shadow: 0 6px 18px rgba(18, 182, 90, 0.28);
    }

    div.stButton > button:hover {
        transform: translateY(-2px) scale(1.02);
        background: linear-gradient(90deg, #0f9b4d, #27c96c);
        box-shadow: 0 10px 22px rgba(18, 182, 90, 0.35);
    }

    div.stButton > button:focus {
        outline: none !important;
        box-shadow: 0 0 0 0.2rem rgba(52, 210, 122, 0.35) !important;
    }

    section[data-testid="stSidebar"] {
        background: linear-gradient(180deg, #0d8f46 0%, #16b55a 100%);
    }

    section[data-testid="stSidebar"] * {
        color: white !important;
    }

    div[data-baseweb="select"] > div {
        border-radius: 12px !important;
        border: 1px solid #9fe3b6 !important;
    }

    input, textarea {
        border-radius: 12px !important;
    }

    @keyframes fadeIn {
        from {opacity: 0;}
        to {opacity: 1;}
    }

    @keyframes fadeInDown {
        from {opacity: 0; transform: translateY(-25px);}
        to {opacity: 1; transform: translateY(0);}
    }

    @keyframes fadeInUp {
        from {opacity: 0; transform: translateY(25px);}
        to {opacity: 1; transform: translateY(0);}
    }

    @keyframes pulse {
        0% {transform: scale(1);}
        50% {transform: scale(1.015);}
        100% {transform: scale(1);}
    }
    </style>
    """, unsafe_allow_html=True)


# VALIDATOR
class Validator:
    @staticmethod
    def validate_admin(username, password):
        if not username.strip():
            return False, "Enter admin username"
        if not password.strip():
            return False, "Enter admin password"
        if username != "Gaurav" or password != "55555":
            return False, "Wrong username or password"
        return True, "Login successful"

    @staticmethod
    def validate_patient(name, phone):
        name = name.strip()
        phone = phone.strip()

        if not name:
            return False, "Enter patient name"
        if not re.fullmatch(r"[A-Za-z ]{2,50}", name):
            return False, "Name should contain only letters and spaces"
        if not re.fullmatch(r"\d{10}", phone):
            return False, "Enter valid 10 digit phone number"
        return True, "Patient verified"


# DATABASE
class Database:
    def __init__(self, host="localhost", user="root", password="gaurav@2K04", database="healthcore"):
        self.host = host
        self.user = user
        self.password = password
        self.database = database

    def server_connect(self):
        if mysql is None:
            raise RuntimeError("mysql-connector-python is not installed")
        return mysql.connect(host=self.host, user=self.user, password=self.password)

    def connect(self):
        if mysql is None:
            raise RuntimeError("mysql-connector-python is not installed")
        return mysql.connect(
            host=self.host,
            user=self.user,
            password=self.password,
            database=self.database
        )

    def create_database_if_needed(self):
        st.write("Host:", self.host)
        st.write("User:", self.user)
        st.write("Password:", self.password)
        
        conn = self.server_connect()
        cur = conn.cursor()
        cur.execute(f"CREATE DATABASE IF NOT EXISTS {self.database}")
        conn.commit()
        cur.close()
        conn.close()

    def create_tables(self):
        self.create_database_if_needed()
        conn = self.connect()
        cur = conn.cursor()

        # Diabetes
        cur.execute("""
        CREATE TABLE IF NOT EXISTS diabetes_records (
            id INT AUTO_INCREMENT PRIMARY KEY,
            patient_name VARCHAR(100),
            phone_no VARCHAR(20),
            pregnancies INT,
            glucose FLOAT,
            bloodpressure FLOAT,
            skinthickness FLOAT,
            insulin FLOAT,
            bmi FLOAT,
            pedigree FLOAT,
            age INT,
            result VARCHAR(40),
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
        """)

        # Heart
        cur.execute("""
        CREATE TABLE IF NOT EXISTS heart_records (
            id INT AUTO_INCREMENT PRIMARY KEY,
            patient_name VARCHAR(100),
            phone_no VARCHAR(20),
            age INT,
            sex TINYINT,
            cp TINYINT,
            trestbps FLOAT,
            chol FLOAT,
            fbs TINYINT,
            restecg TINYINT,
            thalach FLOAT,
            exang TINYINT,
            oldpeak FLOAT,
            slope TINYINT,
            ca TINYINT,
            thal TINYINT,
            result VARCHAR(40),
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
        """)

        # Parkinsons
        cur.execute("""
        CREATE TABLE IF NOT EXISTS parkinsons_records (
            id INT AUTO_INCREMENT PRIMARY KEY,
            patient_name VARCHAR(100),
            phone_no VARCHAR(20),
            fo FLOAT,
            fhi FLOAT,
            flo FLOAT,
            jitter_percent FLOAT,
            jitter_abs FLOAT,
            rap FLOAT,
            ppq FLOAT,
            ddp FLOAT,
            shimmer FLOAT,
            shimmer_db FLOAT,
            apq3 FLOAT,
            apq5 FLOAT,
            apq FLOAT,
            dda FLOAT,
            nhr FLOAT,
            hnr FLOAT,
            rpde FLOAT,
            dfa FLOAT,
            spread1 FLOAT,
            spread2 FLOAT,
            d2 FLOAT,
            ppe FLOAT,
            result VARCHAR(40),
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
        """)

        # Typhoid
        cur.execute("""
        CREATE TABLE IF NOT EXISTS typhoid_records (
            id INT AUTO_INCREMENT PRIMARY KEY,
            patient_name VARCHAR(100),
            phone_no VARCHAR(20),
            fever_days INT,
            temperature FLOAT,
            headache TINYINT,
            abdominal_pain TINYINT,
            diarrhea TINYINT,
            constipation TINYINT,
            loss_of_appetite TINYINT,
            relative_bradycardia TINYINT,
            widal_to FLOAT,
            widal_th FLOAT,
            result VARCHAR(40),
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
        """)

        # Kidney – columns mirror kidney.csv (excluding id) and model features
        cur.execute("""
        CREATE TABLE IF NOT EXISTS kidney_records (
            id INT AUTO_INCREMENT PRIMARY KEY,
            patient_name VARCHAR(100),
            phone_no VARCHAR(20),
            age FLOAT,
            bp FLOAT,
            sg FLOAT,
            al FLOAT,
            su FLOAT,
            rbc VARCHAR(20),
            pc VARCHAR(20),
            pcc VARCHAR(20),
            ba VARCHAR(20),
            bgr FLOAT,
            bu FLOAT,
            sc FLOAT,
            sod FLOAT,
            pot FLOAT,
            hemo FLOAT,
            pcv FLOAT,
            wc FLOAT,
            rc FLOAT,
            htn VARCHAR(10),
            dm VARCHAR(10),
            cad VARCHAR(10),
            appet VARCHAR(20),
            pe VARCHAR(10),
            ane VARCHAR(10),
            result VARCHAR(40),
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
        """)

        # Ensure phone_no type
        for table in ["diabetes_records", "heart_records", "parkinsons_records", "typhoid_records", "kidney_records"]:
            cur.execute(f"ALTER TABLE {table} MODIFY phone_no VARCHAR(20)")

        conn.commit()
        cur.close()
        conn.close()

    def save_diabetes(self, values):
        conn = self.connect()
        cur = conn.cursor()
        cur.execute("""
        INSERT INTO diabetes_records
        (patient_name, phone_no, pregnancies, glucose, bloodpressure, skinthickness, insulin, bmi, pedigree, age, result)
        VALUES (%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s)
        """, values)
        conn.commit()
        cur.close()
        conn.close()

    def save_heart(self, values):
        conn = self.connect()
        cur = conn.cursor()
        cur.execute("""
        INSERT INTO heart_records
        (patient_name, phone_no, age, sex, cp, trestbps, chol, fbs, restecg, thalach, exang, oldpeak, slope, ca, thal, result)
        VALUES (%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s)
        """, values)
        conn.commit()
        cur.close()
        conn.close()

    def save_parkinsons(self, values):
        conn = self.connect()
        cur = conn.cursor()
        cur.execute("""
        INSERT INTO parkinsons_records
        (patient_name, phone_no, fo, fhi, flo, jitter_percent, jitter_abs, rap, ppq, ddp,
         shimmer, shimmer_db, apq3, apq5, apq, dda, nhr, hnr, rpde, dfa,
         spread1, spread2, d2, ppe, result)
        VALUES (%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s)
        """, values)
        conn.commit()
        cur.close()
        conn.close()

    def save_typhoid(self, values):
        conn = self.connect()
        cur = conn.cursor()
        cur.execute("""
        INSERT INTO typhoid_records
        (patient_name, phone_no, fever_days, temperature, headache, abdominal_pain,
         diarrhea, constipation, loss_of_appetite, relative_bradycardia, widal_to, widal_th, result)
        VALUES (%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s)
        """, values)
        conn.commit()
        cur.close()
        conn.close()

    def save_kidney(self, values):
        conn = self.connect()
        cur = conn.cursor()
        cur.execute("""
        INSERT INTO kidney_records
        (patient_name, phone_no, age, bp, sg, al, su, rbc, pc, pcc, ba,
         bgr, bu, sc, sod, pot, hemo, pcv, wc, rc,
         htn, dm, cad, appet, pe, ane, result)
        VALUES (%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s)
        """, values)
        conn.commit()
        cur.close()
        conn.close()

    def fetch_table(self, table_name):
        conn = self.connect()
        df = pd.read_sql(f"SELECT * FROM {table_name} ORDER BY id DESC", conn)
        conn.close()
        return df


# MODEL LOADER
class DiseasePredictor:
    def __init__(self):
        self.diabetes_model = self.load_model("diabetes_model.sav")
        self.heart_model = self.load_model("heart_disease_model.sav")
        self.parkinsons_model = self.load_model("parkinsons_model.sav")
        self.typhoid_model = self.load_model("typhoid_model.sav")
        self.kidney_model = self.load_model("kidney_model.sav")  # from kidney-2.py training
        # kidney-2.py saves the trained RandomForest model as "kidneymodel.sav".[file:34]

    @staticmethod
    def load_model(file_name):
        if os.path.exists(file_name):
            with open(file_name, "rb") as f:
                return pickle.load(f)
        return None

    def predict_diabetes(self, data):
        if self.diabetes_model is None:
            return None
        return int(self.diabetes_model.predict([data])[0])

    def predict_heart(self, data):
        if self.heart_model is None:
            return None
        return int(self.heart_model.predict([data])[0])

    def predict_parkinsons(self, data):
        if self.parkinsons_model is None:
            return None
        return int(self.parkinsons_model.predict([data])[0])

    def predict_typhoid(self, data):
        if self.typhoid_model is None:
            return None
        return int(self.typhoid_model.predict([data])[0])

    def predict_kidney(self, data):
        if self.kidney_model is None:
            return None
        return int(self.kidney_model.predict([data])[0])


# SESSION
def init_session():
    defaults = {
        "admin_login": False,
        "patient_login": False,
        "patient_name": "",
        "phone_no": "",
        "page": "patient_login"
    }
    for k, v in defaults.items():
        if k not in st.session_state:
            st.session_state[k] = v


# HEADER
def show_header():
    st.markdown('<div class="main-title">🏥 Health Core Prediction System</div>', unsafe_allow_html=True)
    st.markdown('<div class="sub-title">Smart disease prediction using machine learning</div>', unsafe_allow_html=True)


# ADMIN LOGIN
def admin_login():
    st.markdown('<div class="card">', unsafe_allow_html=True)
    st.subheader("🔐 Admin Login")

    username = st.text_input("Admin Username", key="admin_username")
    password = st.text_input("Admin Password", type="password", key="admin_password")

    if st.button("Login"):
        ok, msg = Validator.validate_admin(username, password)
        if ok:
            st.session_state.admin_login = True
            st.success(msg)
            st.rerun()
        else:
            st.error(msg)

    st.markdown('</div>', unsafe_allow_html=True)


# PATIENT LOGIN
def patient_login():
    st.markdown('<div class="card">', unsafe_allow_html=True)
    st.subheader("👤 Patient Login")

    name = st.text_input("Patient Name", key="patient_name_input")
    phone = st.text_input("Phone Number", key="patient_phone_input", max_chars=10)

    c1, c2 = st.columns(2)

    with c1:
        if st.button("Enter Dashboard"):
            ok, msg = Validator.validate_patient(name, phone)
            if ok:
                st.session_state.patient_login = True
                st.session_state.patient_name = name.strip().title()
                st.session_state.phone_no = phone.strip()
                st.session_state.page = "dashboard"
                st.success(msg)
                st.rerun()
            else:
                st.error(msg)

    with c2:
        if st.button("View Records"):
            st.session_state.page = "records"
            st.rerun()

    st.markdown('</div>', unsafe_allow_html=True)


# DIABETES PAGE
def diabetes_page(db, predictor):
    st.subheader("🩸 Diabetes Prediction")

    col1, col2, col3 = st.columns(3)
    with col1:
        pregnancies = st.number_input("Pregnancies", min_value=0, step=1, key="d_preg")
        skin = st.number_input("Skin Thickness", min_value=0.0, key="d_skin")
        pedigree = st.number_input("Diabetes Pedigree", min_value=0.0, format="%.4f", key="d_pedigree")
    with col2:
        glucose = st.number_input("Glucose", min_value=0.0, key="d_glucose")
        insulin = st.number_input("Insulin", min_value=0.0, key="d_insulin")
        age = st.number_input("Age", min_value=1, step=1, key="d_age")
    with col3:
        bp = st.number_input("Blood Pressure", min_value=0.0, key="d_bp")
        bmi = st.number_input("BMI", min_value=0.0, key="d_bmi")

    if st.button("Check Diabetes"):
        data = [pregnancies, glucose, bp, skin, insulin, bmi, pedigree, age]
        pred = predictor.predict_diabetes(data)

        if pred is None:
            st.warning("Diabetes model file not found.")
        else:
            result = "Diabetic" if pred == 1 else "Not Diabetic"
            db.save_diabetes((
                st.session_state.patient_name,
                str(st.session_state.phone_no),
                int(pregnancies),
                float(glucose),
                float(bp),
                float(skin),
                float(insulin),
                float(bmi),
                float(pedigree),
                int(age),
                result
            ))

            if pred == 1:
                st.markdown(
                    '<div class="result-box" style="background:#ffe6ea;color:#c62828;">⚠️ Patient is Diabetic</div>',
                    unsafe_allow_html=True
                )
            else:
                st.markdown(
                    '<div class="result-box" style="background:#e4ffed;color:#117a37;">✅ Patient is Not Diabetic</div>',
                    unsafe_allow_html=True
                )


# HEART PAGE
def heart_page(db, predictor):
    st.subheader("❤️ Heart Disease Prediction")

    col1, col2, col3 = st.columns(3)
    with col1:
        age = st.number_input("Age", min_value=1, step=1, key="h_age")
        trestbps = st.number_input("Resting BP", min_value=0.0, key="h_trestbps")
        restecg = st.number_input("Rest ECG", min_value=0, step=1, key="h_restecg")
        oldpeak = st.number_input("Old Peak", min_value=0.0, key="h_oldpeak")
        thal = st.number_input("Thal", min_value=0, step=1, key="h_thal")
    with col2:
        sex = st.number_input("Sex (1=Male, 0=Female)", min_value=0, max_value=1, step=1, key="h_sex")
        chol = st.number_input("Cholesterol", min_value=0.0, key="h_chol")
        thalach = st.number_input("Max Heart Rate", min_value=0.0, key="h_thalach")
        slope = st.number_input("Slope", min_value=0, step=1, key="h_slope")
    with col3:
        cp = st.number_input("Chest Pain Type", min_value=0, step=1, key="h_cp")
        fbs = st.number_input("Fasting Blood Sugar", min_value=0, max_value=1, step=1, key="h_fbs")
        exang = st.number_input("Exercise Angina", min_value=0, max_value=1, step=1, key="h_exang")
        ca = st.number_input("CA", min_value=0, step=1, key="h_ca")

    if st.button("Check Heart Disease"):
        data = [age, sex, cp, trestbps, chol, fbs, restecg, thalach, exang, oldpeak, slope, ca, thal]
        pred = predictor.predict_heart(data)

        if pred is None:
            st.warning("Heart disease model file not found.")
        else:
            result = "Heart Disease" if pred == 1 else "No Heart Disease"
            db.save_heart((
                st.session_state.patient_name,
                str(st.session_state.phone_no),
                int(age), int(sex), int(cp), float(trestbps), float(chol),
                int(fbs), int(restecg), float(thalach), int(exang),
                float(oldpeak), int(slope), int(ca), int(thal), result
            ))

            if pred == 1:
                st.markdown(
                    '<div class="result-box" style="background:#ffe6ea;color:#c62828;">⚠️ Patient Has Heart Disease</div>',
                    unsafe_allow_html=True
                )
            else:
                st.markdown(
                    '<div class="result-box" style="background:#e4ffed;color:#117a37;">✅ Patient Has No Heart Disease</div>',
                    unsafe_allow_html=True
                )


# PARKINSONS PAGE
def parkinsons_page(db, predictor):
    st.subheader("🧠 Parkinson's Prediction")

    fields = [
        ("Fo", "p_fo"), ("Fhi", "p_fhi"), ("Flo", "p_flo"), ("Jitter_percent", "p_jitter_percent"),
        ("Jitter_Abs", "p_jitter_abs"), ("RAP", "p_rap"), ("PPQ", "p_ppq"), ("DDP", "p_ddp"),
        ("Shimmer", "p_shimmer"), ("Shimmer_dB", "p_shimmer_db"), ("APQ3", "p_apq3"),
        ("APQ5", "p_apq5"), ("APQ", "p_apq"), ("DDA", "p_dda"), ("NHR", "p_nhr"),
        ("HNR", "p_hnr"), ("RPDE", "p_rpde"), ("DFA", "p_dfa"), ("Spread1", "p_spread1"),
        ("Spread2", "p_spread2"), ("D2", "p_d2"), ("PPE", "p_ppe")
    ]

    values = []
    cols = st.columns(4)
    for i, (label, key) in enumerate(fields):
        with cols[i % 4]:
            values.append(st.number_input(label, min_value=0.0, key=key))

    if st.button("Check Parkinson's"):
        pred = predictor.predict_parkinsons(values)

        if pred is None:
            st.warning("Parkinson's model file not found.")
        else:
            result = "Parkinson's Disease" if pred == 1 else "No Parkinson's Disease"
            db.save_parkinsons((
                st.session_state.patient_name,
                str(st.session_state.phone_no),
                *[float(v) for v in values],
                result
            ))

            if pred == 1:
                st.markdown(
                    '<div class="result-box" style="background:#ffe6ea;color:#c62828;">⚠️ Patient Has Parkinson\'s Disease</div>',
                    unsafe_allow_html=True
                )
            else:
                st.markdown(
                    '<div class="result-box" style="background:#e4ffed;color:#117a37;">✅ Patient Has No Parkinson\'s Disease</div>',
                    unsafe_allow_html=True
                )


# TYPHOID PAGE
def typhoid_page(db, predictor):
    st.subheader("🌡️ Typhoid Prediction")

    col1, col2, col3 = st.columns(3)
    with col1:
        fever_days = st.number_input("Fever Days", min_value=0, step=1, key="t_fever_days")
        headache = st.number_input("Headache (1=Yes, 0=No)", min_value=0, max_value=1, step=1, key="t_headache")
        diarrhea = st.number_input("Diarrhea (1=Yes, 0=No)", min_value=0, max_value=1, step=1, key="t_diarrhea")
        loss_of_appetite = st.number_input("Loss Of Appetite (1=Yes, 0=No)", min_value=0, max_value=1, step=1, key="t_loss")
    with col2:
        temperature = st.number_input("Temperature", min_value=0.0, format="%.1f", key="t_temperature")
        abdominal_pain = st.number_input("Abdominal Pain (1=Yes, 0=No)", min_value=0, max_value=1, step=1, key="t_abdominal")
        constipation = st.number_input("Constipation (1=Yes, 0=No)", min_value=0, max_value=1, step=1, key="t_constipation")
        relative_bradycardia = st.number_input("Relative Bradycardia (1=Yes, 0=No)", min_value=0, max_value=1, step=1, key="t_brady")
    with col3:
        widal_to = st.number_input("Widal TO", min_value=0.0, key="t_widal_to")
        widal_th = st.number_input("Widal TH", min_value=0.0, key="t_widal_th")

    if st.button("Check Typhoid"):
        data = [
            fever_days, temperature, headache, abdominal_pain, diarrhea,
            constipation, loss_of_appetite, relative_bradycardia, widal_to, widal_th
        ]
        pred = predictor.predict_typhoid(data)

        if pred is None:
            st.warning("Typhoid model file not found.")
        else:
            result = "Typhoid Positive" if pred == 1 else "Typhoid Negative"
            db.save_typhoid((
                st.session_state.patient_name,
                str(st.session_state.phone_no),
                int(fever_days),
                float(temperature),
                int(headache),
                int(abdominal_pain),
                int(diarrhea),
                int(constipation),
                int(loss_of_appetite),
                int(relative_bradycardia),
                float(widal_to),
                float(widal_th),
                result
            ))

            if pred == 1:
                st.markdown(
                    '<div class="result-box" style="background:#ffe6ea;color:#c62828;">⚠️ Patient May Have Typhoid</div>',
                    unsafe_allow_html=True
                )
            else:
                st.markdown(
                    '<div class="result-box" style="background:#e4ffed;color:#117a37;">✅ Patient May Not Have Typhoid</div>',
                    unsafe_allow_html=True
                )


# KIDNEY PAGE
def kidney_page(db, predictor):
    st.subheader("🧪 Kidney Disease Prediction")

    col1, col2, col3 = st.columns(3)

    # Use same order as kidney.csv (minus id)[file:35]
    with col1:
        age = st.number_input("Age", min_value=1.0, key="k_age")
        bp = st.number_input("Blood Pressure (bp)", min_value=0.0, key="k_bp")
        sg = st.number_input("Specific Gravity (sg)", min_value=1.0, max_value=1.03, step=0.005, format="%.3f", key="k_sg")
        al = st.number_input("Albumin (al)", min_value=0.0, step=1.0, key="k_al")
        su = st.number_input("Sugar (su)", min_value=0.0, step=1.0, key="k_su")
        bgr = st.number_input("Blood Glucose Random (bgr)", min_value=0.0, key="k_bgr")
        bu = st.number_input("Blood Urea (bu)", min_value=0.0, key="k_bu")
        sc = st.number_input("Serum Creatinine (sc)", min_value=0.0, key="k_sc")
        sod = st.number_input("Sodium (sod)", min_value=0.0, key="k_sod")
    with col2:
        pot = st.number_input("Potassium (pot)", min_value=0.0, key="k_pot")
        hemo = st.number_input("Hemoglobin (hemo)", min_value=0.0, key="k_hemo")
        pcv = st.number_input("Packed Cell Volume (pcv)", min_value=0.0, key="k_pcv")
        wc = st.number_input("White Blood Cell Count (wc)", min_value=0.0, key="k_wc")
        rc = st.number_input("Red Blood Cell Count (rc)", min_value=0.0, key="k_rc")
        htn = st.selectbox("Hypertension (htn)", ["no", "yes"], key="k_htn")
        dm = st.selectbox("Diabetes Mellitus (dm)", ["no", "yes"], key="k_dm")
        cad = st.selectbox("Coronary Artery Disease (cad)", ["no", "yes"], key="k_cad")
    with col3:
        rbc = st.selectbox("Red Blood Cells (rbc)", ["normal", "abnormal"], key="k_rbc")
        pc = st.selectbox("Pus Cell (pc)", ["normal", "abnormal"], key="k_pc")
        pcc = st.selectbox("Pus Cell Clumps (pcc)", ["notpresent", "present"], key="k_pcc")
        ba = st.selectbox("Bacteria (ba)", ["notpresent", "present"], key="k_ba")
        appet = st.selectbox("Appetite (appet)", ["good", "poor"], key="k_appet")
        pe = st.selectbox("Pedal Edema (pe)", ["no", "yes"], key="k_pe")
        ane = st.selectbox("Anemia (ane)", ["no", "yes"], key="k_ane")

    if st.button("Check Kidney Disease"):
        # Map categorical to numeric same as training in kidney-2.py[file:34]
        rbc_val = 1 if rbc == "normal" else 0
        pc_val = 1 if pc == "normal" else 0
        pcc_val = 1 if pcc == "present" else 0
        ba_val = 1 if ba == "present" else 0
        htn_val = 1 if htn == "yes" else 0
        dm_val = 1 if dm == "yes" else 0
        cad_val = 1 if cad == "yes" else 0
        appet_val = 1 if appet == "good" else 0
        pe_val = 1 if pe == "yes" else 0
        ane_val = 1 if ane == "yes" else 0

        # Order must match model features after preprocessing (id dropped)[file:34][file:35]
        data = [
            age, bp, sg, al, su,
            rbc_val, pc_val, pcc_val, ba_val,
            bgr, bu, sc, sod, pot,
            hemo, pcv, wc, rc,
            htn_val, dm_val, cad_val, appet_val, pe_val, ane_val
        ]

        pred = predictor.predict_kidney(data)

        if pred is None:
            st.warning("Kidney model file not found.")
        else:
            result = "Kidney Disease" if pred == 1 else "No Kidney Disease"

            # Save raw + categorical info into DB
            db.save_kidney((
                st.session_state.patient_name,
                str(st.session_state.phone_no),
                float(age),
                float(bp),
                float(sg),
                float(al),
                float(su),
                rbc,
                pc,
                pcc,
                ba,
                float(bgr),
                float(bu),
                float(sc),
                float(sod),
                float(pot),
                float(hemo),
                float(pcv),
                float(wc),
                float(rc),
                htn,
                dm,
                cad,
                appet,
                pe,
                ane,
                result
            ))

            if pred == 1:
                st.markdown(
                    '<div class="result-box" style="background:#ffe6ea;color:#c62828;">⚠️ Patient Has Kidney Disease</div>',
                    unsafe_allow_html=True
                )
            else:
                st.markdown(
                    '<div class="result-box" style="background:#e4ffed;color:#117a37;">✅ Patient Has No Kidney Disease</div>',
                    unsafe_allow_html=True
                )


# RECORDS PAGE
def records_page(db):
    st.subheader("📂 View MySQL Records")

    option = st.selectbox(
        "Select Table",
        ["Diabetes Records", "Heart Records", "Parkinsons Records", "Typhoid Records", "Kidney Records"],
        key="records_select"
    )

    if option == "Diabetes Records":
        table = "diabetes_records"
    elif option == "Heart Records":
        table = "heart_records"
    elif option == "Parkinsons Records":
        table = "parkinsons_records"
    elif option == "Typhoid Records":
        table = "typhoid_records"
    else:
        table = "kidney_records"

    c1, c2 = st.columns(2)
    with c1:
        if st.button("Refresh Records"):
            st.rerun()
    with c2:
        if st.button("Back to Patient Login"):
            st.session_state.page = "patient_login"
            st.rerun()

    try:
        df = db.fetch_table(table)
        st.dataframe(df, use_container_width=True)
        st.success(f"Total Records: {len(df)}")
    except Exception as e:
        st.error(f"Database error: {e}")


# PATIENT DASHBOARD
def patient_dashboard(db, predictor):
    with st.sidebar:
        st.title("🏥 Dashboard")
        st.write(f"👤 {st.session_state.patient_name}")
        st.write(f"📞 {st.session_state.phone_no}")

        selected = option_menu(
            "Menu",
            ["Diabetes", "Heart", "Parkinson's", "Typhoid", "Kidney", "View Records", "Logout"],
            icons=["activity", "heart", "person", "thermometer", "droplet-half", "folder", "box-arrow-right"],
            default_index=0
        )

    if selected == "Diabetes":
        diabetes_page(db, predictor)
    elif selected == "Heart":
        heart_page(db, predictor)
    elif selected == "Parkinson's":
        parkinsons_page(db, predictor)
    elif selected == "Typhoid":
        typhoid_page(db, predictor)
    elif selected == "Kidney":
        kidney_page(db, predictor)
    elif selected == "View Records":
        records_page(db)
    elif selected == "Logout":
        st.session_state.patient_login = False
        st.session_state.patient_name = ""
        st.session_state.phone_no = ""
        st.session_state.page = "patient_login"
        st.rerun()


# MAIN
def main():
    inject_css()
    init_session()
    show_header()

    db = Database()
    predictor = DiseasePredictor()

    try:
        db.create_tables()
    except Exception as e:
        st.error(f"Database setup error: {e}")
        return

    if not st.session_state.admin_login:
        admin_login()
        return

    if st.session_state.page == "patient_login":
        patient_login()
    elif st.session_state.page == "records":
        records_page(db)
    elif st.session_state.page == "dashboard":
        if st.session_state.patient_login:
            patient_dashboard(db, predictor)
        else:
            st.session_state.page = "patient_login"
            st.rerun()


if __name__ == "__main__":
    main()
###########################
