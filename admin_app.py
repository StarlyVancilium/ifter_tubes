import streamlit as st
import pandas as pd
import json
import datetime
import os
from utils.randForest_utils import (
    predict_gallstone,
    play_audio,
    show_health_tips,
    top_risk_factors,
    download_report,
)

def show_admin_app():
    st.title("👨‍⚕️ Admin Panel - Diagnosa Gallstone")
    st.markdown("---")
    
    # Tab untuk fitur admin
    tab1, tab2, tab3 = st.tabs(["📊 Diagnosa Pasien", "📋 Data Pasien", "⚙️ Pengaturan"])
    
    with tab1:
        show_diagnosis_panel()
    
    with tab2:
        show_patient_data()
    
    with tab3:
        show_settings()

def load_patients():
    """Load data pasien dari file atau default"""
    default_patients = [
        {"id": "P001", "name": "John Doe", "gender": "Laki-laki", "age": 45},
        {"id": "P002", "name": "Jane Smith", "gender": "Perempuan", "age": 38},
        {"id": "P003", "name": "Robert Johnson", "gender": "Laki-laki", "age": 52},
        {"id": "P004", "name": "Sarah Williams", "gender": "Perempuan", "age": 41},
        {"id": "P005", "name": "Michael Brown", "gender": "Laki-laki", "age": 35},
    ]
    
    try:
        if os.path.exists("data/patients.json"):
            with open("data/patients.json", "r") as f:
                return json.load(f)
    except:
        pass
    
    return default_patients

