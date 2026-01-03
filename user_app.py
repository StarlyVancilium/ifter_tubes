import streamlit as st
import pandas as pd
import json
import os
from datetime import datetime
from utils.randForest_utils import download_report

def show_user_app():
    st.title("👤 Dashboard Pasien")
    
    # Get user data from session
    user_data = st.session_state.user_data
    patient_id = user_data.get('patient_id')
    
    if not patient_id:
        st.error("❌ ID Pasien tidak ditemukan. Hubungi administrator.")
        return
    
    st.markdown(f"### Selamat datang, {user_data['name']}!")
    st.markdown(f"**ID Pasien:** {patient_id}")
    st.markdown("---")
    
    # Tab untuk user
    tab1, tab2, tab3 = st.tabs(["📋 Riwayat Diagnosa", "📈 Statistik Kesehatan", "👤 Profil Saya"])
    
    with tab1:
        show_user_history(patient_id)
    
    with tab2:
        show_user_statistics(patient_id)
    
    with tab3:
        show_user_profile(user_data)

def show_user_history(patient_id):
    """Tampilkan riwayat diagnosa user berdasarkan ID"""
    st.header("📋 Riwayat Diagnosa Saya")
    
    try:
        if os.path.exists("data/diagnosis_results.json"):
            with open("data/diagnosis_results.json", "r", encoding="utf-8") as f:
                all_data = json.load(f)
            
            # Filter data untuk user ini berdasarkan patient_id
            user_history = [d for d in all_data if d.get('patient_id') == patient_id]
            
            if user_history:
                # Sort by date (newest first)
                user_history.sort(key=lambda x: x['diagnosis_date'], reverse=True)
                
                # Display total stats
                total = len(user_history)
                positive = sum(1 for d in user_history if d['result'] == 'positif')
                negative = total - positive
                
                col1, col2, col3 = st.columns(3)
                with col1:
                    st.metric("Total Pemeriksaan", total)
                with col2:
                    st.metric("Hasil Positif", positive)
                with col3:
                    st.metric("Hasil Negatif", negative)
                
                st.markdown("---")
                
                # Display each diagnosis
                for i, record in enumerate(user_history):
                    with st.container(border=True):
                        col1, col2, col3 = st.columns([3, 1, 2])
                        
                        with col1:
                            st.markdown(f"#### Pemeriksaan #{i+1}")
                            date_obj = datetime.fromisoformat(record['diagnosis_date'])
                            st.markdown(f"**Tanggal:** {date_obj.strftime('%d %B %Y %H:%M')}")
                            st.markdown(f"**Didiagnosa oleh:** {record.get('diagnosed_by_name', 'N/A')}")
                        
                        with col2:
                            result = record['result']
                            if result == "positif":
                                st.error(f"**Hasil:**\n# {result.upper()}")
                            else:
                                st.success(f"**Hasil:**\n# {result.upper()}")
                        
                        with col3:
                            # Extract key metrics
                            input_vals = record['input_values']
                            if len(input_vals) >= 9:
                                bmi = input_vals[8]
                                glucose = input_vals[12]
                                
                                st.metric("BMI", f"{bmi:.1f}")
                                st.metric("Glukosa", f"{glucose}")
                            
                            # Download button
                            report_data = download_report(result, input_vals)
                            st.download_button(
                                label="📄 Download",
                                data=report_data,
                                file_name=f"laporan_{patient_id}_{date_obj.strftime('%Y%m%d')}.txt",
                                mime="text/plain",
                                key=f"download_{i}",
                                use_container_width=True
                            )
                        
                        # Expand for details
                        with st.expander("📊 Lihat Detail Lengkap"):
                            show_diagnosis_details(record)
                        
                        st.divider()
            else:
                st.info("""
                ## 📝 Belum ada riwayat diagnosa
                
                Anda belum pernah melakukan pemeriksaan gallstone. 
                Silakan hubungi administrator atau dokter untuk melakukan pemeriksaan.
                """)
        else:
            st.info("Belum ada riwayat diagnosa.")
            
    except Exception as e:
        st.error(f"Error loading history: {e}")

def show_diagnosis_details(record):
    """Tampilkan detail diagnosa"""
    input_vals = record['input_values']
    
    if len(input_vals) < 21:
        st.warning("Data tidak lengkap")
        return
    
    # Create columns for details
    col1, col2, col3 = st.columns(3)
    
    with col1:
        st.markdown("**Demografi**")
        st.markdown(f"- Usia: {input_vals[0]} tahun")
        st.markdown(f"- Jenis Kelamin: {'Perempuan' if input_vals[1] == 1 else 'Laki-laki'}")
        st.markdown(f"- CAD: {'Ya' if input_vals[2] == 1 else 'Tidak'}")
        st.markdown(f"- Hipotiroid: {'Ya' if input_vals[3] == 1 else 'Tidak'}")
    
    with col2:
        st.markdown("**Komposisi Tubuh**")
        st.markdown(f"- Tinggi: {input_vals[6]} cm")
        st.markdown(f"- Berat: {input_vals[7]} kg")
        st.markdown(f"- BMI: {input_vals[8]:.1f}")
        st.markdown(f"- TBFR: {input_vals[9]}%")
        st.markdown(f"- VFA: {input_vals[10]}")
    
    with col3:
        st.markdown("**Biokimia**")
        st.markdown(f"- Glukosa: {input_vals[12]} mg/dL")
        st.markdown(f"- Kolesterol: {input_vals[13]} mg/dL")
        st.markdown(f"- LDL: {input_vals[14]} mg/dL")
        st.markdown(f"- HDL: {input_vals[15]} mg/dL")
        st.markdown(f"- Trigliserida: {input_vals[16]} mg/dL")

