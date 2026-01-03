import streamlit as st
import hashlib
import json
import os

def hash_password(password):
    """Hash password menggunakan SHA-256"""
    return hashlib.sha256(password.encode()).hexdigest()

def get_default_users():
    """Return default users untuk sistem"""
    return {
        "admin": {
            "password": "admin123",  # Password plain untuk kemudahan
            "role": "admin",
            "name": "Administrator",
            "email": "admin@hospital.com"
        },
        "dr_ahmad": {
            "password": "dokter123",
            "role": "admin",
            "name": "Dr. Ahmad",
            "email": "ahmad@hospital.com"
        },
        "user1": {
            "password": "user123",
            "role": "user",
            "name": "John Doe",
            "patient_id": "P001",  # ID pasien
            "email": "john@example.com"
        },
        "user2": {
            "password": "user123",
            "role": "user",
            "name": "Jane Smith",
            "patient_id": "P002",  # ID pasien
            "email": "jane@example.com"
        }
    }

def authenticate_user(username, password):
    """Autentikasi user dengan password plain"""
    users = get_default_users()
    
    if username in users:
        user_data = users[username]
        
        if user_data["password"] == password:
            # Hapus password dari data yang dikembalikan
            user_data_copy = user_data.copy()
            user_data_copy.pop("password", None)
            
            return {
                "authenticated": True,
                "username": username,
                "role": user_data["role"],
                "user_data": user_data_copy
            }
    
    return {"authenticated": False}