def show_diagnosis_panel():
    st.header("Form Diagnosa Pasien")
    
    # Load data pasien
    patients = load_patients()
    
    # Pilih pasien dari dropdown
    col1, col2 = st.columns(2)
    with col1:
        # Buat pilihan untuk dropdown
        patient_options = {f"{p['id']} - {p['name']}": p for p in patients}
        selected_patient_label = st.selectbox(
            "Pilih Pasien",
            options=list(patient_options.keys()),
            index=None,
            placeholder="Pilih ID Pasien..."
        )
    
    with col2:
        if selected_patient_label:
            selected_patient = patient_options[selected_patient_label]
            st.info(f"""
            **ID:** {selected_patient['id']}
            **Nama:** {selected_patient['name']}
            **Usia:** {selected_patient['age']} tahun
            **Jenis Kelamin:** {selected_patient['gender']}
            """)
    
    st.markdown("---")
    
    # Form diagnosa (sama seperti app.py)
    with st.container(border=True):
        vertical_divider = """
                      <div class="divider-vertical-line"></div>
                      <style>
                          .divider-vertical-line {
                              border-left: 2px solid rgba(49, 51, 63, 0.2);
                              height: 70px;
                              margin: auto;
                          }
                      </style>
                  """
        
        st.subheader(":material/demography: Demografi & Riwayat Penyakit:")
        with st.container(height=100, border=True):
            row1 = st.columns([8.0, 0.2, 8.0, 0.2, 8.0])
            with row1[0]:
                Age = st.number_input(
                    "Age", help="Usia (tahun)", min_value=0, max_value=100,
                    key="admin_age", value=selected_patient['age'] if selected_patient_label else 0
                )
            with row1[1]:
                st.html(vertical_divider)
            with row1[2]:
                # Set gender based on selected patient
                patient_gender = "Perempuan" if selected_patient.get('gender') == "Perempuan" else "Laki-laki"
                gender_index = 1 if patient_gender == "Perempuan" else 0
                Gender = st.selectbox(
                    "Gender",
                    ("Laki-laki", "Perempuan"),
                    help="Jenis kelamin",
                    index=gender_index if selected_patient_label else None,
                    placeholder="Jenis kelamin?",
                    key="admin_gender"
                )
            with row1[3]:
                st.html(vertical_divider)
            with row1[4]:
                CAD = st.selectbox(
                    "Coronary Artery Disease (CAD)",
                    ("Ya", "Tidak"),
                    help="Riwayat penyakit arteri koroner",
                    index=None,
                    placeholder="Riwayat penyakit arteri koroner?",
                    key="admin_cad"
                )
        
        with st.container(height=100, border=True):
            row2 = st.columns([8.0, 0.2, 8.0, 0.2, 8.0])
            with row2[0]:
                Hypothyroidism = st.selectbox(
                    "Hypothyroidism",
                    ("Ya", "Tidak"),
                    help="Hipotiroidisme",
                    index=None,
                    placeholder="Hipotiroidisme?",
                    key="admin_hypo"
                )
            with row2[1]:
                st.html(vertical_divider)
            with row2[2]:
                Hyperlipidemia = st.selectbox(
                    "Hyperlipidemia",
                    ("Ya", "Tidak"),
                    help="Kadar lemak tinggi dalam darah",
                    index=None,
                    placeholder="Kadar lemak tinggi dalam darah?",
                    key="admin_hyper"
                )
            with row2[3]:
                st.html(vertical_divider)
            with row2[4]:
                DM = st.selectbox(
                    "Diabetes Mellitus (DM)",
                    ("Ya", "Tidak"),
                    help="Diabetes",
                    index=None,
                    placeholder="Diabetes?",
                    key="admin_dm"
                )

        st.divider()

        st.subheader(":material/straighten: Ukuran Tubuh:")
        with st.container(height=100, border=True):
            row1 = st.columns([8.0, 0.2, 8.0, 0.2, 8.0])
            with row1[0]:
                Weight = st.number_input(
                    "Weight", help="Berat badan (kg)", min_value=0, max_value=150,
                    key="admin_weight"
                )
            with row1[1]:
                st.html(vertical_divider)
            with row1[2]:
                Height = st.number_input(
                    "Height", help="Tinggi badan (cm)", min_value=0, max_value=200,
                    key="admin_height"
                )
            with row1[3]:
                st.html(vertical_divider)
            with row1[4]:
                # Hitung BMI otomatis
                if Weight > 0 and Height > 0:
                    BMI_val = Weight / ((Height / 100) ** 2)
                else:
                    BMI_val = 0.0
                BMI = st.number_input(
                    "Body Mass Index (BMI)",
                    help="Indeks massa tubuh",
                    value=float(BMI_val),
                    min_value=0.0,
                    format="%.2f",
                    key="admin_bmi"
                )

        st.divider()

        st.subheader(":material/accessibility_new: Komposisi Tubuh:")
        with st.container(height=100, border=True):
            row1 = st.columns([8.0, 0.2, 8.0, 0.2, 8.0])
            with row1[0]:
                TBFR = st.number_input(
                    "Total Body Fat Ratio (TBFR)",
                    help="Rasio lemak tubuh (%)",
                    min_value=0,
                    max_value=50,
                    key="admin_tbfr"
                )
            with row1[1]:
                st.html(vertical_divider)
            with row1[2]:
                VFA = st.number_input(
                    "Visceral Fat Area (VFA)",
                    help=" Luas lemak viseral",
                    min_value=0,
                    max_value=50,
                    key="admin_vfa"
                )
            with row1[3]:
                st.html(vertical_divider)
            with row1[4]:
                # Define HFA options
                HFA_OPTIONS = (
                    "Tidak ada penumpukan lemak",
                    "Tingkat 1 (ringan)",
                    "Tingkat 2 (sedang)",
                    "Tingkat 3 (parah)",
                    "Tingkat 4 (sangat parah)",
                )

                HFA = st.selectbox(
                    "Hepatic Fat Accumulation (HFA)",
                    HFA_OPTIONS,
                    help="Akumulasi lemak hati",
                    index=None,
                    placeholder="Akumulasi lemak hati?",
                    key="admin_hfa"
                )

        st.divider()

        st.subheader(":material/genetics: Indikator Biokimia:")
        with st.container(height=100, border=True):
            row1 = st.columns([8.0, 0.2, 8.0, 0.2, 8.0])
            with row1[0]:
                Glucose = st.number_input(
                    "Glucose",
                    help="Kadar glukosa",
                    min_value=0,
                    max_value=300,
                    key="admin_glucose"
                )
            with row1[1]:
                st.html(vertical_divider)
            with row1[2]:
                TC = st.number_input(
                    "Total Cholesterol (TC)",
                    help="Kolesterol total",
                    min_value=0,
                    max_value=300,
                    key="admin_tc"
                )
            with row1[3]:
                st.html(vertical_divider)
            with row1[4]:
                LDL = st.number_input(
                    "Low Density Lipoprotein (LDL)",
                    help="LDL (kolesterol jahat)",
                    min_value=0,
                    max_value=300,
                    key="admin_ldl"
                )
        
        with st.container(height=100, border=True):
            row2 = st.columns([8.0, 0.2, 8.0, 0.2, 8.0])
            with row2[0]:
                HDL = st.number_input(
                    "High Density Lipoprotein (HDL)",
                    help=" HDL (kolesterol baik)",
                    min_value=0,
                    max_value=100,
                    key="admin_hdl"
                )
            with row2[1]:
                st.html(vertical_divider)
            with row2[2]:
                Triglyceride = st.number_input(
                    "Triglyceride",
                    help="Trigliserida",
                    min_value=0,
                    max_value=300,
                    key="admin_trig"
                )
            with row2[3]:
                st.html(vertical_divider)
            with row2[4]:
                AST = st.number_input(
                    "Aspartat Aminotransferaz (AST)",
                    help="Enzim hati (fungsi hati)",
                    min_value=0,
                    max_value=150,
                    key="admin_ast"
                )
        
        with st.container(height=100, border=True):
            row3 = st.columns([8.0, 0.2, 8.0, 0.2, 8.0])
            with row3[0]:
                ALT = st.number_input(
                    "Alanin Aminotransferaz (ALT)",
                    help="Enzim hati (fungsi hati)",
                    min_value=0,
                    max_value=150,
                    key="admin_alt"
                )
            with row3[1]:
                st.html(vertical_divider)
            with row3[2]:
                ALP = st.number_input(
                    "Alkaline Phosphatase (ALP)",
                    help="Enzim hati (fungsi hati)",
                    min_value=0,
                    max_value=150,
                    key="admin_alp"
                )
            with row3[3]:
                st.html(vertical_divider)
            with row3[4]:
                CRP = st.selectbox(
                    "C-Reactive Protein (CRP)",
                    ("Ada inflamasi", "Tidak ada inflamasi"),
                    help="Penanda inflamasi",
                    index=None,
                    placeholder="Penanda inflamasi?",
                    key="admin_crp"
                )

        st.divider()
        
        # Tombol submit
        col1, col2, col3 = st.columns([1, 2, 1])
        with col2:
            submitted = st.button(
                "🏥 Lakukan Diagnosa", 
                type="primary", 
                use_container_width=True,
                key="admin_diagnose"
            )
            
            if submitted:
                # Validasi data pasien
                if not selected_patient_label:
                    st.warning("⚠️ Harap pilih pasien terlebih dahulu!")
                    return
                
                # Validasi semua field terisi
                required_fields = [
                    Age, Gender, CAD, Hypothyroidism, Hyperlipidemia, DM,
                    Height, Weight, BMI, TBFR, VFA, HFA,
                    Glucose, TC, LDL, HDL, Triglyceride, AST, ALT, ALP, CRP
                ]
                
                if any(field is None or (isinstance(field, (int, float)) and field == 0 and field not in [Age, Weight, Height]) for field in required_fields):
                    st.warning("⚠️ Harap lengkapi semua data sebelum melakukan diagnosa!")
                    return
                
                # Konversi input ke format numerik
                mapping_hfa = {label: idx for idx, label in enumerate(HFA_OPTIONS)}
                hfa_value = mapping_hfa.get(HFA) if HFA is not None else None
                
                input_values = [
                    Age,
                    1 if Gender == "Perempuan" else 0,
                    1 if CAD == "Ya" else 0,
                    1 if Hypothyroidism == "Ya" else 0,
                    1 if Hyperlipidemia == "Ya" else 0,
                    1 if DM == "Ya" else 0,
                    Height,
                    Weight,
                    BMI,
                    TBFR,
                    VFA,
                    hfa_value,
                    Glucose,
                    TC,
                    LDL,
                    HDL,
                    Triglyceride,
                    AST,
                    ALT,
                    ALP,
                    1 if CRP == "Ada inflamasi" else 0,
                ]
                
                # Lakukan prediksi
                with st.spinner("🔄 Sedang memproses diagnosa..."):
                    try:
                        result = predict_gallstone(input_values)
                        
                        if isinstance(result, str) and result.startswith("Prediction failed"):
                            st.error(f"❌ {result}")
                            return
                        
                        result_str = "positif" if result == 1 else "negatif"
                        
                        # Simpan hasil diagnosa
                        save_diagnosis_result(
                            patient_id=selected_patient['id'],
                            patient_name=selected_patient['name'],
                            result=result_str,
                            input_values=input_values
                        )
                        
                        st.success(f"✅ Diagnosa berhasil untuk pasien {selected_patient['name']}!")
                        
                        # Tampilkan hasil
                        col_result1, col_result2 = st.columns(2)
                        with col_result1:
                            st.metric(
                                label="Hasil Diagnosa",
                                value=result_str.upper(),
                                delta="Gallstone Status"
                            )
                        
                        with col_result2:
                            if result_str == "positif":
                                st.error("Ditemukan kemungkinan batu empedu. Disarankan konsultasi lebih lanjut.")
                            else:
                                st.success("Tidak ditemukan tanda-tanda batu empedu.")
                        
                        # Tampilkan faktor risiko
                        st.markdown("---")
                        st.markdown("### 📊 Faktor Risiko")
                        st.markdown(top_risk_factors(input_values))
                        
                        # Tampilkan saran kesehatan
                        st.markdown("---")
                        st.markdown("### 💡 Saran Kesehatan")
                        show_health_tips(input_values)
                        
                        # Tombol download
                        st.download_button(
                            label="📥 Download Laporan Lengkap",
                            data=download_report(result_str, input_values),
                            file_name=f"laporan_{selected_patient['id']}_{datetime.datetime.now().strftime('%Y%m%d')}.txt",
                            mime="text/plain",
                            type="primary",
                            use_container_width=True
                        )
                        
                    except Exception as e:
                        st.error(f"❌ Error dalam prediksi: {str(e)}")

