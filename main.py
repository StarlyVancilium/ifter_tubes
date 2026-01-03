import streamlit as st
import json
import os
from datetime import datetime

# Set page config
st.set_page_config(
    page_title="Sistem Diagnosa Gallstone",
    page_icon="🏥",
    layout="wide",
    initial_sidebar_state="collapsed"
)

# Fungsi untuk memuat data user
def load_users():
    """Memuat data user dari file JSON"""
    users_data = {
        "admin": {
            "password": "admin123",
            "role": "admin",
            "name": "Administrator"
        },
        "user1": {
            "password": "user123",
            "role": "user",
            "name": "John Doe",
            "patient_id": "P001"
        },
        "user2": {
            "password": "user123",
            "role": "user",
            "name": "Jane Smith",
            "patient_id": "P002"
        },
        "dr_ahmad": {
            "password": "dokter123",
            "role": "admin",
            "name": "Dr. Ahmad"
        }
    }
    return users_data

# Inisialisasi session state
if 'authenticated' not in st.session_state:
    st.session_state.authenticated = False
if 'username' not in st.session_state:
    st.session_state.username = None
if 'role' not in st.session_state:
    st.session_state.role = None
if 'user_data' not in st.session_state:
    st.session_state.user_data = None

# Fungsi login
def login(username, password):
    from utils.auth_utils import authenticate_user
    
    result = authenticate_user(username, password)
    
    if result["authenticated"]:
        st.session_state.authenticated = True
        st.session_state.username = result["username"]
        st.session_state.role = result["role"]
        st.session_state.user_data = result["user_data"]
        return True
    
    return False

# Fungsi logout
def logout():
    st.session_state.authenticated = False
    st.session_state.username = None
    st.session_state.role = None
    st.session_state.user_data = None

# UI Login
def show_login():
    st.title("🏥 Sistem Diagnosa Gallstone")
    st.markdown("---")
    
    col1, col2, col3 = st.columns([1, 2, 1])
    
    with col2:
        with st.container(border=True):
            st.markdown("### 🔐 Login")
            
            tab1, tab2 = st.tabs(["Login", "Informasi Akun"])
            
            with tab1:
                username = st.text_input("Username", placeholder="Masukkan username")
                password = st.text_input("Password", type="password", placeholder="Masukkan password")
                
                col_btn1, col_btn2 = st.columns(2)
                with col_btn1:
                    if st.button("Login", type="primary", use_container_width=True):
                        if login(username, password):
                            st.success(f"Login berhasil sebagai {st.session_state.user_data['name']}!")
                            st.rerun()
                        else:
                            st.error("Username atau password salah!")
                
                with col_btn2:
                    if st.button("Reset", type="secondary", use_container_width=True):
                        st.rerun()
            
            with tab2:
                st.markdown("#### Akun Tersedia:")
                
                st.markdown("**Admin:**")
                st.code("Username: admin\nPassword: admin123")
                st.code("Username: dr_ahmad\nPassword: dokter123")
                
                st.markdown("**User:**")
                st.code("Username: user1\nPassword: user123")
                st.code("Username: user2\nPassword: user123")
                
                st.info("💡 User hanya dapat melihat hasil diagnosa sendiri. Admin dapat melakukan diagnosa untuk semua user.")

# Main App setelah login
def show_main_app():
    # Sidebar dengan info user
    with st.sidebar:
        st.markdown(f"### 👤 {st.session_state.user_data['name']}")
        st.markdown(f"**Role:** {st.session_state.role.capitalize()}")
        if 'patient_id' in st.session_state.user_data:
            st.markdown(f"**ID Pasien:** {st.session_state.user_data['patient_id']}")
        st.markdown("---")
        
        if st.button("🚪 Logout", use_container_width=True):
            logout()
            st.rerun()
    
    # Redirect berdasarkan role
    if st.session_state.role == "admin":
        import admin_app
        admin_app.show_admin_app()
    else:
        import user_app
        user_app.show_user_app()

# Main logic
if not st.session_state.authenticated:
    show_login()
else:
    show_main_app()