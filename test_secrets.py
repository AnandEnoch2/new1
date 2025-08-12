#!/usr/bin/env python3
import os
import sys

def test_environment_variables():
    """Test if required environment variables are available"""
    
    print("Testing environment variables...")
    print("-" * 40)
    
    # Check DATABASE_URL
    database_url = os.getenv('DATABASE_URL')
    if database_url:
        print(f"✅ DATABASE_URL found: {database_url[:30]}...")
    else:
        print("❌ DATABASE_URL not found")
    
    # Check SUPABASE_ANON_KEY
    supabase_key = os.getenv('SUPABASE_ANON_KEY')
    if supabase_key:
        print(f"✅ SUPABASE_ANON_KEY found: {supabase_key[:20]}...")
    else:
        print("❌ SUPABASE_ANON_KEY not found")
    
    print("-" * 40)
    
    if database_url and supabase_key:
        print("✅ All required secrets are available!")
        
        # Try to extract project ID
        if database_url.startswith('https://'):
            project_id = database_url.replace('https://', '').replace('.supabase.co', '')
            print(f"📍 Extracted project ID: {project_id}")
            return True
        else:
            print("❌ DATABASE_URL should start with https://")
            return False
    else:
        print("❌ Missing required secrets")
        return False

if __name__ == "__main__":
    success = test_environment_variables()
    sys.exit(0 if success else 1)