import os
import requests
import json
import bcrypt
from datetime import datetime

class SupabaseHTTPSManager:
    def __init__(self):
        self.supabase_url = None
        self.supabase_key = None
        self.project_id = None
        self.connected = False
        self.connect()
    
    def connect(self):
        """Connect to Supabase database via HTTPS API"""
        try:
            database_url = os.getenv('DATABASE_URL')
            if not database_url:
                raise Exception("DATABASE_URL environment variable not found")
            
            # Clean up the URL
            database_url = database_url.strip()
            
            # Handle HTTPS Supabase URLs
            if database_url.startswith('https://'):
                # Extract the project ID from the Supabase URL
                self.project_id = database_url.replace('https://', '').replace('.supabase.co', '')
                self.supabase_url = f"https://{self.project_id}.supabase.co"
                
                # Get the Supabase API key
                api_key = os.getenv('SUPABASE_ANON_KEY')
                if not api_key:
                    raise Exception("SUPABASE_ANON_KEY environment variable not found.")
                
                # For Supabase REST API
                self.supabase_key = api_key
                
                print(f"Connected to Supabase via HTTPS: {self.project_id}")
                self.connected = True
                
                # Test the connection
                self.test_connection()
                
                # Setup tables automatically
                self.setup_tables()
                
            else:
                raise Exception(f"Expected HTTPS Supabase URL, got: {database_url[:20]}...")
                
        except Exception as e:
            print(f"Database connection error: {e}")
            self.connected = False
    
    def test_connection(self):
        """Test the HTTPS connection to Supabase"""
        try:
            # Test with a simple REST API call
            headers = {
                'apikey': self.supabase_key,
                'Authorization': f'Bearer {self.supabase_key}',
                'Content-Type': 'application/json',
                'Prefer': 'return=minimal'
            }
            
            # Try to access a system table or make a simple query
            response = requests.get(
                f"{self.supabase_url}/rest/v1/",
                headers=headers,
                timeout=10
            )
            
            if response.status_code == 200:
                print("HTTPS connection to Supabase successful!")
                return True
            else:
                print(f"HTTPS connection failed: {response.status_code}")
                return False
                
        except Exception as e:
            print(f"HTTPS connection test failed: {e}")
            return False
    
    def create_table(self, table_name, columns):
        """Create a table via Supabase SQL API"""
        if not self.connected:
            return False
        
        try:
            headers = {
                'apikey': self.supabase_key,
                'Authorization': f'Bearer {self.supabase_key}',
                'Content-Type': 'application/json'
            }
            
            # For now, assume tables exist or will be created manually in Supabase dashboard
            print(f"Assuming table {table_name} exists in Supabase")
            return True
                
        except Exception as e:
            print(f"Error creating table {table_name}: {e}")
            return False
    
    def insert_data(self, table_name, data):
        """Insert data into a table via REST API"""
        if not self.connected:
            return False
        
        try:
            headers = {
                'apikey': self.supabase_key,
                'Authorization': f'Bearer {self.supabase_key}',
                'Content-Type': 'application/json',
                'Prefer': 'return=minimal'
            }
            
            response = requests.post(
                f"{self.supabase_url}/rest/v1/{table_name}",
                headers=headers,
                json=data,
                timeout=10
            )
            
            if response.status_code in [200, 201]:
                print(f"Data inserted into {table_name} successfully")
                return True
            else:
                print(f"Failed to insert data into {table_name}: {response.status_code}")
                print(f"Response: {response.text}")
                return False
                
        except Exception as e:
            print(f"Error inserting data into {table_name}: {e}")
            return False
    
    def select_data(self, table_name, filters=None):
        """Select data from a table via REST API"""
        if not self.connected:
            return []
        
        try:
            headers = {
                'apikey': self.supabase_key,
                'Authorization': f'Bearer {self.supabase_key}',
                'Content-Type': 'application/json'
            }
            
            url = f"{self.supabase_url}/rest/v1/{table_name}"
            if filters:
                url += f"?{filters}"
            
            response = requests.get(url, headers=headers, timeout=10)
            
            if response.status_code == 200:
                return response.json()
            else:
                print(f"Failed to select data from {table_name}: {response.status_code}")
                if response.status_code == 404:
                    print(f"Table {table_name} does not exist - create tables in Supabase dashboard")
                return []
                
        except Exception as e:
            print(f"Error selecting data from {table_name}: {e}")
            return []
    
    def setup_tables(self):
        """Setup all required tables"""
        if not self.connected:
            return False
        
        print("Checking if tables exist in Supabase...")
        
        # Check if tables exist by trying to query them
        tables = ['users', 'admins', 'patients', 'heart_disease_tests']
        tables_exist = 0
        
        for table in tables:
            if self.select_data(table, "limit=1") is not False:
                tables_exist += 1
                print(f"✓ Table '{table}' exists")
            else:
                print(f"✗ Table '{table}' does not exist")
        
        if tables_exist == len(tables):
            print("All tables exist! Database is ready.")
            self.create_default_admin()
            return True
        else:
            print(f"\nFound {tables_exist}/{len(tables)} tables.")
            print("=" * 60)
            print("🚀 REAL DATABASE MODE SETUP REQUIRED")
            print("=" * 60)
            print("\nTo enable real database mode:")
            print("1. Go to your Supabase dashboard")
            print("2. Open the SQL Editor")
            print("3. Copy and run the SQL from 'create_tables.sql' file")
            print("4. Restart the application")
            print("\nOr run: python setup_database.py")
            print("=" * 60)
            return False
    
    def execute_sql(self, sql):
        """Execute SQL command via Supabase SQL API"""
        if not self.connected:
            return False
        
        try:
            headers = {
                'apikey': self.supabase_key,
                'Authorization': f'Bearer {self.supabase_key}',
                'Content-Type': 'application/json'
            }
            
            # Use SQL endpoint
            response = requests.post(
                f"{self.supabase_url}/rest/v1/rpc/exec_sql",
                headers=headers,
                json={"sql": sql},
                timeout=10
            )
            
            if response.status_code in [200, 201]:
                print(f"SQL executed successfully")
                return True
            else:
                print(f"SQL execution failed: {response.status_code}")
                print(f"Response: {response.text}")
                return False
                
        except Exception as e:
            print(f"Error executing SQL: {e}")
            return False
    
    def create_default_admin(self):
        """Create a default admin user if none exists"""
        if not self.connected:
            return
        
        try:
            # Check if admin already exists
            existing_admin = self.select_data("admins", "username=eq.admin")
            if existing_admin:
                print("Default admin already exists")
                return
            
            # Create default admin with hashed password "admin123"
            import bcrypt
            password_hash = bcrypt.hashpw("admin123".encode('utf-8'), bcrypt.gensalt()).decode('utf-8')
            
            admin_data = {
                "username": "admin",
                "email": "admin@heartcare.com",
                "password_hash": password_hash,
                "full_name": "System Administrator"
            }
            
            if self.insert_data("admins", admin_data):
                print("Default admin created successfully")
            else:
                print("Failed to create default admin")
            
        except Exception as e:
            print(f"Error setting up admin: {e}")
    
    def verify_admin_credentials(self, username, password):
        """Verify admin login credentials"""
        if not self.connected:
            return False
        
        try:
            admins = self.select_data("admins", f"username=eq.{username}&is_active=eq.true")
            
            if admins and len(admins) > 0:
                admin = admins[0]
                stored_hash = admin.get('password_hash', '')
                
                if bcrypt.checkpw(password.encode('utf-8'), stored_hash.encode('utf-8')):
                    return admin
            
            return False
            
        except Exception as e:
            print(f"Error verifying admin credentials: {e}")
            return False
    
    def verify_user_credentials(self, username, password):
        """Verify regular user login credentials"""
        if not self.connected:
            return False
        
        try:
            users = self.select_data("users", f"username=eq.{username}&is_active=eq.true")
            
            if users and len(users) > 0:
                user = users[0]
                stored_hash = user.get('password_hash', '')
                
                if bcrypt.checkpw(password.encode('utf-8'), stored_hash.encode('utf-8')):
                    return user
            
            return False
            
        except Exception as e:
            print(f"Error verifying user credentials: {e}")
            return False
    
    def register_user(self, username, email, password, full_name):
        """Register a new user"""
        if not self.connected:
            return False
        
        try:
            # Check if username or email already exists
            existing_users = self.select_data("users", f"username=eq.{username}")
            if existing_users:
                return {'error': 'Username already exists'}
            
            existing_email = self.select_data("users", f"email=eq.{email}")
            if existing_email:
                return {'error': 'Email already exists'}
            
            # Hash password
            password_hash = bcrypt.hashpw(password.encode('utf-8'), bcrypt.gensalt()).decode('utf-8')
            
            # Insert new user
            user_data = {
                "username": username,
                "email": email,
                "password_hash": password_hash,
                "full_name": full_name
            }
            
            if self.insert_data("users", user_data):
                return {'success': True}
            else:
                return {'error': 'Failed to create user'}
                
        except Exception as e:
            print(f"Error registering user: {e}")
            return {'error': str(e)}
    
    def create_admin(self, username, email, password, full_name):
        """Create a new admin"""
        if not self.connected:
            return False, "Database not connected"
        
        try:
            # Check if username or email already exists
            existing_admins = self.select_data("admins", f"username=eq.{username}")
            if existing_admins:
                return False, 'Username already exists'
            
            existing_email = self.select_data("admins", f"email=eq.{email}")
            if existing_email:
                return False, 'Email already exists'
            
            # Hash password
            password_hash = bcrypt.hashpw(password.encode('utf-8'), bcrypt.gensalt()).decode('utf-8')
            
            # Insert new admin
            admin_data = {
                "username": username,
                "email": email,
                "password_hash": password_hash,
                "full_name": full_name
            }
            
            if self.insert_data("admins", admin_data):
                return True, 'Admin created successfully'
            else:
                return False, 'Failed to create admin'
                
        except Exception as e:
            print(f"Error creating admin: {e}")
            return False, str(e)
    
    def get_statistics(self):
        """Get dashboard statistics"""
        if not self.connected:
            return {
                'total_patients': 0,
                'total_tests': 0,
                'high_risk_tests': 0,
                'total_admins': 0,
                'low_risk_tests': 0
            }
        
        try:
            # Get counts from different tables
            patients = self.select_data("patients", "select=id") or []
            tests = self.select_data("heart_disease_tests", "select=id,risk_level") or []
            admins = self.select_data("admins", "select=id") or []
            
            high_risk = len([t for t in tests if t.get('risk_level') in ['High', 'Very High']])
            low_risk = len([t for t in tests if t.get('risk_level') in ['Low', 'Moderate']])
            
            return {
                'total_patients': len(patients),
                'total_tests': len(tests),
                'high_risk_tests': high_risk,
                'total_admins': len(admins),
                'low_risk_tests': low_risk
            }
            
        except Exception as e:
            print(f"Error getting statistics: {e}")
            return {
                'total_patients': 0,
                'total_tests': 0,
                'high_risk_tests': 0,
                'total_admins': 0,
                'low_risk_tests': 0
            }
    
    def get_all_tests(self, limit=None):
        """Get all tests with patient and admin info"""
        if not self.connected:
            return []
        
        try:
            query = "select=*,patients(*),admins(*)"
            if limit:
                query += f"&limit={limit}"
            query += "&order=created_at.desc"
            
            tests = self.select_data("heart_disease_tests", query)
            return tests or []
            
        except Exception as e:
            print(f"Error getting tests: {e}")
            return []
    
    def save_test_result(self, test_data):
        """Save heart disease test result to database"""
        if not self.connected:
            raise Exception("Database not connected")
        
        try:
            # Convert data types for database storage
            db_test_data = {
                'patient_id': test_data['patient_id'],
                'admin_id': test_data['admin_id'],
                'age': test_data['age'],
                'sex': 1 if test_data['sex'] == 'Male' else 0,
                'chest_pain_type': ['Typical Angina', 'Atypical Angina', 'Non-anginal Pain', 'Asymptomatic'].index(test_data['chest_pain_type']),
                'resting_bp': test_data['resting_bp'],
                'cholesterol': test_data['cholesterol'],
                'fasting_bs': 1 if test_data['fasting_bs'] == 'Yes' else 0,
                'resting_ecg': ['Normal', 'ST-T Wave Abnormality', 'Left Ventricular Hypertrophy'].index(test_data['resting_ecg']),
                'max_hr': test_data['max_hr'],
                'exercise_angina': 1 if test_data['exercise_angina'] == 'Yes' else 0,
                'oldpeak': test_data['oldpeak'],
                'st_slope': ['Upsloping', 'Flat', 'Downsloping'].index(test_data['st_slope']),
                'risk_probability': test_data['risk_probability'],
                'risk_level': test_data['risk_level'],
                'confidence': test_data['confidence'],
                'notes': f"Prediction: {test_data['prediction']}"
            }
            
            # Insert test result
            if self.insert_data("heart_disease_tests", db_test_data):
                # Get the last inserted test ID
                recent_tests = self.select_data("heart_disease_tests", "select=id&order=id.desc&limit=1")
                if recent_tests and len(recent_tests) > 0:
                    return recent_tests[0]['id']
                return True
            else:
                raise Exception("Failed to insert test data")
                
        except Exception as e:
            raise Exception(f"Error saving test result: {e}")