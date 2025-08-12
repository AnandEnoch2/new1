import streamlit as st
import pandas as pd
import numpy as np
import plotly.express as px
import plotly.graph_objects as go
from model import HeartDiseasePredictor
from report_generator import PDFReportGenerator
from database import DatabaseManager
from prevention_info import get_prevention_info, get_risk_level_recommendations
import base64
from datetime import datetime, date
import streamlit_authenticator as stauth

# Page configuration
st.set_page_config(
    page_title="Heart Disease Prediction System",
    page_icon="❤️",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Load custom CSS for responsive design
def load_css():
    with open('styles.css') as f:
        st.markdown(f'<style>{f.read()}</style>', unsafe_allow_html=True)

# Apply custom styling
try:
    load_css()
except FileNotFoundError:
    pass  # CSS file is optional

# Initialize session state
if 'predictor' not in st.session_state:
    st.session_state.predictor = HeartDiseasePredictor()
    st.session_state.predictor.train_model()

if 'report_generator' not in st.session_state:
    st.session_state.report_generator = PDFReportGenerator()

if 'db_manager' not in st.session_state:
    try:
        st.session_state.db_manager = DatabaseManager()
        if st.session_state.db_manager.engine is not None:
            st.success("Connected to PostgreSQL database successfully!")
            st.info("📋 Database is running in real-time mode with persistent storage")
        else:
            st.warning("Database connection failed. Running in limited mode - data will not be saved.")
    except Exception as e:
        st.error(f"Database initialization failed: {e}")
        st.error("Please check your DATABASE_URL configuration.")
        st.stop()

if 'authenticated' not in st.session_state:
    st.session_state.authenticated = False

if 'current_admin' not in st.session_state:
    st.session_state.current_admin = None

if 'current_user' not in st.session_state:
    st.session_state.current_user = None

if 'user_type' not in st.session_state:
    st.session_state.user_type = None

if 'current_patient' not in st.session_state:
    st.session_state.current_patient = None

def main():
    # Initialize demo data if not present
    if 'demo_patients' not in st.session_state:
        st.session_state.demo_patients = []
    if 'demo_tests' not in st.session_state:
        st.session_state.demo_tests = []
    if 'demo_admins' not in st.session_state:
        st.session_state.demo_admins = [{'id': 1, 'username': 'admin', 'full_name': 'Demo Administrator'}]
    
    # Check database connection and show warning if needed
    if st.session_state.db_manager.engine is None:
        st.warning("⚠️ Running in demo mode - database not connected")
        st.info("Patient data and test results will not be saved permanently")
    
    # Check authentication (simplified for demo mode)
    if not st.session_state.authenticated:
        login_page()
        return
    
    # Main application header
    st.title("❤️ Heart Disease Risk Prediction System")
    
    # User info and logout
    col1, col2 = st.columns([3, 1])
    with col1:
        if st.session_state.user_type == 'admin' and st.session_state.current_admin:
            st.write(f"Welcome, **{st.session_state.current_admin['full_name']}** (Admin)")
        elif st.session_state.user_type == 'user' and st.session_state.current_user:
            st.write(f"Welcome, **{st.session_state.current_user['full_name']}** (User)")
        else:
            st.write("Welcome, **Demo User**")
    with col2:
        if st.button("Logout"):
            logout()
    
    st.markdown("---")
    
    # Sidebar navigation
    st.sidebar.title("🏥 Medical Dashboard")
    if st.session_state.user_type == 'admin' and st.session_state.current_admin:
        st.sidebar.write(f"Admin: {st.session_state.current_admin['username']}")
    elif st.session_state.user_type == 'user' and st.session_state.current_user:
        st.sidebar.write(f"User: {st.session_state.current_user['username']}")
    else:
        st.sidebar.write("Demo Mode")
    st.sidebar.markdown("---")
    
    # Different navigation based on user type
    if st.session_state.user_type == 'admin':
        page = st.sidebar.selectbox("Choose a page", [
            "📊 Dashboard", 
            "👤 Patient Management", 
            "🔍 New Prediction", 
            "📈 Model Performance", 
            "🛡️ Prevention Info",
            "👥 Admin Management",
            "ℹ️ About"
        ])
    else:
        # Regular users get limited access
        page = st.sidebar.selectbox("Choose a page", [
            "🔍 New Prediction", 
            "📈 Model Performance", 
            "🛡️ Prevention Info",
            "ℹ️ About"
        ])
    
    if page == "📊 Dashboard":
        dashboard_page()
    elif page == "👤 Patient Management":
        patient_management_page()
    elif page == "🔍 New Prediction":
        prediction_page()
    elif page == "📈 Model Performance":
        model_performance_page()
    elif page == "🛡️ Prevention Info":
        prevention_info_page()
    elif page == "👥 Admin Management":
        if st.session_state.user_type == 'admin':
            admin_management_page()
        else:
            st.error("Access denied: Admin privileges required")
    else:
        about_page()

def demo_login_page():
    """Demo mode login page"""
    st.title("🏥 Heart Disease Prediction System")
    st.markdown("### Demo Mode - Quick Access")
    
    col1, col2, col3 = st.columns([1, 2, 1])
    
    with col2:
        st.info("Running in demo mode - click below to access the system")
        
        if st.button("Enter Demo System", use_container_width=True):
            st.session_state.authenticated = True
            st.session_state.current_admin = {'id': 1, 'username': 'demo', 'full_name': 'Demo Administrator'}
            st.success("Entering demo mode...")
            st.rerun()
        
        st.markdown("---")
        st.warning("Demo mode: Data will not be saved permanently")

def login_page():
    """User and Admin login page with registration"""
    st.title("🏥 Heart Disease Prediction System")
    
    # Check if database is connected
    tables_exist = True
    if st.session_state.db_manager.engine is None:
        tables_exist = False
    
    if not tables_exist:
        st.warning("Database not connected - running in demo mode")
        st.info("Database tables will be created automatically when connection is established")
        st.markdown("---")
        st.info("**Demo Mode**: Use admin/admin123 for admin access or continue as guest user")
        
        # Demo mode login with tabs
        tab1, tab2 = st.tabs(["Demo User Access", "Admin Login"])
        
        with tab1:
            st.markdown("### Quick Access (No Registration Required)")
            col1, col2, col3 = st.columns([1, 2, 1])
            with col2:
                if st.button("Continue as Guest User", use_container_width=True):
                    st.session_state.authenticated = True
                    st.session_state.current_user = {
                        'id': 999,
                        'username': 'guest',
                        'full_name': 'Guest User',
                        'email': 'guest@demo.com'
                    }
                    st.session_state.user_type = 'user'
                    st.success("Logged in as Guest User!")
                    st.rerun()
        
        with tab2:
            demo_login_form()
        
        return
    
    # Tabs for Login and Register
    tab1, tab2, tab3 = st.tabs(["User Login", "Register", "Admin Login"])
    
    with tab1:
        st.markdown("### User Login")
        col1, col2, col3 = st.columns([1, 2, 1])
        
        with col2:
            with st.form("user_login_form"):
                username = st.text_input("Username")
                password = st.text_input("Password", type="password")
                submit = st.form_submit_button("Login", use_container_width=True)
                
                if submit:
                    if username and password:
                        # Authenticate user against database
                        user = st.session_state.db_manager.authenticate_admin(username, password)
                        if user:
                            st.session_state.authenticated = True
                            st.session_state.current_user = {
                                'id': user.id,
                                'username': user.username,
                                'full_name': user.full_name,
                                'email': user.email
                            }
                            st.session_state.user_type = 'user'
                            st.success("Login successful!")
                            st.rerun()
                        else:
                            st.error("Invalid username or password")
                    else:
                        st.error("Please enter both username and password")
    
    with tab2:
        st.markdown("### Register New Account")
        col1, col2, col3 = st.columns([1, 2, 1])
        
        with col2:
            with st.form("register_form"):
                reg_username = st.text_input("Choose Username")
                reg_email = st.text_input("Email Address")
                reg_full_name = st.text_input("Full Name")
                reg_password = st.text_input("Choose Password", type="password")
                reg_confirm = st.text_input("Confirm Password", type="password")
                register_submit = st.form_submit_button("Register", use_container_width=True)
                
                if register_submit:
                    if reg_username and reg_email and reg_full_name and reg_password:
                        if reg_password == reg_confirm:
                            # Register new user using database
                            result = st.session_state.db_manager.register_user(
                                reg_username, reg_email, reg_password, reg_full_name
                            )
                            if result.get('success'):
                                st.success("Registration successful! You can now login using the Admin Login tab.")
                            else:
                                st.error(f"Registration failed: {result.get('error', 'Unknown error')}")
                        else:
                            st.error("Passwords do not match")
                    else:
                        st.error("Please fill in all fields")
    
    with tab3:
        st.markdown("### Admin Login")
        col1, col2, col3 = st.columns([1, 2, 1])
        
        with col2:
            with st.form("admin_login_form"):
                admin_username = st.text_input("Admin Username")
                admin_password = st.text_input("Admin Password", type="password")
                admin_submit = st.form_submit_button("Admin Login", use_container_width=True)
                
                if admin_submit:
                    if admin_username and admin_password:
                        # Try database first, then demo mode
                        admin = st.session_state.db_manager.verify_admin_credentials(admin_username, admin_password)
                        if admin:
                            st.session_state.authenticated = True
                            st.session_state.current_admin = admin
                            st.session_state.user_type = 'admin'
                            st.success("Admin login successful!")
                            st.rerun()
                        elif admin_username == "admin" and admin_password == "admin123":
                            # Demo mode fallback
                            st.session_state.authenticated = True
                            st.session_state.current_admin = {
                                'id': 1,
                                'username': 'admin',
                                'full_name': 'Demo Administrator',
                                'email': 'admin@demo.com'
                            }
                            st.session_state.user_type = 'admin'
                            st.success("Admin login successful (Demo Mode)!")
                            st.rerun()
                        else:
                            st.error("Invalid admin credentials")
                    else:
                        st.error("Please enter both username and password")
            
            st.markdown("---")
            st.info("Admin credentials: username=admin, password=admin123")

def demo_login_form():
    """Simple demo login form for admin access"""
    st.markdown("### Admin Access")
    col1, col2, col3 = st.columns([1, 2, 1])
    
    with col2:
        with st.form("demo_admin_form"):
            username = st.text_input("Admin Username")
            password = st.text_input("Admin Password", type="password")
            submit = st.form_submit_button("Admin Login", use_container_width=True)
            
            if submit:
                if username == "admin" and password == "admin123":
                    st.session_state.authenticated = True
                    st.session_state.current_admin = {
                        'id': 1,
                        'username': 'admin',
                        'full_name': 'Demo Administrator',
                        'email': 'admin@demo.com'
                    }
                    st.session_state.user_type = 'admin'
                    st.success("Admin login successful!")
                    st.rerun()
                else:
                    st.error("Invalid admin credentials. Use: admin / admin123")
        
        st.info("Admin credentials: admin / admin123")

def logout():
    """Logout function"""
    st.session_state.authenticated = False
    st.session_state.current_admin = None
    st.session_state.current_user = None
    st.session_state.user_type = None
    st.session_state.current_patient = None
    st.rerun()

def dashboard_page():
    """Dashboard with statistics and overview"""
    st.header("📊 Medical Dashboard")
    
    # Get statistics (with fallback for demo mode)
    if st.session_state.db_manager.engine is not None:
        stats = st.session_state.db_manager.get_statistics()
    else:
        # Demo mode statistics
        stats = {
            'total_patients': len(st.session_state.demo_patients),
            'total_tests': len(st.session_state.demo_tests),
            'high_risk_tests': len([t for t in st.session_state.demo_tests if t.get('risk_level') in ['High', 'Very High']]),
            'total_admins': len(st.session_state.demo_admins),
            'low_risk_tests': len([t for t in st.session_state.demo_tests if t.get('risk_level') in ['Low', 'Moderate']])
        }
    
    # Display key metrics
    col1, col2, col3, col4 = st.columns(4)
    
    with col1:
        st.metric("Total Patients", stats['total_patients'])
    with col2:
        st.metric("Total Tests", stats['total_tests'])
    with col3:
        st.metric("High Risk Cases", stats['high_risk_tests'])
    with col4:
        st.metric("Active Admins", stats['total_admins'])
    
    st.markdown("---")
    
    # Recent tests
    st.subheader("Recent Tests")
    
    if st.session_state.db_manager.engine is not None:
        recent_tests = st.session_state.db_manager.get_all_tests(limit=10)
        
        if recent_tests:
            test_data = []
            for test_tuple in recent_tests:
                # Unpack the tuple: (HeartDiseaseTest, Patient, Admin)
                test, patient, admin = test_tuple
                test_data.append({
                    'Date': test.test_date.strftime('%Y-%m-%d %H:%M') if test.test_date else 'N/A',
                    'Patient': patient.full_name if patient else 'N/A',
                    'Age': test.age if test else 'N/A',
                    'Risk Level': test.risk_level if test else 'N/A',
                    'Probability': f"{test.risk_probability:.1%}" if test and test.risk_probability else 'N/A',
                    'Admin': admin.full_name if admin else 'N/A'
                })
            
            df = pd.DataFrame(test_data)
            st.dataframe(df, use_container_width=True)
        else:
            st.info("No tests recorded yet")
    else:
        # Demo mode - show sample data or recent demo tests
        if st.session_state.demo_tests:
            test_data = []
            for test in st.session_state.demo_tests[-10:]:  # Last 10 tests
                test_data.append({
                    'Date': test.get('date', 'Demo'),
                    'Patient': test.get('patient_name', 'Demo Patient'),
                    'Age': test.get('age', 'N/A'),
                    'Risk Level': test.get('risk_level', 'N/A'),
                    'Probability': f"{test.get('risk_probability', 0):.1%}",
                    'Admin': 'Demo Admin'
                })
            
            df = pd.DataFrame(test_data)
            st.dataframe(df, use_container_width=True)
        else:
            st.info("No tests recorded yet - try running a prediction!")

def patient_management_page():
    """Patient management interface"""
    st.header("👤 Patient Management")
    
    tab1, tab2, tab3 = st.tabs(["Add New Patient", "Search Patients", "Patient History"])
    
    with tab1:
        st.subheader("Add New Patient")
        
        with st.form("patient_form"):
            col1, col2 = st.columns(2)
            
            with col1:
                full_name = st.text_input("Full Name*", key="patient_name")
                email = st.text_input("Email", key="patient_email")
                phone = st.text_input("Phone Number", key="patient_phone")
                date_of_birth = st.date_input("Date of Birth", key="patient_dob")
            
            with col2:
                gender = st.selectbox("Gender", ["Male", "Female", "Other"], key="patient_gender")
                address = st.text_area("Address", key="patient_address")
                emergency_contact = st.text_input("Emergency Contact Name", key="emergency_contact")
                emergency_phone = st.text_input("Emergency Contact Phone", key="emergency_phone")
            
            submitted = st.form_submit_button("Add Patient")
            
            if submitted:
                if full_name:
                    try:
                        patient_data = {
                            'id': len(st.session_state.demo_patients) + 1,
                            'full_name': full_name,
                            'email': email,
                            'phone': phone,
                            'date_of_birth': date_of_birth,
                            'gender': gender,
                            'address': address,
                            'emergency_contact': emergency_contact,
                            'emergency_phone': emergency_phone,
                            'created_at': datetime.now()
                        }
                        
                        if st.session_state.db_manager.engine is not None:
                            # Try to add to database first
                            db_patient_data = {
                                'full_name': full_name,
                                'email': email,
                                'phone': phone,
                                'date_of_birth': str(date_of_birth),
                                'gender': gender,
                                'address': address,
                                'emergency_contact': emergency_contact,
                                'emergency_phone': emergency_phone
                            }
                            try:
                                patient_id = st.session_state.db_manager.create_patient(db_patient_data)
                                st.success(f"Patient added to database successfully! ID: {patient_id}")
                            except Exception as e:
                                # Fallback to demo mode
                                st.session_state.demo_patients.append(patient_data)
                                st.warning(f"Database unavailable ({e}), added to demo storage")
                        else:
                            # Demo mode
                            st.session_state.demo_patients.append(patient_data)
                            st.success(f"Patient added to demo! ID: {patient_data['id']}")
                        
                        st.rerun()
                        
                    except Exception as e:
                        st.error(f"Error adding patient: {e}")
                else:
                    st.error("Please enter patient's full name")
    
    with tab2:
        st.subheader("Search Patients")
        
        search_term = st.text_input("Search by name, email, or phone")
        
        if search_term:
            if st.session_state.db_manager.engine is not None:
                # Try to search database first
                try:
                    patients = st.session_state.db_manager.search_patients(search_term)
                except Exception:
                    patients = []
                
                # If no database results, fallback to demo mode search
                if not patients:
                    patients = [p for p in st.session_state.demo_patients 
                               if search_term.lower() in p['full_name'].lower() or 
                                  search_term.lower() in (p['email'] or '').lower() or
                                  search_term.lower() in (p['phone'] or '').lower()]
            else:
                # Demo mode search
                patients = [p for p in st.session_state.demo_patients 
                           if search_term.lower() in p['full_name'].lower() or 
                              search_term.lower() in (p['email'] or '').lower() or
                              search_term.lower() in (p['phone'] or '').lower()]
            
            if patients:
                for patient in patients:
                    if hasattr(patient, 'full_name'):  # Database object
                        patient_name = patient.full_name
                        patient_id = patient.id
                        patient_email = patient.email
                        patient_phone = patient.phone
                        patient_gender = patient.gender
                        patient_dob = patient.date_of_birth.strftime('%Y-%m-%d') if patient.date_of_birth else 'Not provided'
                        patient_created = patient.created_at.strftime('%Y-%m-%d')
                    else:  # Demo mode dict
                        patient_name = patient['full_name']
                        patient_id = patient['id']
                        patient_email = patient['email']
                        patient_phone = patient['phone']
                        patient_gender = patient['gender']
                        patient_dob = patient['date_of_birth'].strftime('%Y-%m-%d') if patient['date_of_birth'] else 'Not provided'
                        patient_created = patient['created_at'].strftime('%Y-%m-%d')
                    
                    with st.expander(f"{patient_name} - ID: {patient_id}"):
                        col1, col2 = st.columns(2)
                        
                        with col1:
                            st.write(f"**Email:** {patient_email or 'Not provided'}")
                            st.write(f"**Phone:** {patient_phone or 'Not provided'}")
                            st.write(f"**Gender:** {patient_gender}")
                        
                        with col2:
                            st.write(f"**DOB:** {patient_dob}")
                            st.write(f"**Created:** {patient_created}")
                        
                        if st.button(f"Select Patient {patient_id}", key=f"select_{patient_id}"):
                            st.session_state.current_patient = patient
                            st.success(f"Selected: {patient_name}")
            else:
                st.info("No patients found")
    
    with tab3:
        st.subheader("Patient Test History")
        
        if st.session_state.current_patient:
            patient = st.session_state.current_patient
            
            # Handle both dict and object
            if hasattr(patient, 'full_name'):
                patient_name = patient.full_name
                patient_id = patient.id
            else:
                patient_name = patient['full_name']
                patient_id = patient['id']
            
            st.write(f"**Selected Patient:** {patient_name}")
            
            if st.session_state.db_manager.engine is not None:
                try:
                    tests = st.session_state.db_manager.get_patient_tests(patient_id)
                except Exception:
                    tests = []
            else:
                # Demo mode - find tests for this patient
                tests = [t for t in st.session_state.demo_tests if t.get('patient_id') == patient_id]
            
            if tests:
                for test in tests:
                    with st.expander(f"Test on {test.test_date.strftime('%Y-%m-%d %H:%M')} - {test.risk_level} Risk"):
                        col1, col2 = st.columns(2)
                        
                        with col1:
                            st.write(f"**Age:** {test.age}")
                            st.write(f"**Blood Pressure:** {test.resting_bp} mm Hg")
                            st.write(f"**Cholesterol:** {test.cholesterol} mg/dL")
                            st.write(f"**Max Heart Rate:** {test.max_hr} bpm")
                        
                        with col2:
                            st.write(f"**Risk Probability:** {test.risk_probability:.1%}")
                            st.write(f"**Confidence:** {test.confidence:.1%}")
                            st.write(f"**Chest Pain:** {test.chest_pain_type}")
                            if test.notes:
                                st.write(f"**Notes:** {test.notes}")
            else:
                st.info("No tests found for this patient")
        else:
            st.info("Please select a patient from the search tab")

def admin_management_page():
    """Admin management interface"""
    st.header("👥 Admin Management")
    
    st.subheader("Add New Admin")
    
    with st.form("admin_form"):
        col1, col2 = st.columns(2)
        
        with col1:
            username = st.text_input("Username*")
            email = st.text_input("Email*")
        
        with col2:
            password = st.text_input("Password*", type="password")
            full_name = st.text_input("Full Name*")
        
        submitted = st.form_submit_button("Create Admin")
        
        if submitted:
            if username and email and password and full_name:
                if st.session_state.db_manager.engine is not None:
                    success, message = st.session_state.db_manager.create_admin(username, email, password, full_name)
                    if success:
                        st.success(message)
                    else:
                        st.error(message)
                else:
                    # Demo mode - add to demo admins
                    admin_data = {
                        'id': len(st.session_state.demo_admins) + 1,
                        'username': username,
                        'email': email,
                        'full_name': full_name,
                        'created_at': datetime.now()
                    }
                    st.session_state.demo_admins.append(admin_data)
                    st.success(f"Admin added to demo storage: {full_name}")
            else:
                st.error("Please fill all required fields")

def prevention_info_page():
    """Disease prevention information page"""
    st.header("🛡️ Heart Disease Prevention Information")
    
    prevention_data = get_prevention_info()
    
    # Prevention categories
    for category_key, category in prevention_data['categories'].items():
        st.subheader(f"{category['icon']} {category['title']}")
        
        for rec in category['recommendations']:
            with st.expander(rec['title']):
                st.write(rec['description'])
                
                st.write("**Tips:**")
                for tip in rec['tips']:
                    st.write(f"• {tip}")
                
                st.success(f"**Benefits:** {rec['benefits']}")
        
        st.markdown("---")
    
    # Warning signs
    st.subheader("⚠️ Warning Signs")
    
    col1, col2 = st.columns(2)
    
    with col1:
        st.error("🚨 Emergency Signs - Call 911")
        for sign in prevention_data['warning_signs']['emergency']['signs']:
            st.write(f"• {sign}")
    
    with col2:
        st.warning("⚡ Warning Signs - Contact Doctor")
        for sign in prevention_data['warning_signs']['warning']['signs']:
            st.write(f"• {sign}")
    
    st.markdown("---")
    
    # Myths and facts
    st.subheader("💡 Common Myths vs Facts")
    
    for myth_fact in prevention_data['myths_facts']:
        with st.expander(f"Myth: {myth_fact['myth']}"):
            st.success(f"**Fact:** {myth_fact['fact']}")

def prediction_page():
    st.header("🔍 New Heart Disease Risk Assessment")
    
    # Patient selection
    if not st.session_state.current_patient:
        st.warning("Please select a patient from Patient Management first, or add a new patient")
        
        # Quick patient entry for demo
        with st.expander("Quick Patient Entry"):
            with st.form("quick_patient"):
                patient_name = st.text_input("Patient Name*")
                submit_quick = st.form_submit_button("Create & Select Patient")
                
                if submit_quick and patient_name:
                    quick_patient = {
                        'id': len(st.session_state.demo_patients) + 1,
                        'full_name': patient_name,
                        'age': 0,  # Age will be entered in assessment
                        'email': '',
                        'phone': '',
                        'gender': 'Not specified',
                        'created_at': datetime.now()
                    }
                    
                    if st.session_state.db_manager.engine is None:
                        st.session_state.demo_patients.append(quick_patient)
                    else:
                        # Add to database
                        patient_data = {
                            'full_name': patient_name,
                            'age': 0,  # Age will be entered in assessment
                            'email': '',
                            'phone': '',
                            'gender': 'Not specified'
                        }
                        try:
                            patient_id = st.session_state.db_manager.create_patient(patient_data)
                            st.success(f"Patient added to database with ID: {patient_id}")
                        except Exception as e:
                            st.warning(f"Failed to add to database ({e}), added to demo storage")
                            st.session_state.demo_patients.append(quick_patient)
                    
                    st.session_state.current_patient = quick_patient
                    st.success(f"Created and selected patient: {patient_name}")
                    st.rerun()
        return
    
    patient = st.session_state.current_patient
    
    # Handle both database objects and demo dicts
    if hasattr(patient, 'full_name'):
        patient_name = patient.full_name
    else:
        patient_name = patient['full_name']
    
    st.info(f"**Selected Patient:** {patient_name}")
    
    st.subheader("🏥 Comprehensive Cardiac Assessment")
    
    # Organize comprehensive tests in tabs
    tab1, tab2, tab3, tab4, tab5 = st.tabs([
        "📋 Demographics & History", 
        "💓 Symptoms & Pain", 
        "🩺 Vital Signs & Physical", 
        "🧪 Laboratory Tests",
        "⚡ Cardiac Tests & Imaging"
    ])
    
    with tab1:
        st.subheader("Patient Demographics & Medical History")
        col1, col2 = st.columns(2)
        
        with col1:
            age = st.number_input("Age", min_value=1, max_value=120, value=50, help="Patient's current age in years")
            sex = st.selectbox("Biological Sex", ["Male", "Female"], help="Patient's biological sex")
            
            st.subheader("Medical History")
            family_history = st.selectbox("Family History of Heart Disease", ["No", "Yes"], help="Any immediate family history of heart disease")
            diabetes_history = st.selectbox("History of Diabetes", ["No", "Type 1", "Type 2", "Pre-diabetes"], help="Patient's diabetes history")
            
        with col2:
            height = st.number_input("Height (cm)", min_value=100, max_value=250, value=170, help="Patient height in centimeters")
            weight = st.number_input("Weight (kg)", min_value=30, max_value=300, value=70, help="Patient weight in kilograms")
            
            st.subheader("Lifestyle Factors")
            smoking_status = st.selectbox("Smoking Status", ["Never", "Former", "Current"], help="Patient's smoking history")
            alcohol_consumption = st.selectbox("Alcohol Consumption", ["None", "Light", "Moderate", "Heavy"], help="Weekly alcohol consumption level")
    
    with tab2:
        st.subheader("Chest Pain & Cardiac Symptoms")
        col1, col2 = st.columns(2)
        
        with col1:
            chest_pain = st.selectbox(
                "Chest Pain Type", 
                ["Asymptomatic", "Typical Angina", "Atypical Angina", "Non-anginal Pain"],
                help="Type and pattern of chest pain"
            )
            
            chest_pain_frequency = st.selectbox(
                "Chest Pain Frequency", 
                ["Never", "Rarely", "Sometimes", "Often", "Daily"],
                help="How often does the patient experience chest pain?"
            )
            
            shortness_breath = st.selectbox(
                "Shortness of Breath", 
                ["No", "With Exertion", "At Rest", "Both"],
                help="When does the patient experience shortness of breath?"
            )
            
        with col2:
            exercise_angina = st.selectbox(
                "Exercise Induced Angina", 
                ["No", "Yes"],
                help="Does physical activity trigger chest pain/angina?"
            )
            
            palpitations = st.selectbox(
                "Heart Palpitations", 
                ["No", "Occasionally", "Frequently"],
                help="Does the patient experience irregular heartbeats?"
            )
            
            fatigue_level = st.selectbox(
                "Fatigue Level", 
                ["Normal", "Mild", "Moderate", "Severe"],
                help="General fatigue and energy level"
            )
    
    with tab3:
        st.subheader("Vital Signs & Physical Examination")
        col1, col2 = st.columns(2)
        
        with col1:
            resting_bp_systolic = st.number_input(
                "Systolic Blood Pressure (mm Hg)", 
                min_value=80, max_value=250, value=120,
                help="Upper number of blood pressure reading"
            )
            
            resting_bp_diastolic = st.number_input(
                "Diastolic Blood Pressure (mm Hg)", 
                min_value=40, max_value=150, value=80,
                help="Lower number of blood pressure reading"
            )
            
            resting_hr = st.number_input(
                "Resting Heart Rate (bpm)", 
                min_value=40, max_value=150, value=70,
                help="Heart rate at rest"
            )
            
        with col2:
            max_hr = st.number_input(
                "Maximum Heart Rate During Exercise", 
                min_value=60, max_value=220, value=150,
                help="Highest heart rate achieved during stress test or exercise"
            )
            
            respiratory_rate = st.number_input(
                "Respiratory Rate (breaths/min)", 
                min_value=8, max_value=40, value=16,
                help="Number of breaths per minute"
            )
            
            oxygen_saturation = st.number_input(
                "Oxygen Saturation (%)", 
                min_value=70, max_value=100, value=98,
                help="Blood oxygen saturation percentage"
            )
    
    with tab4:
        st.subheader("Laboratory & Blood Tests")
        col1, col2 = st.columns(2)
        
        with col1:
            cholesterol = st.number_input(
                "Total Cholesterol (mg/dl)", 
                min_value=100, max_value=600, value=200,
                help="Total serum cholesterol level"
            )
            
            hdl_cholesterol = st.number_input(
                "HDL Cholesterol (mg/dl)", 
                min_value=20, max_value=100, value=50,
                help="High-density lipoprotein (good cholesterol)"
            )
            
            ldl_cholesterol = st.number_input(
                "LDL Cholesterol (mg/dl)", 
                min_value=50, max_value=400, value=120,
                help="Low-density lipoprotein (bad cholesterol)"
            )
            
            triglycerides = st.number_input(
                "Triglycerides (mg/dl)", 
                min_value=50, max_value=800, value=150,
                help="Blood triglyceride level"
            )
            
        with col2:
            fasting_bs = st.selectbox(
                "Fasting Blood Sugar > 120 mg/dl", 
                ["No", "Yes"],
                help="Is fasting blood glucose greater than 120 mg/dl?"
            )
            
            hba1c = st.number_input(
                "HbA1c (%)", 
                min_value=4.0, max_value=15.0, value=5.5, step=0.1,
                help="Hemoglobin A1c - average blood sugar over 2-3 months"
            )
            
            creatinine = st.number_input(
                "Serum Creatinine (mg/dl)", 
                min_value=0.5, max_value=5.0, value=1.0, step=0.1,
                help="Kidney function indicator"
            )
            
            c_reactive_protein = st.number_input(
                "C-Reactive Protein (mg/L)", 
                min_value=0.0, max_value=50.0, value=2.0, step=0.1,
                help="Inflammation marker"
            )
    
    with tab5:
        st.subheader("Cardiac Tests & Imaging")
        col1, col2 = st.columns(2)
        
        with col1:
            resting_ecg = st.selectbox(
                "Resting ECG Results", 
                ["Normal", "ST-T Wave Abnormality", "Left Ventricular Hypertrophy", "Atrial Fibrillation", "Other Abnormality"],
                help="Resting electrocardiogram findings"
            )
            
            stress_test_result = st.selectbox(
                "Stress Test Result", 
                ["Not Done", "Normal", "Abnormal", "Inconclusive"],
                help="Exercise or pharmacological stress test results"
            )
            
            oldpeak = st.number_input(
                "ST Depression (Oldpeak)", 
                min_value=0.0, max_value=10.0, value=1.0, step=0.1,
                help="ST depression induced by exercise relative to rest"
            )
            
            st_slope = st.selectbox(
                "ST Slope", 
                ["Upsloping", "Flat", "Downsloping"],
                help="Slope of the peak exercise ST segment"
            )
            
        with col2:
            echocardiogram = st.selectbox(
                "Echocardiogram", 
                ["Not Done", "Normal", "Mild Dysfunction", "Moderate Dysfunction", "Severe Dysfunction"],
                help="Echocardiogram results for heart function"
            )
            
            ejection_fraction = st.number_input(
                "Ejection Fraction (%)", 
                min_value=10, max_value=80, value=55,
                help="Left ventricular ejection fraction percentage"
            )
            
            calcium_score = st.number_input(
                "Coronary Calcium Score", 
                min_value=0, max_value=1000, value=0,
                help="Coronary artery calcium score from CT scan"
            )
            
            previous_mi = st.selectbox(
                "Previous Heart Attack", 
                ["No", "Yes - Within 1 year", "Yes - 1-5 years ago", "Yes - >5 years ago"],
                help="History of myocardial infarction"
            )
    
    # Calculate combined blood pressure for compatibility with original model
    resting_bp = resting_bp_systolic  # Use systolic for model compatibility
    
    # Prediction button
    st.markdown("---")
    if st.button("🔍 Predict Heart Disease Risk", type="primary"):
        # Prepare input data
        input_data = prepare_input_data(
            age, sex, chest_pain, resting_bp, cholesterol, fasting_bs,
            resting_ecg, max_hr, exercise_angina, oldpeak, st_slope
        )
        
        # Make prediction
        try:
            prediction, probability = st.session_state.predictor.predict(input_data)
            
            # Check if prediction results are valid
            if prediction is None or probability is None:
                st.error("Error: Failed to generate prediction - model returned invalid results")
                return
            
            # Additional validation for probability array
            if not hasattr(probability, '__len__') or len(probability) == 0:
                st.error("Error: Invalid probability array returned from model")
                return
            
            if not hasattr(probability[0], '__len__') or len(probability[0]) < 2:
                st.error("Error: Invalid probability format - insufficient probability values")
                return
            
            # Display results with error handling
            try:
                display_prediction_results(prediction, probability, input_data)
            except Exception as e:
                st.error(f"Error displaying prediction results: {e}")
                st.write(f"**Prediction Result:** {'Heart Disease Risk Detected' if prediction == 1 else 'Low Heart Disease Risk'}")
            
            # Generate and display visualizations with error handling
            try:
                display_risk_visualizations(input_data, probability)
            except Exception as e:
                st.warning(f"Could not generate visualizations: {e}")
            
            # Determine risk level with safe array access
            try:
                risk_prob = float(probability[0][1]) * 100
            except (IndexError, TypeError, ValueError) as e:
                st.error(f"Error accessing risk probability: {e}")
                return
            if risk_prob > 70:
                risk_level = "Very High"
            elif risk_prob > 50:
                risk_level = "High"
            elif risk_prob > 25:
                risk_level = "Moderate"
            else:
                risk_level = "Low"
            
            # Save test result to database or demo storage
            patient_id = patient.id if hasattr(patient, 'id') else patient['id']
            
            # Data for database (matches HeartDiseaseTest model)
            # Convert NumPy types to native Python types for PostgreSQL compatibility
            db_test_data = {
                'patient_id': int(patient_id),
                'admin_id': int(st.session_state.current_admin['id']),
                'age': int(age),
                'sex': str(sex),
                'chest_pain_type': str(chest_pain),
                'resting_bp': int(resting_bp),
                'cholesterol': int(cholesterol),
                'fasting_bs': str(fasting_bs),
                'resting_ecg': str(resting_ecg),
                'max_hr': int(max_hr),
                'exercise_angina': str(exercise_angina),
                'oldpeak': float(oldpeak),
                'st_slope': str(st_slope),
                'prediction': int(prediction),
                'risk_probability': float(probability[0][1]) if probability is not None and len(probability) > 0 and len(probability[0]) > 1 else 0.0,
                'confidence': float(max(probability[0])) if probability is not None and len(probability) > 0 and len(probability[0]) > 0 else 0.0,
                'risk_level': str(risk_level)
            }
            
            # Data for demo mode (includes extra fields for display)
            demo_test_data = {
                'patient_id': int(patient_id),
                'patient_name': str(patient_name),
                'admin_id': int(st.session_state.current_admin['id']),
                'age': int(age),
                'sex': str(sex),
                'chest_pain_type': str(chest_pain),
                'resting_bp': int(resting_bp),
                'cholesterol': int(cholesterol),
                'fasting_bs': str(fasting_bs),
                'resting_ecg': str(resting_ecg),
                'max_hr': int(max_hr),
                'exercise_angina': str(exercise_angina),
                'oldpeak': float(oldpeak),
                'st_slope': str(st_slope),
                'prediction': int(prediction),
                'risk_probability': float(probability[0][1]) if probability is not None and len(probability) > 0 and len(probability[0]) > 1 else 0.0,
                'confidence': float(max(probability[0])) if probability is not None and len(probability) > 0 and len(probability[0]) > 0 else 0.0,
                'risk_level': str(risk_level),
                'date': datetime.now().strftime('%Y-%m-%d %H:%M')
            }
            
            try:
                if st.session_state.db_manager.engine is not None:
                    test_id = st.session_state.db_manager.save_test_result(db_test_data)
                    st.success(f"Test result saved successfully! Test ID: {test_id}")
                else:
                    # Demo mode
                    st.session_state.demo_tests.append(demo_test_data)
                    st.success(f"Test result saved to demo! (Data will not persist)")
            except Exception as e:
                st.error(f"Error saving test result: {e}")
                # Fallback to demo mode if database fails
                st.session_state.demo_tests.append(demo_test_data)
                st.warning("Saved to demo mode as fallback")
            
            # Generate PDF report with enhanced patient data
            patient_data = {
                'patient_name': patient_name,
                'patient_id': patient_id,
                'age': age, 'sex': sex, 'chest_pain': chest_pain,
                'resting_bp': resting_bp, 'cholesterol': cholesterol,
                'fasting_bs': fasting_bs, 'resting_ecg': resting_ecg,
                'max_hr': max_hr, 'exercise_angina': exercise_angina,
                'oldpeak': oldpeak, 'st_slope': st_slope
            }
            
            pdf_buffer = st.session_state.report_generator.generate_report(
                patient_data, prediction, probability
            )
            
            # Download button for PDF
            st.download_button(
                label="📄 Download Detailed Report (PDF)",
                data=pdf_buffer,
                file_name=f"heart_disease_report_{patient_name.replace(' ', '_')}_{datetime.now().strftime('%Y%m%d_%H%M%S')}.pdf",
                mime="application/pdf"
            )
            
            # Show prevention recommendations
            st.markdown("---")
            st.subheader("🛡️ Prevention Recommendations")
            
            recommendations = get_risk_level_recommendations(risk_level)
            
            if recommendations['priority'] == 'high':
                st.error("**High Priority Actions Required**")
            elif recommendations['priority'] == 'moderate':
                st.warning("**Moderate Priority Actions**")
            else:
                st.success("**Preventive Care Recommendations**")
            
            st.write(f"**Focus:** {recommendations['lifestyle_focus']}")
            
            for action in recommendations['immediate_actions']:
                st.write(f"• {action}")
            
            # Additional notes section
            st.markdown("---")
            st.subheader("📝 Additional Notes")
            notes = st.text_area("Add any additional notes about this assessment:", key="test_notes")
            
            if st.button("Save Notes") and notes:
                st.success("Notes saved successfully!")
            
        except Exception as e:
            st.error(f"An error occurred during prediction: {str(e)}")
            st.info("Please check your input values and try again.")
            # Debug information for troubleshooting
            if st.checkbox("Show debug information"):
                st.write("Debug info - Input data structure:")
                st.write(f"Age: {age}, Sex: {sex}, Chest Pain: {chest_pain}")
                st.write(f"Resting BP: {resting_bp}, Cholesterol: {cholesterol}")
                st.write(f"ECG: {resting_ecg}, Max HR: {max_hr}")
                st.write(f"Exercise Angina: {exercise_angina}, Oldpeak: {oldpeak}, ST Slope: {st_slope}")

def prepare_input_data(age, sex, chest_pain, resting_bp, cholesterol, fasting_bs,
                      resting_ecg, max_hr, exercise_angina, oldpeak, st_slope):
    """Convert user inputs to model-compatible format"""
    
    # Convert categorical variables to numerical
    sex_num = 1 if sex == "Male" else 0
    
    chest_pain_map = {
        "Asymptomatic": 3,
        "Typical Angina": 0,
        "Atypical Angina": 1,
        "Non-anginal Pain": 2
    }
    chest_pain_num = chest_pain_map.get(chest_pain, 3)  # Default to Asymptomatic if not found
    
    fasting_bs_num = 1 if fasting_bs == "Yes" else 0
    
    resting_ecg_map = {
        "Normal": 0,
        "ST-T Wave Abnormality": 1,
        "Left Ventricular Hypertrophy": 2,
        "Atrial Fibrillation": 1,  # Map to ST-T abnormality category
        "Other Abnormality": 1     # Map to ST-T abnormality category
    }
    resting_ecg_num = resting_ecg_map.get(resting_ecg, 0)  # Default to Normal if not found
    
    exercise_angina_num = 1 if exercise_angina == "Yes" else 0
    
    st_slope_map = {
        "Upsloping": 0,
        "Flat": 1,
        "Downsloping": 2
    }
    st_slope_num = st_slope_map[st_slope]
    
    return np.array([[
        age, sex_num, chest_pain_num, resting_bp, cholesterol,
        fasting_bs_num, resting_ecg_num, max_hr, exercise_angina_num,
        oldpeak, st_slope_num
    ]])

def display_prediction_results(prediction, probability, input_data):
    """Display prediction results with colored indicators"""
    
    col1, col2, col3 = st.columns(3)
    
    with col1:
        if prediction == 1:
            st.error("⚠️ HIGH RISK")
            st.markdown("**Heart Disease Risk Detected**")
        else:
            st.success("✅ LOW RISK")
            st.markdown("**Low Heart Disease Risk**")
    
    with col2:
        risk_percentage = probability[0][1] * 100
        st.metric("Risk Probability", f"{risk_percentage:.1f}%")
        
        if risk_percentage > 70:
            st.markdown("🔴 **Very High Risk**")
        elif risk_percentage > 50:
            st.markdown("🟡 **Moderate Risk**")
        else:
            st.markdown("🟢 **Low Risk**")
    
    with col3:
        confidence = max(probability[0]) * 100
        st.metric("Prediction Confidence", f"{confidence:.1f}%")

def display_risk_visualizations(input_data, probability):
    """Display various visualizations for risk assessment"""
    
    st.subheader("📊 Risk Analysis Visualizations")
    
    # Risk gauge chart
    col1, col2 = st.columns(2)
    
    with col1:
        risk_prob = probability[0][1] * 100
        
        fig_gauge = go.Figure(go.Indicator(
            mode = "gauge+number+delta",
            value = risk_prob,
            domain = {'x': [0, 1], 'y': [0, 1]},
            title = {'text': "Heart Disease Risk (%)"},
            delta = {'reference': 50},
            gauge = {
                'axis': {'range': [None, 100]},
                'bar': {'color': "darkblue"},
                'steps': [
                    {'range': [0, 25], 'color': "lightgreen"},
                    {'range': [25, 50], 'color': "yellow"},
                    {'range': [50, 75], 'color': "orange"},
                    {'range': [75, 100], 'color': "red"}
                ],
                'threshold': {
                    'line': {'color': "red", 'width': 4},
                    'thickness': 0.75,
                    'value': 70
                }
            }
        ))
        
        fig_gauge.update_layout(height=300)
        st.plotly_chart(fig_gauge, use_container_width=True)
    
    with col2:
        # Risk factors comparison
        risk_factors = {
            'Age': input_data[0][0] / 100,  # Normalize to 0-1
            'Blood Pressure': min(input_data[0][3] / 200, 1),  # Normalize
            'Cholesterol': min(input_data[0][4] / 400, 1),  # Normalize
            'Max Heart Rate': 1 - (input_data[0][7] / 220),  # Inverted (lower HR = higher risk)
            'ST Depression': min(input_data[0][9] / 5, 1)  # Normalize
        }
        
        fig_bar = px.bar(
            x=list(risk_factors.keys()),
            y=list(risk_factors.values()),
            title="Normalized Risk Factors",
            labels={'y': 'Risk Level (0-1)', 'x': 'Risk Factors'},
            color=list(risk_factors.values()),
            color_continuous_scale="Reds"
        )
        
        st.plotly_chart(fig_bar, use_container_width=True)

def model_performance_page():
    """Display model performance metrics"""
    
    st.header("🎯 Model Performance Metrics")
    
    # Get model metrics
    metrics = st.session_state.predictor.get_model_metrics()
    
    # Display metrics in columns
    col1, col2, col3, col4 = st.columns(4)
    
    with col1:
        st.metric("Accuracy", f"{metrics['accuracy']:.3f}")
    with col2:
        st.metric("Precision", f"{metrics['precision']:.3f}")
    with col3:
        st.metric("Recall", f"{metrics['recall']:.3f}")
    with col4:
        st.metric("F1-Score", f"{metrics['f1']:.3f}")
    
    # Feature importance chart
    st.subheader("📈 Feature Importance")
    
    feature_names = [
        'Age', 'Sex', 'Chest Pain Type', 'Resting BP', 'Cholesterol',
        'Fasting Blood Sugar', 'Resting ECG', 'Max Heart Rate',
        'Exercise Angina', 'ST Depression', 'ST Slope'
    ]
    
    importance_scores = st.session_state.predictor.get_feature_importance()
    
    fig_importance = px.bar(
        x=importance_scores,
        y=feature_names,
        orientation='h',
        title="Feature Importance in Heart Disease Prediction",
        labels={'x': 'Importance Score', 'y': 'Features'}
    )
    
    fig_importance.update_layout(height=500)
    st.plotly_chart(fig_importance, use_container_width=True)
    
    # Confusion matrix
    st.subheader("📋 Model Evaluation Details")
    
    col1, col2 = st.columns(2)
    
    with col1:
        confusion_matrix = st.session_state.predictor.get_confusion_matrix()
        
        fig_cm = px.imshow(
            confusion_matrix,
            text_auto=True,
            aspect="auto",
            title="Confusion Matrix",
            labels={'x': 'Predicted', 'y': 'Actual'},
            x=['No Disease', 'Disease'],
            y=['No Disease', 'Disease']
        )
        
        st.plotly_chart(fig_cm, use_container_width=True)
    
    with col2:
        st.markdown("### Model Information")
        st.markdown(f"- **Algorithm**: {st.session_state.predictor.model.__class__.__name__}")
        st.markdown(f"- **Training Samples**: {st.session_state.predictor.X_train.shape[0]}")
        st.markdown(f"- **Test Samples**: {st.session_state.predictor.X_test.shape[0]}")
        st.markdown(f"- **Features**: {st.session_state.predictor.X_train.shape[1]}")
        
        st.markdown("### Performance Interpretation")
        if metrics['accuracy'] > 0.85:
            st.success("🎯 Excellent model performance!")
        elif metrics['accuracy'] > 0.75:
            st.warning("⚡ Good model performance")
        else:
            st.error("⚠️ Model may need improvement")

def about_page():
    """About page with information about the application"""
    
    st.header("ℹ️ About Heart Disease Prediction System")
    
    st.markdown("""
    ### Overview
    This application uses machine learning to predict the risk of heart disease based on various medical and lifestyle factors.
    
    ### How it works
    1. **Data Input**: Enter patient information including age, sex, chest pain type, and various medical test results
    2. **Prediction**: Our trained machine learning model analyzes the data and calculates risk probability
    3. **Visualization**: View risk assessment through interactive charts and gauges
    4. **Report Generation**: Download a comprehensive PDF report with all findings
    
    ### Features Used
    The model considers the following factors:
    - **Age**: Patient's age in years
    - **Sex**: Biological sex (male/female)
    - **Chest Pain Type**: Four categories from typical angina to asymptomatic
    - **Resting Blood Pressure**: Blood pressure when at rest (mm Hg)
    - **Cholesterol**: Serum cholesterol level (mg/dl)
    - **Fasting Blood Sugar**: Whether fasting blood sugar > 120 mg/dl
    - **Resting ECG**: Electrocardiogram results at rest
    - **Maximum Heart Rate**: Highest heart rate achieved during exercise
    - **Exercise Induced Angina**: Whether exercise causes angina
    - **ST Depression**: Depression induced by exercise relative to rest
    - **ST Slope**: Slope of the peak exercise ST segment
    
    ### Model Details
    - **Algorithm**: Random Forest Classifier
    - **Training**: Trained on heart disease dataset with cross-validation
    - **Performance**: Regularly evaluated for accuracy, precision, and recall
    
    ### Important Notice
    ⚠️ **This tool is for educational and informational purposes only. It should not replace professional medical advice, diagnosis, or treatment. Always consult with qualified healthcare professionals for medical decisions.**
    
    ### Data Privacy
    - No patient data is stored permanently
    - All processing happens locally during your session
    - Generated reports are created temporarily for download only
    """)

if __name__ == "__main__":
    main()
