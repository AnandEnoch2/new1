-- Heart Disease Prediction System Database Schema
-- Run this SQL in Supabase SQL Editor to create all required tables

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

-- Insert some sample data for testing
INSERT INTO patients (full_name, email, phone, gender, age) VALUES
('John Smith', 'john.smith@email.com', '+1-555-0001', 'Male', 45),
('Sarah Johnson', 'sarah.j@email.com', '+1-555-0002', 'Female', 38),
('Michael Brown', 'mike.brown@email.com', '+1-555-0003', 'Male', 52)
ON CONFLICT DO NOTHING;

-- Add sample heart disease test data
INSERT INTO heart_disease_tests (
    patient_id, admin_id, age, sex, chest_pain_type, resting_bp, cholesterol,
    fasting_bs, resting_ecg, max_hr, exercise_angina, oldpeak, st_slope,
    risk_probability, risk_level, confidence, notes
) VALUES
(1, 1, 45, 1, 2, 120, 200, 0, 0, 150, 0, 1.0, 1, 0.25, 'Low Risk', 0.85, 'Regular checkup - all parameters normal'),
(2, 1, 38, 0, 1, 110, 180, 0, 0, 160, 0, 0.5, 1, 0.15, 'Low Risk', 0.90, 'Excellent health indicators'),
(3, 1, 52, 1, 3, 140, 250, 1, 1, 130, 1, 2.0, 2, 0.75, 'High Risk', 0.78, 'Multiple risk factors present - recommend lifestyle changes')
ON CONFLICT DO NOTHING;