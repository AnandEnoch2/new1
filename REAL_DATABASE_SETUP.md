# 🚀 Real Database Mode Setup Guide

## Quick Setup (5 minutes)

### Step 1: Access Supabase Dashboard
1. Go to your [Supabase Dashboard](https://supabase.com/dashboard/projects)
2. Select your project: `hbyxhqhghhtwdanqqxmx`
3. Click on **SQL Editor** in the left sidebar

### Step 2: Create Tables
Copy and paste the following SQL into the SQL Editor and click **RUN**:

```sql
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

-- Add sample patient data
INSERT INTO patients (full_name, email, phone, gender, date_of_birth) VALUES
('John Smith', 'john.smith@email.com', '+1-555-0001', 'Male', '1978-05-15'),
('Sarah Johnson', 'sarah.j@email.com', '+1-555-0002', 'Female', '1985-12-03'),
('Michael Brown', 'mike.brown@email.com', '+1-555-0003', 'Male', '1971-09-22')
ON CONFLICT DO NOTHING;

-- Create performance indexes
CREATE INDEX IF NOT EXISTS idx_patients_name ON patients(full_name);
CREATE INDEX IF NOT EXISTS idx_patients_email ON patients(email);
CREATE INDEX IF NOT EXISTS idx_tests_patient ON heart_disease_tests(patient_id);
CREATE INDEX IF NOT EXISTS idx_tests_date ON heart_disease_tests(test_date);
CREATE INDEX IF NOT EXISTS idx_users_username ON users(username);
CREATE INDEX IF NOT EXISTS idx_admins_username ON admins(username);
```

### Step 3: Restart Application
After running the SQL, restart the Streamlit application and you'll see:
- ✅ All tables exist! Database is ready.
- Real database mode activated
- All CRUD operations working with persistent storage

## What You Get in Real Mode

### ✅ Full Database Functionality
- **Patient Management**: Create, search, and manage real patient records
- **Test History**: Persistent storage of all heart disease assessments  
- **Admin System**: Multi-user admin management with secure authentication
- **Data Persistence**: All data survives application restarts
- **Reporting**: Complete PDF reports with database-backed patient information

### ✅ Sample Data Included
- Default admin account: `admin` / `admin123`
- 3 sample patients with realistic data
- Performance optimized with proper indexes

### ✅ Production Ready Features
- Proper foreign key relationships
- Data validation and constraints
- Optimized queries with indexes
- Secure password hashing
- Comprehensive error handling

## Verification

Once tables are created, you'll see in the application logs:
```
✓ Table 'users' exists
✓ Table 'admins' exists  
✓ Table 'patients' exists
✓ Table 'heart_disease_tests' exists
All tables exist! Database is ready.
Default admin created successfully
```

## Troubleshooting

If you see table creation errors:
1. Check that your Supabase project is active
2. Verify DATABASE_URL and SUPABASE_ANON_KEY are correct
3. Ensure the SQL was executed successfully in Supabase dashboard
4. Restart the application after table creation

## Support

The application automatically detects when tables exist and switches to real database mode. No code changes needed - just create the tables and restart!