def save_diagnosis_result(patient_id, patient_name, result, input_values):
    """Simpan hasil diagnosa ke file JSON"""
    try:
        # Buat folder data jika belum ada
        os.makedirs("data", exist_ok=True)
        
        # Load existing data
        diagnosis_data = []
        if os.path.exists("data/diagnosis_results.json"):
            with open("data/diagnosis_results.json", "r", encoding="utf-8") as f:
                diagnosis_data = json.load(f)
        
        # Create new record
        new_record = {
            "patient_id": patient_id,
            "patient_name": patient_name,
            "diagnosis_date": datetime.datetime.now().isoformat(),
            "result": result,
            "input_values": input_values,
            "diagnosed_by": st.session_state.username,
            "diagnosed_by_name": st.session_state.user_data.get("name", "Unknown")
        }
        
        # Add to data
        diagnosis_data.append(new_record)
        
        # Save back to file
        with open("data/diagnosis_results.json", "w", encoding="utf-8") as f:
            json.dump(diagnosis_data, f, indent=2, ensure_ascii=False)
            
    except Exception as e:
        st.error(f"Gagal menyimpan hasil: {e}")

def show_patient_data():
    st.header("📋 Data Pasien")
    
    # Load data pasien
    patients = load_patients()
    
    # Search bar
    search = st.text_input("🔍 Cari pasien (ID atau Nama)...")
    
    # Filter data
    filtered_patients = patients
    if search:
        search_lower = search.lower()
        filtered_patients = [
            p for p in patients 
            if search_lower in p["id"].lower() 
            or search_lower in p["name"].lower()
        ]
    
    # Display table
    if filtered_patients:
        df = pd.DataFrame(filtered_patients)
        
        # Add action buttons
        df["Aksi"] = "📊 Diagnosa"
        
        # Display table
        edited_df = st.data_editor(
            df,
            column_config={
                "id": st.column_config.TextColumn("ID Pasien", width="small"),
                "name": st.column_config.TextColumn("Nama", width="medium"),
                "gender": st.column_config.TextColumn("Jenis Kelamin", width="small"),
                "age": st.column_config.NumberColumn("Usia", width="small"),
                "Aksi": st.column_config.TextColumn("Aksi", width="small")
            },
            use_container_width=True,
            hide_index=True,
            disabled=["id", "name", "gender", "age"]
        )
        
        # Check if any action button clicked
        for idx, row in edited_df.iterrows():
            if st.button(f"Diagnosa {row['id']}", key=f"diagnose_{row['id']}"):
                st.session_state.selected_patient_id = row['id']
                st.rerun()
    
    else:
        st.info("Tidak ada data pasien yang ditemukan.")
    
    # Tombol tambah pasien baru
    st.markdown("---")
    with st.expander("➕ Tambah Pasien Baru"):
        col1, col2 = st.columns(2)
        with col1:
            new_id = st.text_input("ID Pasien Baru", placeholder="P006")
            new_name = st.text_input("Nama Pasien", placeholder="Nama lengkap")
        
        with col2:
            new_gender = st.selectbox("Jenis Kelamin", ["Laki-laki", "Perempuan"])
            new_age = st.number_input("Usia", min_value=0, max_value=120)
        
        if st.button("Simpan Pasien Baru", type="primary"):
            if new_id and new_name:
                # Tambahkan ke daftar
                new_patient = {
                    "id": new_id,
                    "name": new_name,
                    "gender": new_gender,
                    "age": new_age
                }
                patients.append(new_patient)
                
                # Simpan ke file
                try:
                    with open("data/patients.json", "w", encoding="utf-8") as f:
                        json.dump(patients, f, indent=2, ensure_ascii=False)
                    st.success(f"Pasien {new_name} berhasil ditambahkan!")
                    st.rerun()
                except Exception as e:
                    st.error(f"Gagal menyimpan: {e}")
            else:
                st.warning("ID dan Nama harus diisi!")

