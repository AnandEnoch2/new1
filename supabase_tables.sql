-- SQL commands to create tables in your Supabase dashboard
-- Go to your Supabase project → SQL Editor and run these commands:

-- 1. Create users table for regular users
CREATE TABLE IF NOT EXISTS users (
    id SERIAL PRIMARY KEY,
    username VARCHAR(50) UNIQUE NOT NULL,
    email VARCHAR(100) UNIQUE NOT NULL,
    password_hash VARCHAR(255) NOT NULL,
    full_name VARCHAR(100) NOT NULL,
    created_at TIMESTAMP DEFAULT NOW(),
    is_active BOOLEAN DEFAULT TRUE
);

-- 2. Create admins table (separate from users)
CREATE TABLE IF NOT EXISTS admins (
    id SERIAL PRIMARY KEY,
    username VARCHAR(50) UNIQUE NOT NULL,
    email VARCHAR(100) UNIQUE NOT NULL,
    password_hash VARCHAR(255) NOT NULL,
    full_name VARCHAR(100) NOT NULL,
    created_at TIMESTAMP DEFAULT NOW(),
    is_active BOOLEAN DEFAULT TRUE
);

-- 3. Create patients table
CREATE TABLE IF NOT EXISTS patients (
    id SERIAL PRIMARY KEY,
    full_name VARCHAR(100) NOT NULL,
    email VARCHAR(100),
    phone VARCHAR(20),
    date_of_birth TIMESTAMP,
    gender VARCHAR(10),
    address TEXT,
    emergency_contact VARCHAR(100),
    emergency_phone VARCHAR(20),
    created_at TIMESTAMP DEFAULT NOW(),
    updated_at TIMESTAMP DEFAULT NOW()
);

-- 4. Create heart disease tests table
CREATE TABLE IF NOT EXISTS heart_disease_tests (
    id SERIAL PRIMARY KEY,
    patient_id INTEGER REFERENCES patients(id),
    admin_id INTEGER REFERENCES admins(id),
    age INTEGER NOT NULL,
    sex VARCHAR(10) NOT NULL,
    chest_pain_type VARCHAR(50) NOT NULL,
    resting_bp INTEGER NOT NULL,
    cholesterol INTEGER NOT NULL,
    fasting_bs VARCHAR(10) NOT NULL,
    resting_ecg VARCHAR(50) NOT NULL,
    max_hr INTEGER NOT NULL,
    exercise_angina VARCHAR(10) NOT NULL,
    oldpeak FLOAT NOT NULL,
    st_slope VARCHAR(20) NOT NULL,
    prediction INTEGER NOT NULL,
    risk_probability FLOAT NOT NULL,
    confidence FLOAT NOT NULL,
    risk_level VARCHAR(20) NOT NULL,
    test_date TIMESTAMP DEFAULT NOW(),
    notes TEXT,
    pdf_report_path VARCHAR(255)
);

-- 5. Insert default admin user (password is hashed version of "admin123")
INSERT INTO admins (username, email, password_hash, full_name) 
VALUES (
    'admin', 
    'admin@heartcare.com', 
    '$2b$12$LQv3c1yqBWVHxkd0LHAkCOYz6TtxMQJqhN8/LeaN5n4CGCxbS5.F6',
    'System Administrator'
) ON CONFLICT (username) DO NOTHING;