#!/usr/bin/env python3
"""
Automated Database Setup for Heart Disease Prediction System
This script attempts to create tables using direct SQL execution via curl
"""

import os
import subprocess
import sys

def run_sql_file():
    """Run the SQL file to create tables"""
    try:
        # Read the SQL file
        with open('create_tables.sql', 'r') as f:
            sql_content = f.read()
        
        # Get environment variables
        database_url = os.getenv('DATABASE_URL', '')
        api_key = os.getenv('SUPABASE_ANON_KEY', '')
        
        if not database_url or not api_key:
            print("❌ Missing DATABASE_URL or SUPABASE_ANON_KEY environment variables")
            return False
        
        # Extract project info
        project_id = database_url.replace('https://', '').replace('.supabase.co', '')
        supabase_url = f"https://{project_id}.supabase.co"
        
        print(f"🔧 Setting up database for project: {project_id}")
        print("📋 Creating all required tables...")
        
        # Create a temporary SQL file for execution
        temp_sql = 'temp_setup.sql'
        with open(temp_sql, 'w') as f:
            f.write(sql_content)
        
        # Try to execute SQL using psql if available
        try:
            # This would work if we had direct postgres access
            result = subprocess.run([
                'psql', database_url, '-f', temp_sql
            ], capture_output=True, text=True, timeout=30)
            
            if result.returncode == 0:
                print("✅ Tables created successfully!")
                return True
            else:
                print(f"❌ psql error: {result.stderr}")
        except (subprocess.TimeoutExpired, FileNotFoundError):
            print("⚠️  psql not available or connection failed")
        
        # Clean up
        if os.path.exists(temp_sql):
            os.remove(temp_sql)
        
        return False
        
    except Exception as e:
        print(f"❌ Error: {e}")
        return False

def check_tables():
    """Check if tables were created successfully"""
    try:
        import sys
        sys.path.append('.')
        from database_https import DatabaseHTTPS
        db = DatabaseHTTPS()
        db.connect()
        
        if db.connected:
            return db.setup_tables()
        return False
    except Exception as e:
        print(f"❌ Error checking tables: {e}")
        return False

def main():
    print("🚀 Heart Disease Prediction Database Setup")
    print("=" * 50)
    
    if run_sql_file():
        print("✅ Database setup completed!")
    else:
        print("\n📋 Manual Setup Required:")
        print("1. Go to your Supabase dashboard")
        print("2. Open SQL Editor")
        print("3. Copy and paste the SQL from 'create_tables.sql'")
        print("4. Execute the SQL")
        print("5. Restart the application")
    
    print("\n🔍 Checking current table status...")
    if check_tables():
        print("✅ All tables are ready! Database is in REAL MODE")
    else:
        print("⚠️  Tables not found - still in DEMO MODE")
    
    print("=" * 50)

if __name__ == "__main__":
    main()