def show_user_statistics(patient_id):
    """Tampilkan statistik kesehatan user"""
    st.header("📈 Statistik Kesehatan")
    
    try:
        if os.path.exists("data/diagnosis_results.json"):
            with open("data/diagnosis_results.json", "r", encoding="utf-8") as f:
                all_data = json.load(f)
            
            user_history = [d for d in all_data if d.get('patient_id') == patient_id]
            
            if user_history:
                # Latest examination
                latest = user_history[0]
                latest_result = latest['result']
                latest_date = datetime.fromisoformat(latest['diagnosis_date']).strftime('%d %B %Y')
                
                # Display current status
                st.subheader("Status Terkini")
                col1, col2 = st.columns(2)
                
                with col1:
                    if latest_result == "positif":
                        st.error(f"""
                        ## ⚠️ Perlu Perhatian
                        
                        **Hasil terakhir:** Positif
                        **Tanggal:** {latest_date}
                        
                        Disarankan untuk konsultasi lebih lanjut dengan dokter.
                        """)
                    else:
                        st.success(f"""
                        ## ✅ Kondisi Baik
                        
                        **Hasil terakhir:** Negatif
                        **Tanggal:** {latest_date}
                        
                        Pertahankan pola hidup sehat.
                        """)
                
                with col2:
                    # Health metrics chart
                    st.markdown("**Trend Kesehatan**")
                    
                    # Extract BMI values
                    bmi_data = []
                    for record in user_history:
                        if len(record['input_values']) >= 9:
                            date = datetime.fromisoformat(record['diagnosis_date']).strftime('%Y-%m-%d')
                            bmi = record['input_values'][8]
                            glucose = record['input_values'][12]
                            bmi_data.append({
                                "Tanggal": date,
                                "BMI": bmi,
                                "Glukosa": glucose
                            })
                    
                    if bmi_data:
                        df = pd.DataFrame(bmi_data)
                        st.line_chart(df.set_index('Tanggal')[['BMI', 'Glukosa']])
                
                # Health tips
                st.markdown("---")
                st.subheader("💡 Tips Kesehatan")
                
                tips = [
                    "🍎 Konsumsi makanan tinggi serat seperti buah dan sayuran",
                    "💧 Minum air putih minimal 8 gelas per hari",
                    "🏃‍♂️ Olahraga teratur 30 menit sehari",
                    "⚖️ Jaga berat badan ideal",
                    "🚫 Hindari makanan berlemak tinggi",
                    "🩺 Rutin periksa kesehatan 6 bulan sekali"
                ]
                
                for tip in tips:
                    st.markdown(f"- {tip}")
            else:
                st.info("Belum ada data statistik.")
        else:
            st.info("Belum ada data statistik.")
    
    except Exception as e:
        st.error(f"Error loading statistics: {e}")

def show_user_profile(user_data):
    """Tampilkan profil user"""
    st.header("👤 Profil Saya")
    
    with st.container(border=True):
        col1, col2 = st.columns([1, 2])
        
        with col1:
            st.markdown("### Informasi Pribadi")
            st.markdown(f"**Nama:** {user_data['name']}")
            st.markdown(f"**Username:** {st.session_state.username}")
            st.markdown(f"**ID Pasien:** {user_data.get('patient_id', 'N/A')}")
            st.markdown(f"**Role:** {user_data['role'].capitalize()}")
        
        with col2:
            st.markdown("### Kontak & Bantuan")
            st.markdown("""
            **Jika membutuhkan bantuan:**
            - Hubungi administrator di: admin@rumahsakit.com
            - Telepon: (021) 1234-5678
            - Jam operasional: Senin-Jumat, 08:00-16:00
            
            **Untuk pemeriksaan baru:**
            - Hubungi dokter atau administrator
            - Bawa hasil laboratorium terkini
            - Datang dalam keadaan puasa 8-10 jam
            """)
    
    # Security settings
    with st.container(border=True):
        st.markdown("### 🔒 Keamanan Akun")
        
        current_password = st.text_input("Password Saat Ini", type="password")
        new_password = st.text_input("Password Baru", type="password")
        confirm_password = st.text_input("Konfirmasi Password Baru", type="password")
        
        if st.button("Ubah Password", type="secondary"):
            if new_password and new_password == confirm_password:
                st.success("Password berhasil diubah!")
            else:
                st.error("Password baru tidak cocok atau kosong.")
    
    # Quick actions
    st.markdown("---")
    st.markdown("### ⚡ Aksi Cepat")
    
    col1, col2, col3 = st.columns(3)
    
    with col1:
        if st.button("📅 Jadwalkan Pemeriksaan", use_container_width=True):
            st.info("Hubungi administrator untuk menjadwalkan pemeriksaan baru.")
    
    with col2:
        if st.button("📞 Hubungi Dokter", use_container_width=True):
            st.info("Telepon: (021) 1234-5678 ext. 123")
    
    with col3:
        if st.button("🏥 Lokasi Rumah Sakit", use_container_width=True):
            st.info("Jl. Kesehatan No. 123, Jakarta Pusat")