def show_diagnosis_history():
    """Tampilkan riwayat diagnosa semua pasien"""
    try:
        if os.path.exists("data/diagnosis_results.json"):
            with open("data/diagnosis_results.json", "r", encoding="utf-8") as f:
                data = json.load(f)
            
            if data:
                # Convert to DataFrame
                df = pd.DataFrame(data)
                
                # Format columns
                df['diagnosis_date'] = pd.to_datetime(df['diagnosis_date']).dt.strftime('%Y-%m-%d %H:%M')
                
                # Display
                st.dataframe(
                    df[['patient_id', 'patient_name', 'diagnosis_date', 'result', 'diagnosed_by_name']],
                    column_config={
                        "patient_id": "ID Pasien",
                        "patient_name": "Nama Pasien",
                        "diagnosis_date": "Tanggal Diagnosa",
                        "result": "Hasil",
                        "diagnosed_by_name": "Didiagnosa Oleh"
                    },
                    use_container_width=True,
                    hide_index=True
                )
                
                # Statistics
                st.markdown("---")
                col1, col2, col3 = st.columns(3)
                with col1:
                    st.metric("Total Diagnosa", len(df))
                with col2:
                    positive = len(df[df['result'] == 'positif'])
                    st.metric("Hasil Positif", positive)
                with col3:
                    st.metric("Hasil Negatif", len(df) - positive)
            else:
                st.info("Belum ada riwayat diagnosa.")
    except Exception as e:
        st.error(f"Error loading history: {e}")

