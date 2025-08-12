import os
import requests
import json
import sqlalchemy as db
from sqlalchemy import create_engine, Column, Integer, String, Float, DateTime, Text, Boolean, ForeignKey
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import sessionmaker
from datetime import datetime
import bcrypt

Base = declarative_base()

class Admin(Base):
    __tablename__ = 'admins'
    
    id = Column(Integer, primary_key=True)
    username = Column(String(50), unique=True, nullable=False)
    email = Column(String(100), unique=True, nullable=False)
    password_hash = Column(String(255), nullable=False)
    full_name = Column(String(100), nullable=False)
    created_at = Column(DateTime, default=datetime.utcnow)
    is_active = Column(Boolean, default=True)

class User(Base):
    __tablename__ = 'users'
    
    id = Column(Integer, primary_key=True)
    username = Column(String(50), unique=True, nullable=False)
    email = Column(String(100), unique=True, nullable=False)
    password_hash = Column(String(255), nullable=False)
    full_name = Column(String(100), nullable=False)
    date_of_birth = Column(DateTime)
    gender = Column(String(10))
    phone = Column(String(20))
    created_at = Column(DateTime, default=datetime.utcnow)
    is_active = Column(Boolean, default=True)
    is_verified = Column(Boolean, default=False)

class Patient(Base):
    __tablename__ = 'patients'
    
    id = Column(Integer, primary_key=True)
    full_name = Column(String(100), nullable=False)
    email = Column(String(100))
    phone = Column(String(20))
    date_of_birth = Column(DateTime)
    gender = Column(String(10))
    address = Column(Text)
    emergency_contact = Column(String(100))
    emergency_phone = Column(String(20))
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

class HeartDiseaseTest(Base):
    __tablename__ = 'heart_disease_tests'
    
    id = Column(Integer, primary_key=True)
    patient_id = Column(Integer, ForeignKey('patients.id'), nullable=True)
    admin_id = Column(Integer, ForeignKey('admins.id'), nullable=True)
    user_id = Column(Integer, ForeignKey('users.id'), nullable=True)
    
    # Test parameters
    age = Column(Integer, nullable=False)
    sex = Column(String(10), nullable=False)
    chest_pain_type = Column(String(50), nullable=False)
    resting_bp = Column(Integer, nullable=False)
    cholesterol = Column(Integer, nullable=False)
    fasting_bs = Column(String(10), nullable=False)
    resting_ecg = Column(String(50), nullable=False)
    max_hr = Column(Integer, nullable=False)
    exercise_angina = Column(String(10), nullable=False)
    oldpeak = Column(Float, nullable=False)
    st_slope = Column(String(20), nullable=False)
    
    # Results
    prediction = Column(Integer, nullable=False)  # 0 or 1
    risk_probability = Column(Float, nullable=False)  # 0.0 to 1.0
    confidence = Column(Float, nullable=False)
    risk_level = Column(String(20), nullable=False)  # Low, Moderate, High, Very High
    
    # Metadata
    test_date = Column(DateTime, default=datetime.utcnow)
    notes = Column(Text)
    pdf_report_path = Column(String(255))

