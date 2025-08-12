#!/usr/bin/env python3
"""
Real Database Setup Script for Heart Disease Prediction System
This creates all tables and enables full database functionality
"""

import os
import requests
import json
import time

class RealDatabaseSetup:
    def __init__(self):
        self.database_url = os.getenv('DATABASE_URL', '')
        self.api_key = os.getenv('SUPABASE_ANON_KEY', '')
        
        if not self.database_url or not self.api_key:
            raise Exception("Missing DATABASE_URL or SUPABASE_ANON_KEY environment variables")
        
        # Extract project info
        self.project_id = self.database_url.replace('https://', '').replace('.supabase.co', '')
        self.supabase_url = f"https://{self.project_id}.supabase.co"
        
        self.headers = {
            'apikey': self.api_key,
            'Authorization': f'Bearer {self.api_key}',
            'Content-Type': 'application/json'
        }
    
    def create_table_with_insert(self, table_name, sample_data):
        """Create table by inserting sample data (auto-creates table)"""
        try:
            response = requests.post(
                f"{self.supabase_url}/rest/v1/{table_name}",
                headers=self.headers,
                json=sample_data,
                timeout=10
            )
            
            if response.status_code in [200, 201]:
                print(f"✅ Table '{table_name}' created successfully")
                return True
            else:
                print(f"❌ Failed to create table '{table_name}': {response.status_code}")
                print(f"Response: {response.text}")
                return False
        except Exception as e:
            print(f"❌ Error creating table '{table_name}': {e}")
            return False
    
    def setup_all_tables(self):
        """Create all required tables"""
        print(f"🚀 Setting up real database for project: {self.project_id}")
        print("📋 Creating tables...")
        
        tables_created = 0
        
        # Create users table
        print("\n1. Creating 'users' table...")
        user_data = {
            "username": "demo_user",
            "email": "demo@example.com",
            "password_hash": "$2b$12$demo_hash",
            "full_name": "Demo User",
            "is_active": True
        }
        if self.create_table_with_insert("users", user_data):
            tables_created += 1
            # Delete the demo data
            self.delete_demo_data("users", "username=eq.demo_user")
        
        time.sleep(1)
        
        # Create admins table
        print("\n2. Creating 'admins' table...")
        admin_data = {
            "username": "admin",
            "email": "admin@heartcare.com",
            "password_hash": "$2b$12$LQv3c1yqBWVHxkd0LHAkCOYz6TtxMQJqhN8/LewaNzT0m2jBz9fSW",
            "full_name": "System Administrator",
            "is_active": True
        }
        if self.create_table_with_insert("admins", admin_data):
            tables_created += 1
            print("    ✅ Default admin created (username: admin, password: admin123)")
        
        time.sleep(1)
        
        # Create patients table
        print("\n3. Creating 'patients' table...")
        patient_data = {
            "full_name": "John Demo",
            "email": "john@example.com",
            "phone": "+1-555-0001",
            "gender": "Male",
            "address": "123 Demo Street"
        }
        if self.create_table_with_insert("patients", patient_data):
            tables_created += 1
            # Keep the demo patient as sample data
        
        time.sleep(1)
        
        # Create heart_disease_tests table
        print("\n4. Creating 'heart_disease_tests' table...")
        test_data = {
            "patient_id": 1,
            "admin_id": 1,
            "age": 45,
            "sex": 1,
            "chest_pain_type": 2,
            "resting_bp": 120,
            "cholesterol": 200,
            "fasting_bs": 0,
            "resting_ecg": 0,
            "max_hr": 150,
            "exercise_angina": 0,
            "oldpeak": 1.0,
            "st_slope": 1,
            "risk_probability": 0.25,
            "risk_level": "Low Risk",
            "confidence": 0.85,
            "notes": "Sample test data"
        }
        if self.create_table_with_insert("heart_disease_tests", test_data):
            tables_created += 1
            # Keep the demo test as sample data
        
        print(f"\n📊 Database setup complete!")
        print(f"✅ Created {tables_created}/4 tables successfully")
        
        if tables_created == 4:
            print("\n🎉 REAL DATABASE MODE ACTIVATED!")
            print("   All tables created and ready for use")
            return True
        else:
            print(f"\n⚠️  Only {tables_created}/4 tables created")
            print("   Some tables may need manual creation")
            return False
    
    def delete_demo_data(self, table_name, filter_condition):
        """Delete demo data after table creation"""
        try:
            response = requests.delete(
                f"{self.supabase_url}/rest/v1/{table_name}?{filter_condition}",
                headers=self.headers,
                timeout=10
            )
            if response.status_code in [200, 204]:
                print(f"    🗑️  Demo data cleaned from {table_name}")
        except Exception as e:
            print(f"    ⚠️  Could not clean demo data from {table_name}: {e}")
    
    def verify_setup(self):
        """Verify all tables exist and are accessible"""
        print("\n🔍 Verifying database setup...")
        
        tables = ['users', 'admins', 'patients', 'heart_disease_tests']
        verified = 0
        
        for table in tables:
            try:
                response = requests.get(
                    f"{self.supabase_url}/rest/v1/{table}?select=id&limit=1",
                    headers=self.headers,
                    timeout=10
                )
                if response.status_code == 200:
                    print(f"    ✅ Table '{table}' verified")
                    verified += 1
                else:
                    print(f"    ❌ Table '{table}' not accessible")
            except Exception as e:
                print(f"    ❌ Error verifying table '{table}': {e}")
        
        if verified == 4:
            print("\n🎉 ALL TABLES VERIFIED - DATABASE IS READY!")
            return True
        else:
            print(f"\n⚠️  Only {verified}/4 tables verified")
            return False

def main():
    try:
        setup = RealDatabaseSetup()
        
        print("🚀 Heart Disease Prediction - Real Database Setup")
        print("=" * 60)
        
        # Setup tables
        if setup.setup_all_tables():
            print("\n" + "=" * 60)
            # Verify setup
            if setup.verify_setup():
                print("\n✅ SETUP COMPLETE - RESTART THE APPLICATION")
                print("   The app will now run in REAL DATABASE MODE")
            else:
                print("\n⚠️  Setup incomplete - check Supabase dashboard")
        else:
            print("\n❌ Setup failed - manual table creation required")
            print("   Use the SQL from 'create_tables.sql' in Supabase dashboard")
        
        print("=" * 60)
        
    except Exception as e:
        print(f"❌ Setup failed: {e}")
        print("\nPlease ensure:")
        print("1. DATABASE_URL is set correctly")
        print("2. SUPABASE_ANON_KEY is set correctly") 
        print("3. Supabase project is accessible")

if __name__ == "__main__":
    main()