def show_settings():
    st.header("⚙️ Pengaturan Sistem")
    
    with st.container(border=True):
        st.subheader("Informasi Model")
        st.info("""
        **Model:** Random Forest Classifier
        **Versi:** 1.0.0
        **Dataset:** 1000+ samples
        **Features:** 21 parameter klinis
        **Accuracy:** 92.3%
        **Terakhir Update:** 2024-01-01
        """)
    
    with st.container(border=True):
        st.subheader("Riwayat Diagnosa")
        show_diagnosis_history()
    
    with st.container(border=True):
        st.subheader("Ekspor Data")
        col1, col2 = st.columns(2)
        with col1:
            if st.button("📤 Export ke CSV", use_container_width=True):
                try:
                    if os.path.exists("data/diagnosis_results.json"):
                        with open("data/diagnosis_results.json", "r") as f:
                            data = json.load(f)
                        
                        df = pd.DataFrame(data)
                        csv = df.to_csv(index=False)
                        
                        st.download_button(
                            label="Download CSV",
                            data=csv,
                            file_name=f"diagnosis_data_{datetime.datetime.now().strftime('%Y%m%d')}.csv",
                            mime="text/csv"
                        )
                except Exception as e:
                    st.error(f"Error: {e}")
        
        with col2:
            if st.button("🧹 Clear History", type="secondary", use_container_width=True):
                if st.checkbox("Saya yakin ingin menghapus semua riwayat"):
                    try:
                        os.remove("data/diagnosis_results.json")
                        st.success("Riwayat berhasil dihapus!")
                        st.rerun()
                    except:
                        st.info("Tidak ada riwayat untuk dihapus.")