class DatabaseManager:
    def __init__(self):
        self.engine = None
        self.Session = None
        self.connect()
    
    def connect(self):
        """Connect to the database"""
        try:
            database_url = os.getenv('DATABASE_URL')
            if not database_url:
                raise Exception("DATABASE_URL environment variable not found")
            
            # Clean up the URL and fix common issues
            database_url = database_url.strip()
            
            # Handle Supabase HTTPS URLs - convert to proper PostgreSQL connection string
            if database_url.startswith('https://'):
                # Extract the project ID from the Supabase URL
                project_id = database_url.replace('https://', '').replace('.supabase.co', '')
                # Get the password from environment
                db_password = os.getenv('SUPABASE_DB_PASSWORD')
                if not db_password:
                    raise Exception("SUPABASE_DB_PASSWORD environment variable not found. Please provide your Supabase database password.")
                
                # Create the PostgreSQL connection string for Supabase
                database_url = f"postgresql://postgres:{db_password}@db.{project_id}.supabase.co:5432/postgres"
                print(f"Connected to Supabase database: {project_id}")
            
            # Fix the URL if it starts with postgres:// (needed for newer SQLAlchemy)
            if database_url.startswith('postgres://'):
                database_url = database_url.replace('postgres://', 'postgresql://', 1)
            
            # Validate URL format
            if not (database_url.startswith('postgresql://') or database_url.startswith('postgres://')):
                raise Exception(f"Invalid DATABASE_URL format. Expected postgresql:// or postgres://, got: {database_url[:20]}...")
            
            print(f"Connecting to database with URL: {database_url[:30]}...")
            
            # Try connection pooler port if direct connection fails
            if ':5432/' in database_url:
                pooler_url = database_url.replace(':5432/', ':6543/')
                print("Trying connection pooler on port 6543...")
                try:
                    self.engine = create_engine(pooler_url, echo=False, pool_timeout=10, pool_recycle=300)
                    self.Session = sessionmaker(bind=self.engine)
                    # Test pooler connection
                    with self.engine.connect() as conn:
                        conn.execute(db.text("SELECT 1"))
                    print("Connection pooler successful!")
                except Exception as pooler_error:
                    print(f"Connection pooler failed: {pooler_error}")
                    # Fall back to direct connection
                    self.engine = create_engine(database_url, echo=False, pool_timeout=10, pool_recycle=300)
                    self.Session = sessionmaker(bind=self.engine)
            else:
                self.engine = create_engine(database_url, echo=False, pool_timeout=10, pool_recycle=300)
                self.Session = sessionmaker(bind=self.engine)
            
            # Test the connection
            with self.engine.connect() as conn:
                conn.execute(db.text("SELECT 1"))
            
            print("Database connection successful!")
            
            # Create tables if they don't exist
            Base.metadata.create_all(self.engine)
            
            # Create default admin if no admins exist
            self.create_default_admin()
            
        except Exception as e:
            print(f"Database connection error: {e}")
            # Don't raise the exception - continue without database
            self.engine = None
            self.Session = None
            print("Continuing without database - some features will be limited")
    
    def create_default_admin(self):
        """Create a default admin user if none exists"""
        if not self.Session:
            return
        session = self.Session()
        try:
            admin_count = session.query(Admin).count()
            if admin_count == 0:
                # Hash the default password
                password = "admin123"
                password_hash = bcrypt.hashpw(password.encode('utf-8'), bcrypt.gensalt()).decode('utf-8')
                
                default_admin = Admin(
                    username="admin",
                    email="admin@heartcare.com",
                    password_hash=password_hash,
                    full_name="System Administrator"
                )
                session.add(default_admin)
                session.commit()
                print("Default admin created: username=admin, password=admin123")
        except Exception as e:
            session.rollback()
            print(f"Error creating default admin: {e}")
        finally:
            session.close()
    
    def authenticate_admin(self, username, password):
        """Authenticate admin login credentials"""
        if not self.Session:
            return None
        session = self.Session()
        try:
            admin = session.query(Admin).filter_by(username=username, is_active=True).first()
            if admin and bcrypt.checkpw(password.encode('utf-8'), admin.password_hash.encode('utf-8')):
                return {
                    'id': admin.id,
                    'username': admin.username,
                    'email': admin.email,
                    'full_name': admin.full_name
                }
            return None
        finally:
            session.close()
    
    def create_user(self, user_data):
        """Create a new user account"""
        if not self.Session:
            return False, "Database not connected"
        session = self.Session()
        try:
            # Check if username or email already exists
            existing = session.query(User).filter(
                (User.username == user_data['username']) | (User.email == user_data['email'])
            ).first()
            
            if existing:
                return False, "Username or email already exists"
            
            password_hash = bcrypt.hashpw(user_data['password'].encode('utf-8'), bcrypt.gensalt()).decode('utf-8')
            
            new_user = User(
                username=user_data['username'],
                email=user_data['email'],
                password_hash=password_hash,
                full_name=user_data['full_name'],
                date_of_birth=user_data.get('date_of_birth'),
                gender=user_data.get('gender'),
                phone=user_data.get('phone')
            )
            
            session.add(new_user)
            session.commit()
            return True, "User registered successfully"
            
        except Exception as e:
            session.rollback()
            return False, f"Error creating user: {e}"
        finally:
            session.close()
    
    def authenticate_user(self, username, password):
        """Authenticate regular user"""
        if not self.Session or not self.engine:
            return None
        
        session = None
        try:
            # Test if connection is still alive before using it
            with self.engine.connect() as conn:
                conn.execute(db.text("SELECT 1"))
            
            session = self.Session()
            # Find user by username
            user = session.query(User).filter_by(username=username, is_active=True).first()
            if not user:
                return None
            
            # Verify password
            if bcrypt.checkpw(password.encode('utf-8'), user.password_hash.encode('utf-8')):
                return {
                    'id': user.id,
                    'username': user.username,
                    'email': user.email,
                    'full_name': user.full_name,
                    'gender': user.gender,
                    'phone': user.phone
                }
            else:
                return None
                
        except Exception as e:
            print(f"User authentication error: {e}")
            # If we have a database connection error, mark the connection as unavailable
            if "SSL connection" in str(e) or "connection" in str(e).lower():
                print("Database connection lost - marking as unavailable")
                self.engine = None
                self.Session = None
            return None
        finally:
            if session:
                try:
                    session.close()
                except Exception:
                    pass
    
    def create_admin(self, username, email, password, full_name):
        """Create a new admin user"""
        if not self.Session:
            return False, "Database not connected"
        session = self.Session()
        try:
            # Check if username or email already exists
            existing = session.query(Admin).filter(
                (Admin.username == username) | (Admin.email == email)
            ).first()
            
            if existing:
                return False, "Username or email already exists"
            
            password_hash = bcrypt.hashpw(password.encode('utf-8'), bcrypt.gensalt()).decode('utf-8')
            
            new_admin = Admin(
                username=username,
                email=email,
                password_hash=password_hash,
                full_name=full_name
            )
            
            session.add(new_admin)
            session.commit()
            return True, "Admin created successfully"
            
        except Exception as e:
            session.rollback()
            return False, f"Error creating admin: {e}"
        finally:
            session.close()
    
    def create_patient(self, patient_data):
        """Create a new patient record"""
        if not self.Session:
            raise Exception("Database not connected")
        session = self.Session()
        try:
            patient = Patient(**patient_data)
            session.add(patient)
            session.commit()
            return patient.id
        except Exception as e:
            session.rollback()
            raise e
        finally:
            session.close()
    
    def get_patient_by_id(self, patient_id):
        """Get patient by ID"""
        if not self.Session:
            return None
        session = self.Session()
        try:
            return session.query(Patient).filter_by(id=patient_id).first()
        finally:
            session.close()
    
    def get_all_patients(self):
        """Get all patients"""
        if not self.Session:
            return []
        session = self.Session()
        try:
            return session.query(Patient).order_by(Patient.created_at.desc()).all()
        finally:
            session.close()
    
    def update_patient(self, patient_id, patient_data):
        """Update an existing patient record"""
        if not self.Session:
            raise Exception("Database not connected")
        session = self.Session()
        try:
            patient = session.query(Patient).filter_by(id=patient_id).first()
            if not patient:
                raise Exception("Patient not found")
            
            # Update patient fields
            for key, value in patient_data.items():
                if hasattr(patient, key):
                    setattr(patient, key, value)
            
            patient.updated_at = datetime.utcnow()
            session.commit()
            return patient.id
        except Exception as e:
            session.rollback()
            raise e
        finally:
            session.close()
    
    def delete_patient(self, patient_id):
        """Delete a patient record"""
        if not self.Session:
            raise Exception("Database not connected")
        session = self.Session()
        try:
            patient = session.query(Patient).filter_by(id=patient_id).first()
            if not patient:
                raise Exception("Patient not found")
            
            # Check if patient has any associated tests
            tests = session.query(HeartDiseaseTest).filter_by(patient_id=patient_id).count()
            if tests > 0:
                raise Exception(f"Cannot delete patient. Patient has {tests} associated test(s). Please delete tests first.")
            
            session.delete(patient)
            session.commit()
            return True
        except Exception as e:
            session.rollback()
            raise e
        finally:
            session.close()
    
    def search_patients(self, search_term):
        """Search patients by name, email, or phone"""
        if not self.Session:
            return []
        session = self.Session()
        try:
            return session.query(Patient).filter(
                (Patient.full_name.ilike(f'%{search_term}%')) |
                (Patient.email.ilike(f'%{search_term}%')) |
                (Patient.phone.ilike(f'%{search_term}%'))
            ).all()
        finally:
            session.close()
    
    def save_test_result(self, test_data):
        """Save heart disease test result"""
        if not self.Session:
            raise Exception("Database not connected")
        session = self.Session()
        try:
            test = HeartDiseaseTest(**test_data)
            session.add(test)
            session.commit()
            return test.id
        except Exception as e:
            session.rollback()
            raise e
        finally:
            session.close()
    
    def get_patient_tests(self, patient_id):
        """Get all tests for a patient"""
        if not self.Session:
            return []
        session = self.Session()
        try:
            return session.query(HeartDiseaseTest).filter_by(patient_id=patient_id).order_by(HeartDiseaseTest.test_date.desc()).all()
        finally:
            session.close()
    
    def get_user_tests(self, user_id):
        """Get all tests for a user"""
        if not self.Session:
            return []
        session = self.Session()
        try:
            return session.query(HeartDiseaseTest).filter_by(user_id=user_id).order_by(HeartDiseaseTest.test_date.desc()).all()
        finally:
            session.close()
    
    def get_all_tests(self, limit=100):
        """Get all tests with patient/user and admin info"""
        if not self.Session:
            return []
        session = self.Session()
        try:
            # Get tests from patients (admin-created) and users (self-service)
            patient_tests = session.query(HeartDiseaseTest, Patient, Admin, User).outerjoin(
                Patient, HeartDiseaseTest.patient_id == Patient.id
            ).outerjoin(
                Admin, HeartDiseaseTest.admin_id == Admin.id
            ).outerjoin(
                User, HeartDiseaseTest.user_id == User.id
            ).filter(HeartDiseaseTest.patient_id.isnot(None) | HeartDiseaseTest.user_id.isnot(None)).order_by(HeartDiseaseTest.test_date.desc()).limit(limit).all()
            return patient_tests
        finally:
            session.close()
    
    def get_all_user_tests(self, limit=100):
        """Get all user tests"""
        if not self.Session:
            return []
        session = self.Session()
        try:
            return session.query(HeartDiseaseTest, User).join(
                User, HeartDiseaseTest.user_id == User.id
            ).order_by(HeartDiseaseTest.test_date.desc()).limit(limit).all()
        finally:
            session.close()
    
    def get_statistics(self):
        """Get dashboard statistics"""
        if not self.Session:
            return {'total_patients': 0, 'total_tests': 0, 'high_risk_tests': 0, 'total_admins': 0, 'low_risk_tests': 0, 'total_users': 0, 'user_tests': 0}
        session = self.Session()
        try:
            total_patients = session.query(Patient).count()
            total_tests = session.query(HeartDiseaseTest).count()
            high_risk_tests = session.query(HeartDiseaseTest).filter(HeartDiseaseTest.prediction == 1).count()
            total_admins = session.query(Admin).filter_by(is_active=True).count()
            total_users = session.query(User).filter_by(is_active=True).count()
            user_tests = session.query(HeartDiseaseTest).filter(HeartDiseaseTest.user_id.isnot(None)).count()
            
            return {
                'total_patients': total_patients,
                'total_tests': total_tests,
                'high_risk_tests': high_risk_tests,
                'total_admins': total_admins,
                'low_risk_tests': total_tests - high_risk_tests,
                'total_users': total_users,
                'user_tests': user_tests
            }
        finally:
            session.close()
    
    def register_user(self, username, email, password, full_name):
        """Register a new user"""
        if not self.Session:
            return {'success': False, 'error': 'Database not connected'}
        
        session = self.Session()
        try:
            # Check if username already exists
            existing_user = session.query(Admin).filter_by(username=username).first()
            if existing_user:
                return {'success': False, 'error': 'Username already exists'}
            
            # Check if email already exists
            existing_email = session.query(Admin).filter_by(email=email).first()
            if existing_email:
                return {'success': False, 'error': 'Email already exists'}
            
            # Hash password
            import bcrypt
            password_hash = bcrypt.hashpw(password.encode('utf-8'), bcrypt.gensalt()).decode('utf-8')
            
            # Create new user as admin (since we only have admin table in current schema)
            new_user = Admin(
                username=username,
                email=email,
                password_hash=password_hash,
                full_name=full_name,
                is_active=True
            )
            
            session.add(new_user)
            session.commit()
            
            return {'success': True, 'message': 'Registration successful'}
            
        except Exception as e:
            session.rollback()
            return {'success': False, 'error': str(e)}
        finally:
            session.close()
    
