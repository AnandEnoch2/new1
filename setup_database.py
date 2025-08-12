#!/usr/bin/env python3
"""
Setup script to create all required tables in Supabase database
This script will create tables using the REST API
"""

import os
import requests
import json

def create_supabase_tables():
    """Create all required tables in Supabase"""
    
    # Get credentials
    database_url = os.getenv('DATABASE_URL', '')
    api_key = os.getenv('SUPABASE_ANON_KEY', '')
    
    if not database_url or not api_key:
        print("Error: Missing DATABASE_URL or SUPABASE_ANON_KEY environment variables")
        return False
    
    # Extract project info
    project_id = database_url.replace('https://', '').replace('.supabase.co', '')
    supabase_url = f"https://{project_id}.supabase.co"
    
    print(f"Setting up database for project: {project_id}")
    
    # Headers for API calls
    headers = {
        'apikey': api_key,
        'Authorization': f'Bearer {api_key}',
        'Content-Type': 'application/json'
    }
    
    # Create tables by inserting sample data (this will auto-create tables in some cases)
    # or use SQL through the Supabase dashboard
    
    tables_created = []
    
    # First try to check if tables exist by making simple queries
    test_tables = ['users', 'admins', 'patients', 'heart_disease_tests']
    
    for table in test_tables:
        try:
            response = requests.get(
                f"{supabase_url}/rest/v1/{table}?select=id&limit=1",
                headers=headers,
                timeout=10
            )
            if response.status_code == 200:
                print(f"✓ Table '{table}' exists")
                tables_created.append(table)
            else:
                print(f"✗ Table '{table}' does not exist")
        except Exception as e:
            print(f"✗ Error checking table '{table}': {e}")
    
    if len(tables_created) == len(test_tables):
        print("All tables exist!")
        return True
    else:
        print("\nSome tables are missing. Please create them manually in Supabase dashboard.")
        print("Use the SQL Editor in Supabase dashboard to run the following SQL:")
        print("\n" + "="*50)
        print(get_create_tables_sql())
        print("="*50)
        return False

def get_create_tables_sql():
    """Return the SQL statements to create all tables"""
    return """
-- Users table for regular user authentication
CREATE TABLE IF NOT EXISTS users (
    id SERIAL PRIMARY KEY,
    username VARCHAR(50) UNIQUE NOT NULL,
    email VARCHAR(100) UNIQUE NOT NULL,
    password_hash VARCHAR(255) NOT NULL,
    full_name VARCHAR(100) NOT NULL,
    created_at TIMESTAMP DEFAULT NOW(),
    is_active BOOLEAN DEFAULT TRUE
);

-- Admins table for administrative users
CREATE TABLE IF NOT EXISTS admins (
    id SERIAL PRIMARY KEY,
    username VARCHAR(50) UNIQUE NOT NULL,
    email VARCHAR(100) UNIQUE NOT NULL,
    password_hash VARCHAR(255) NOT NULL,
    full_name VARCHAR(100) NOT NULL,
    created_at TIMESTAMP DEFAULT NOW(),
    is_active BOOLEAN DEFAULT TRUE
);

-- Patients table for storing patient information
CREATE TABLE IF NOT EXISTS patients (
    id SERIAL PRIMARY KEY,
    full_name VARCHAR(100) NOT NULL,
    email VARCHAR(100),
    phone VARCHAR(20),
    date_of_birth DATE,
    gender VARCHAR(10),
    address TEXT,
    emergency_contact VARCHAR(100),
    emergency_phone VARCHAR(20),
    created_at TIMESTAMP DEFAULT NOW(),
    updated_at TIMESTAMP DEFAULT NOW()
);

-- Heart disease tests table for storing test results
CREATE TABLE IF NOT EXISTS heart_disease_tests (
    id SERIAL PRIMARY KEY,
    patient_id INTEGER REFERENCES patients(id) ON DELETE CASCADE,
    admin_id INTEGER REFERENCES admins(id) ON DELETE SET NULL,
    age INTEGER NOT NULL,
    sex INTEGER NOT NULL,
    chest_pain_type INTEGER NOT NULL,
    resting_bp INTEGER NOT NULL,
    cholesterol INTEGER NOT NULL,
    fasting_bs INTEGER NOT NULL,
    resting_ecg INTEGER NOT NULL,
    max_hr INTEGER NOT NULL,
    exercise_angina INTEGER NOT NULL,
    oldpeak FLOAT NOT NULL,
    st_slope INTEGER NOT NULL,
    risk_probability FLOAT NOT NULL,
    risk_level VARCHAR(20) NOT NULL,
    confidence FLOAT NOT NULL,
    test_date TIMESTAMP DEFAULT NOW(),
    created_at TIMESTAMP DEFAULT NOW(),
    notes TEXT,
    pdf_report_path VARCHAR(255)
);

-- Insert default admin user (username: admin, password: admin123)
INSERT INTO admins (username, email, password_hash, full_name) 
VALUES (
    'admin',
    'admin@heartcare.com',
    '$2b$12$LQv3c1yqBWVHxkd0LHAkCOYz6TtxMQJqhN8/LewaNzT0m2jBz9fSW',
    'System Administrator'
) ON CONFLICT (username) DO NOTHING;

-- Create indexes for better performance
CREATE INDEX IF NOT EXISTS idx_patients_name ON patients(full_name);
CREATE INDEX IF NOT EXISTS idx_patients_email ON patients(email);
CREATE INDEX IF NOT EXISTS idx_tests_patient ON heart_disease_tests(patient_id);
CREATE INDEX IF NOT EXISTS idx_tests_date ON heart_disease_tests(test_date);
CREATE INDEX IF NOT EXISTS idx_users_username ON users(username);
CREATE INDEX IF NOT EXISTS idx_admins_username ON admins(username);
"""

if __name__ == "__main__":
    create_supabase_tables()