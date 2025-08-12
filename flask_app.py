from flask import Flask, render_template, request, jsonify, session, redirect, url_for, send_file, flash
import os
import bcrypt
import numpy as np
import pandas as pd
from datetime import datetime
import json
from io import BytesIO
import base64

# Import existing modules
from model import HeartDiseasePredictor
from database import DatabaseManager
from report_generator import PDFReportGenerator
from prevention_info import get_prevention_info, get_risk_level_recommendations

app = Flask(__name__)
app.secret_key = os.environ.get('FLASK_SECRET_KEY', 'your-secret-key-here')

# Initialize components
predictor = HeartDiseasePredictor()
db_manager = DatabaseManager()
report_generator = PDFReportGenerator()

# Real database only - no demo storage

@app.route('/')
def home():
    if 'current_admin' in session:
        return redirect(url_for('dashboard'))
    elif 'current_user' in session:
        return redirect(url_for('user_dashboard'))
    else:
        return redirect(url_for('login'))

@app.route('/login', methods=['GET', 'POST'])
def login():
    if request.method == 'POST':
        username = request.form['username']
        password = request.form['password']
        
        # Real database authentication only
        admin = None
        try:
            admin = db_manager.authenticate_admin(username, password)
        except Exception as e:
            print(f"Database authentication failed: {e}")
            flash(f'Database connection error: {e}', 'error')
            return render_template('login.html')
        
        if admin:
            session['current_admin'] = admin
            flash('Login successful!', 'success')
            return redirect(url_for('home'))
        else:
            flash('Invalid credentials', 'error')
    
    return render_template('login.html')

@app.route('/logout')
def logout():
    session.pop('current_admin', None)
    session.pop('current_user', None)
    session.pop('current_patient', None)
    flash('Logged out successfully', 'info')
    return redirect(url_for('login'))

@app.route('/register', methods=['GET', 'POST'])
def register():
    if request.method == 'POST':
        user_data = {
            'username': request.form['username'],
            'email': request.form['email'],
            'password': request.form['password'],
            'full_name': request.form['full_name'],
            'gender': request.form.get('gender'),
            'phone': request.form.get('phone')
        }
        
        # Validate password confirmation
        if request.form['password'] != request.form['confirm_password']:
            flash('Passwords do not match', 'error')
            return render_template('register.html')
        
        try:
            success, message = db_manager.create_user(user_data)
            if success:
                flash(message, 'success')
                return redirect(url_for('login'))
            else:
                flash(message, 'error')
        except Exception as e:
            flash(f'Registration error: {e}', 'error')
    
    return render_template('register.html')

@app.route('/user_login', methods=['GET', 'POST'])
def user_login():
    if request.method == 'POST':
        username = request.form['username']
        password = request.form['password']
        
        # Real database authentication for users only
        user = None
        try:
            user = db_manager.authenticate_user(username, password)
        except Exception as e:
            print(f"User authentication failed: {e}")
            flash(f'Database connection error: {e}', 'error')
            return render_template('user_login.html')
        
        if user:
            session['current_user'] = user
            flash('Login successful!', 'success')
            return redirect(url_for('user_dashboard'))
        else:
            flash('Invalid credentials', 'error')
    
    return render_template('user_login.html')

@app.route('/user_dashboard')
def user_dashboard():
    if 'current_user' not in session:
        return redirect(url_for('user_login'))
    
    # Get user's test history from real database
    user_tests = []
    try:
        user_tests = db_manager.get_user_tests(session['current_user']['id'])
    except Exception as e:
        print(f"Error fetching user tests: {e}")
        flash(f'Error loading test history: {e}', 'error')
    
    return render_template('user_dashboard.html', user=session['current_user'], tests=user_tests)

@app.route('/user_predict', methods=['GET', 'POST'])
def user_predict():
    if 'current_user' not in session:
        return redirect(url_for('user_login'))
    
    if request.method == 'POST':
        try:
            # Extract form data
            test_data = {
                'user_id': session['current_user']['id'],
                'age': int(request.form['age']),
                'sex': request.form['sex'],
                'chest_pain_type': request.form['chest_pain_type'],
                'resting_bp': int(request.form['resting_bp']),
                'cholesterol': int(request.form['cholesterol']),
                'fasting_bs': request.form['fasting_bs'],
                'resting_ecg': request.form['resting_ecg'],
                'max_hr': int(request.form['max_hr']),
                'exercise_angina': request.form['exercise_angina'],
                'oldpeak': float(request.form['oldpeak']),
                'st_slope': request.form['st_slope']
            }
            
            # Convert chest pain type format for compatibility
            chest_pain_mapping = {
                'ATA': 'Atypical Angina',
                'NAP': 'Non-anginal Pain', 
                'ASY': 'Asymptomatic',
                'TA': 'Typical Angina'
            }
            chest_pain_converted = chest_pain_mapping.get(test_data['chest_pain_type'], 'Asymptomatic')
            
            # Convert sex format 
            sex_converted = 'Male' if test_data['sex'] == 'M' else 'Female'
            
            # Convert fasting_bs format
            fasting_bs_converted = 'Yes' if test_data['fasting_bs'] == '1' else 'No'
            
            # Convert resting_ecg format
            ecg_mapping = {
                'Normal': 'Normal',
                'ST': 'ST-T Wave Abnormality',
                'LVH': 'Left Ventricular Hypertrophy'
            }
            resting_ecg_converted = ecg_mapping.get(test_data['resting_ecg'], 'Normal')
            
            # Convert exercise_angina format
            exercise_angina_converted = 'Yes' if test_data['exercise_angina'] == 'Y' else 'No'
            
            # Convert st_slope format
            st_slope_mapping = {
                'Up': 'Upsloping',
                'Flat': 'Flat', 
                'Down': 'Downsloping'
            }
            st_slope_converted = st_slope_mapping.get(test_data['st_slope'], 'Flat')
            
            # Prepare input data using the same function as admin prediction
            input_data = prepare_input_data(
                test_data['age'],
                sex_converted,
                chest_pain_converted,
                test_data['resting_bp'],
                test_data['cholesterol'],
                fasting_bs_converted,
                resting_ecg_converted,
                test_data['max_hr'],
                exercise_angina_converted,
                test_data['oldpeak'],
                st_slope_converted
            )
            
            # Make prediction
            prediction_result, probability = predictor.predict(input_data)
            
            # Calculate risk level with safe array access
            try:
                if hasattr(probability[0], '__iter__') and len(probability[0]) > 1:
                    risk_prob = float(probability[0][1]) * 100
                else:
                    risk_prob = float(probability[0]) * 100
            except (IndexError, TypeError, ValueError) as e:
                flash(f'Error accessing risk probability: {e}', 'error')
                return render_template('user_predict.html', user=session['current_user'])
                
            if risk_prob > 70:
                risk_level = "Very High"
            elif risk_prob > 50:
                risk_level = "High"
            elif risk_prob > 25:
                risk_level = "Moderate"
            else:
                risk_level = "Low"
            
            # Create result dictionary for compatibility
            result = {
                'prediction': int(prediction_result),
                'probability': risk_prob,
                'confidence': float(max(probability[0])) * 100 if hasattr(probability[0], '__iter__') else float(probability[0]) * 100,
                'risk_level': risk_level
            }
            
            # Save test result to database
            test_data.update({
                'prediction': result['prediction'],
                'risk_probability': result['probability'] / 100,  # Convert back to decimal
                'confidence': result['confidence'] / 100,  # Convert back to decimal
                'risk_level': result['risk_level']
            })
            
            test_id = db_manager.save_test_result(test_data)
            flash('Prediction completed and saved to your records!', 'success')
            
            return render_template('user_prediction_result.html', 
                                 result=result, 
                                 test_data=test_data,
                                 user=session['current_user'])
            
        except Exception as e:
            flash(f'Error during prediction: {str(e)}', 'error')
            return render_template('user_predict.html', user=session['current_user'])
    
    return render_template('user_predict.html', user=session['current_user'])

def test_to_dict(test):
    """Convert HeartDiseaseTest object to dictionary, preserving datetime for template use"""
    return {
        'id': test.id,
        'age': test.age,
        'sex': test.sex,
        'chest_pain_type': test.chest_pain_type,
        'resting_bp': test.resting_bp,
        'cholesterol': test.cholesterol,
        'fasting_bs': test.fasting_bs,
        'resting_ecg': test.resting_ecg,
        'max_hr': test.max_hr,
        'exercise_angina': test.exercise_angina,
        'oldpeak': test.oldpeak,
        'st_slope': test.st_slope,
        'prediction': test.prediction,
        'risk_probability': test.risk_probability,
        'confidence': test.confidence,
        'risk_level': test.risk_level,
        'test_date': test.test_date,  # Keep as datetime object for template strftime
        'test_date_str': test.test_date.strftime('%Y-%m-%d %H:%M:%S') if test.test_date else '',  # String version for JS
        'notes': test.notes
    }

def test_user_tuple_to_dict(test_user_tuple):
    """Convert (HeartDiseaseTest, User) tuple to dictionary with both test and user data"""
    test, user = test_user_tuple
    test_dict = test_to_dict(test)
    test_dict['user'] = {
        'full_name': user.full_name,
        'username': user.username,
        'email': user.email,
        'phone': user.phone
    }
    return test_dict

@app.route('/user_reports')
def user_reports():
    if 'current_user' not in session:
        return redirect(url_for('user_login'))
    
    # Get user's test history from real database
    user_tests = []
    try:
        test_objects = db_manager.get_user_tests(session['current_user']['id'])
        # Convert SQLAlchemy objects to dictionaries for JSON serialization
        user_tests = [test_to_dict(test) for test in test_objects]
    except Exception as e:
        print(f"Error fetching user tests: {e}")
        flash(f'Error loading test history: {e}', 'error')
    
    return render_template('user_reports.html', user=session['current_user'], tests=user_tests)

@app.route('/admin_user_reports')
def admin_user_reports():
    if 'current_admin' not in session:
        return redirect(url_for('login'))
    
    user_tests = []
    try:
        test_objects = db_manager.get_all_user_tests()
        # Convert SQLAlchemy tuples to dictionaries with both test and user data
        # get_all_user_tests returns tuples of (HeartDiseaseTest, User)
        user_tests = [test_user_tuple_to_dict(test_tuple) for test_tuple in test_objects]
    except Exception as e:
        flash(f'Error loading user reports: {str(e)}', 'error')
    
    return render_template('admin_user_reports.html', tests=user_tests)

@app.route('/dashboard')
def dashboard():
    if 'current_admin' not in session:
        return redirect(url_for('login'))
    
    # Get database statistics
    stats = {'total_patients': 0, 'total_tests': 0, 'high_risk_tests': 0, 'total_admins': 0, 'low_risk_tests': 0, 'total_users': 0, 'user_tests': 0}
    recent_tests = []
    
    try:
        stats = db_manager.get_statistics()
        recent_tests = db_manager.get_all_tests(limit=5)
    except Exception as e:
        flash(f'Unable to load dashboard data: {str(e)}', 'warning')
    
    return render_template('dashboard.html', stats=stats, recent_tests=recent_tests)

@app.route('/patients')
def patients():
    if 'current_admin' not in session:
        return redirect(url_for('login'))
    
    try:
        patient_list = db_manager.get_all_patients()
        
        # Calculate age for each patient
        for patient in patient_list:
            if patient.date_of_birth:
                today = datetime.now()
                birth_date = patient.date_of_birth
                age = today.year - birth_date.year
                # Adjust if birthday hasn't occurred this year
                if today.month < birth_date.month or (today.month == birth_date.month and today.day < birth_date.day):
                    age -= 1
                patient.calculated_age = age
            else:
                patient.calculated_age = None
                
    except Exception as e:
        flash(f'Error loading patients: {str(e)}', 'error')
        patient_list = []
    
    return render_template('patients.html', patients=patient_list)

@app.route('/patients/add', methods=['GET', 'POST'])
def add_patient():
    if 'current_admin' not in session:
        return redirect(url_for('login'))
    
    if request.method == 'POST':
        # Extract form data
        full_name = request.form['full_name']
        age = int(request.form['age'])
        email = request.form['email']
        phone = request.form['phone']
        gender = request.form['gender']
        
        # Calculate date of birth from age
        current_year = datetime.now().year
        birth_year = current_year - age
        # Set a default birth date (January 1st of calculated year)
        date_of_birth = datetime(birth_year, 1, 1)
        
        # Patient data for database (with calculated date_of_birth)
        patient_data = {
            'full_name': full_name,
            'email': email,
            'phone': phone,
            'gender': gender,
            'date_of_birth': date_of_birth
        }
        
        try:
            patient_id = db_manager.create_patient(patient_data)
            flash(f'Patient added successfully! ID: {patient_id}', 'success')
        except Exception as e:
            flash(f'Error adding patient: {e}', 'error')
        
        return redirect(url_for('patients'))
    
    return render_template('add_patient.html')

@app.route('/patients/<int:patient_id>/edit', methods=['GET', 'POST'])
def edit_patient(patient_id):
    if 'current_admin' not in session:
        return redirect(url_for('login'))
    
    try:
        patient = db_manager.get_patient_by_id(patient_id)
        if not patient:
            flash('Patient not found', 'error')
            return redirect(url_for('patients'))
        
        if request.method == 'POST':
            # Extract form data
            full_name = request.form['full_name']
            age = int(request.form['age'])
            email = request.form['email'] if request.form['email'] else None
            phone = request.form['phone'] if request.form['phone'] else None
            gender = request.form['gender']
            
            # Calculate date of birth from age
            current_year = datetime.now().year
            birth_year = current_year - age
            date_of_birth = datetime(birth_year, 1, 1)
            
            # Patient data for update
            patient_data = {
                'full_name': full_name,
                'email': email,
                'phone': phone,
                'gender': gender,
                'date_of_birth': date_of_birth
            }
            
            try:
                db_manager.update_patient(patient_id, patient_data)
                flash('Patient updated successfully!', 'success')
                return redirect(url_for('patients'))
            except Exception as e:
                flash(f'Error updating patient: {e}', 'error')
        
        # Calculate current age for display
        current_age = None
        if patient.date_of_birth:
            today = datetime.now()
            birth_date = patient.date_of_birth
            age = today.year - birth_date.year
            if today.month < birth_date.month or (today.month == birth_date.month and today.day < birth_date.day):
                age -= 1
            current_age = age
        
        return render_template('edit_patient.html', patient=patient, current_age=current_age)
        
    except Exception as e:
        flash(f'Error loading patient: {e}', 'error')
        return redirect(url_for('patients'))

@app.route('/patients/<int:patient_id>/delete', methods=['POST'])
def delete_patient(patient_id):
    if 'current_admin' not in session:
        return redirect(url_for('login'))
    
    try:
        patient = db_manager.get_patient_by_id(patient_id)
        if not patient:
            flash('Patient not found', 'error')
            return redirect(url_for('patients'))
        
        patient_name = patient.full_name
        db_manager.delete_patient(patient_id)
        flash(f'Patient "{patient_name}" deleted successfully!', 'success')
        
    except Exception as e:
        flash(f'Error deleting patient: {e}', 'error')
    
    return redirect(url_for('patients'))

@app.route('/patients/<int:patient_id>/select')
def select_patient(patient_id):
    if 'current_admin' not in session:
        return redirect(url_for('login'))
    
    try:
        patient = db_manager.get_patient_by_id(patient_id)
        
        if patient:
            # For database Patient objects (no age field)
            session['current_patient'] = {
                'id': patient.id,
                'full_name': patient.full_name,
                'email': patient.email,
                'phone': patient.phone,
                'gender': patient.gender
            }
            flash(f'Selected patient: {patient.full_name}', 'success')
        else:
            flash('Patient not found', 'error')
    except Exception as e:
        flash(f'Error selecting patient: {e}', 'error')
    
    return redirect(url_for('prediction'))

@app.route('/prediction')
def prediction():
    if 'current_admin' not in session:
        return redirect(url_for('login'))
    
    current_patient = session.get('current_patient')
    return render_template('prediction.html', current_patient=current_patient)

@app.route('/predict', methods=['POST'])
def predict():
    if 'current_admin' not in session:
        return jsonify({'error': 'Not authenticated'}), 401
    
    if 'current_patient' not in session:
        return jsonify({'error': 'No patient selected'}), 400
    
    try:
        # Get form data
        age = int(request.form['age'])
        sex = request.form['sex']
        chest_pain = request.form['chest_pain']
        resting_bp = int(request.form['resting_bp_systolic'])
        cholesterol = int(request.form['cholesterol'])
        fasting_bs = request.form['fasting_bs']
        resting_ecg = request.form['resting_ecg']
        max_hr = int(request.form['max_hr'])
        exercise_angina = request.form['exercise_angina']
        oldpeak = float(request.form['oldpeak'])
        st_slope = request.form['st_slope']
        
        # Prepare input data
        input_data = prepare_input_data(
            age, sex, chest_pain, resting_bp, cholesterol, fasting_bs,
            resting_ecg, max_hr, exercise_angina, oldpeak, st_slope
        )
        
        # Make prediction
        prediction_result, probability = predictor.predict(input_data)
        
        # Validate results
        if prediction_result is None or probability is None:
            return jsonify({'error': 'Model returned invalid results'}), 500
        
        if not hasattr(probability, '__len__') or len(probability) == 0:
            return jsonify({'error': 'Invalid probability array'}), 500
        
        if not hasattr(probability[0], '__len__') or len(probability[0]) < 2:
            return jsonify({'error': 'Invalid probability format'}), 500
        
        # Calculate risk level with safe array access
        try:
            if hasattr(probability[0], '__iter__') and len(probability[0]) > 1:
                risk_prob = float(probability[0][1]) * 100
            else:
                risk_prob = float(probability[0]) * 100
        except (IndexError, TypeError, ValueError) as e:
            return jsonify({'error': f'Error accessing risk probability: {e}'}), 500
            
        if risk_prob > 70:
            risk_level = "Very High"
        elif risk_prob > 50:
            risk_level = "High"
        elif risk_prob > 25:
            risk_level = "Moderate"
        else:
            risk_level = "Low"
        
        # Prepare test data
        current_patient = session['current_patient']
        current_admin = session['current_admin']
        
        test_data = {
            'patient_id': current_patient['id'],
            'admin_id': current_admin['id'],
            'age': age,
            'sex': sex,
            'chest_pain_type': chest_pain,
            'resting_bp': resting_bp,
            'cholesterol': cholesterol,
            'fasting_bs': fasting_bs,
            'resting_ecg': resting_ecg,
            'max_hr': max_hr,
            'exercise_angina': exercise_angina,
            'oldpeak': oldpeak,
            'st_slope': st_slope,
            'prediction': int(prediction_result),
            'risk_probability': float(probability[0][1]),
            'confidence': float(max(probability[0])),
            'risk_level': risk_level,
            'test_date': datetime.now()
        }
        
        # Save test result to real database
        try:
            test_id = db_manager.save_test_result(test_data)
        except Exception as e:
            return jsonify({'error': f'Failed to save test result: {str(e)}'}), 500
        
        # Get recommendations
        recommendations = get_risk_level_recommendations(risk_level)
        
        return jsonify({
            'success': True,
            'prediction': int(prediction_result),
            'risk_probability': risk_prob,
            'confidence': float(max(probability[0])) * 100 if hasattr(probability[0], '__iter__') else float(probability[0]) * 100,
            'risk_level': risk_level,
            'recommendations': recommendations,
            'test_id': test_id
        })
        
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/generate_report', methods=['POST'])
def generate_report():
    if 'current_admin' not in session:
        return jsonify({'error': 'Not authenticated'}), 401
    
    try:
        data = request.get_json()
        current_patient = session['current_patient']
        
        patient_data = {
            'patient_name': current_patient['full_name'],
            'patient_id': current_patient['id'],
            'age': data['age'],
            'sex': data['sex'],
            'chest_pain': data['chest_pain'],
            'resting_bp': data['resting_bp'],
            'cholesterol': data['cholesterol'],
            'fasting_bs': data['fasting_bs'],
            'resting_ecg': data['resting_ecg'],
            'max_hr': data['max_hr'],
            'exercise_angina': data['exercise_angina'],
            'oldpeak': data['oldpeak'],
            'st_slope': data['st_slope']
        }
        
        prediction = data['prediction']
        probability = [[1 - data['risk_probability']/100, data['risk_probability']/100]]
        
        pdf_buffer = report_generator.generate_report(patient_data, prediction, probability)
        
        # Convert to base64 for JSON response
        pdf_b64 = base64.b64encode(pdf_buffer).decode('utf-8')
        
        return jsonify({
            'success': True,
            'pdf_data': pdf_b64,
            'filename': f"heart_disease_report_{current_patient['full_name'].replace(' ', '_')}_{datetime.now().strftime('%Y%m%d_%H%M%S')}.pdf"
        })
        
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/generate_user_report', methods=['POST'])
def generate_user_report():
    if 'current_user' not in session:
        return jsonify({'error': 'Not authenticated'}), 401
    
    try:
        data = request.get_json()
        current_user = session['current_user']
        
        # Prepare patient data for PDF generation
        patient_data = {
            'patient_name': data['user_name'],
            'patient_id': data['test_id'],
            'age': data['age'],
            'sex': 'Male' if data['sex'] == 'M' else 'Female',
            'chest_pain': data['chest_pain_type'],
            'resting_bp': data['resting_bp'],
            'cholesterol': data['cholesterol'],
            'fasting_bs': 'High' if data['fasting_bs'] == '1' else 'Normal',
            'resting_ecg': data['resting_ecg'],
            'max_hr': data['max_hr'],
            'exercise_angina': 'Yes' if data['exercise_angina'] == 'Y' else 'No',
            'oldpeak': data['oldpeak'],
            'st_slope': data['st_slope']
        }
        
        # Prepare prediction data (stored as decimals in DB, need to convert for PDF)
        prediction = 1 if data['risk_level'] in ['High', 'Very High'] else 0
        probability = [[1 - data['risk_probability'], data['risk_probability']]]
        
        # Generate PDF using the existing report generator
        pdf_buffer = report_generator.generate_report(patient_data, prediction, probability)
        
        # Convert to base64 for JSON response
        pdf_b64 = base64.b64encode(pdf_buffer).decode('utf-8')
        
        return jsonify({
            'success': True,
            'pdf_data': pdf_b64,
            'filename': f"heart_health_report_{data['user_name'].replace(' ', '_')}_{datetime.now().strftime('%Y%m%d_%H%M%S')}.pdf"
        })
        
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/prevention')
def prevention():
    if 'current_admin' not in session:
        return redirect(url_for('login'))
    
    prevention_data = get_prevention_info()
    return render_template('prevention.html', prevention_data=prevention_data)

# API endpoints for React frontend
@app.route('/check_auth')
def check_auth():
    """Check authentication status for React frontend"""
    if 'current_admin' in session:
        return jsonify({
            'authenticated': True,
            'user': {'username': session['current_admin']},
            'role': 'admin'
        })
    elif 'current_user' in session:
        return jsonify({
            'authenticated': True,
            'user': {'username': session['current_user']},
            'role': 'user'
        })
    else:
        return jsonify({'authenticated': False}), 401

@app.route('/dashboard_data')
def dashboard_data():
    """Get dashboard data for admin React frontend"""
    if 'current_admin' not in session:
        return jsonify({'error': 'Not authenticated'}), 401
    
    try:
        # Get statistics using existing logic
        total_patients = 0
        total_tests = 0
        high_risk_count = 0
        low_risk_count = 0
        recent_tests = []
        
        # Try to get data from database
        if db_manager.is_available():
            try:
                patients = db_manager.get_all_patients()
                total_patients = len(patients)
                
                # Get all tests for statistics
                all_tests = []
                for patient in patients:
                    patient_tests = db_manager.get_patient_tests(patient.id)
                    all_tests.extend(patient_tests)
                
                total_tests = len(all_tests)
                
                # Calculate risk statistics
                for test in all_tests:
                    if hasattr(test, 'risk_level'):
                        if test.risk_level == 'High':
                            high_risk_count += 1
                        elif test.risk_level == 'Low':
                            low_risk_count += 1
                
                # Get recent tests (last 10)
                recent_tests = all_tests[-10:] if all_tests else []
                recent_tests = [{
                    'id': test.id,
                    'age': test.age,
                    'risk_level': test.risk_level,
                    'risk_probability': test.risk_probability,
                    'confidence': test.confidence,
                    'test_date_str': test.test_date.isoformat() if test.test_date else ''
                } for test in recent_tests]
                
            except Exception as e:
                print(f"Database error in dashboard_data: {e}")
        
        return jsonify({
            'total_patients': total_patients,
            'total_tests': total_tests,
            'high_risk_count': high_risk_count,
            'low_risk_count': low_risk_count,
            'recent_tests': recent_tests
        })
        
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/user_dashboard_data')
def user_dashboard_data():
    """Get dashboard data for user React frontend"""
    if 'current_user' not in session:
        return jsonify({'error': 'Not authenticated'}), 401
    
    try:
        total_tests = 0
        latest_test = None
        risk_trend = []
        last_test_date = None
        
        # Try to get user's test data
        if db_manager.is_available():
            try:
                current_user = session['current_user']
                user_tests = db_manager.get_user_tests(current_user)
                
                total_tests = len(user_tests)
                
                if user_tests:
                    latest_test = user_tests[-1]
                    last_test_date = latest_test.test_date.isoformat() if latest_test.test_date else None
                    
                    # Convert latest test to dict
                    latest_test = {
                        'risk_level': latest_test.risk_level,
                        'risk_probability': latest_test.risk_probability,
                        'confidence': latest_test.confidence,
                        'test_date_str': latest_test.test_date.isoformat() if latest_test.test_date else ''
                    }
                    
                    # Create risk trend data
                    risk_trend = [{
                        'date': test.test_date.strftime('%Y-%m-%d') if test.test_date else '',
                        'risk_probability': test.risk_probability * 100
                    } for test in user_tests]
                
            except Exception as e:
                print(f"Database error in user_dashboard_data: {e}")
        
        return jsonify({
            'total_tests': total_tests,
            'latest_test': latest_test,
            'risk_trend': risk_trend,
            'last_test_date': last_test_date
        })
        
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/user_reports_data')
def user_reports_data():
    """Get user reports data for React frontend"""
    if 'current_user' not in session:
        return jsonify({'error': 'Not authenticated'}), 401
    
    try:
        tests = []
        
        # Try to get user's test data
        if db_manager.is_available():
            try:
                current_user = session['current_user']
                user_tests = db_manager.get_user_tests(current_user)
                
                tests = [{
                    'id': test.id,
                    'age': test.age,
                    'sex': test.sex,
                    'chest_pain_type': test.chest_pain_type,
                    'resting_bp': test.resting_bp,
                    'cholesterol': test.cholesterol,
                    'fasting_bs': test.fasting_bs,
                    'resting_ecg': test.resting_ecg,
                    'max_hr': test.max_hr,
                    'exercise_angina': test.exercise_angina,
                    'oldpeak': test.oldpeak,
                    'st_slope': test.st_slope,
                    'risk_level': test.risk_level,
                    'risk_probability': test.risk_probability,
                    'confidence': test.confidence,
                    'test_date_str': test.test_date.isoformat() if test.test_date else '',
                    'user_name': current_user
                } for test in user_tests]
                
            except Exception as e:
                print(f"Database error in user_reports_data: {e}")
        
        return jsonify({'tests': tests})
        
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/patients_data')
def patients_data():
    """Get patients data for React frontend"""
    if 'current_admin' not in session:
        return jsonify({'error': 'Not authenticated'}), 401
    
    try:
        patients = []
        
        # Try to get patients from database
        if db_manager.is_available():
            try:
                db_patients = db_manager.get_all_patients()
                patients = [{
                    'id': patient.id,
                    'full_name': patient.full_name,
                    'date_of_birth': patient.date_of_birth.isoformat() if patient.date_of_birth else '',
                    'gender': patient.gender,
                    'phone': patient.phone,
                    'email': patient.email,
                    'address': patient.address,
                    'emergency_contact_name': patient.emergency_contact_name,
                    'emergency_contact_phone': patient.emergency_contact_phone,
                    'registration_date': patient.registration_date.isoformat() if hasattr(patient, 'registration_date') and patient.registration_date else ''
                } for patient in db_patients]
                
            except Exception as e:
                print(f"Database error in patients_data: {e}")
        
        return jsonify({'patients': patients})
        
    except Exception as e:
        return jsonify({'error': str(e)}), 500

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
    chest_pain_num = chest_pain_map.get(chest_pain, 3)
    
    fasting_bs_num = 1 if fasting_bs == "Yes" else 0
    
    resting_ecg_map = {
        "Normal": 0,
        "ST-T Wave Abnormality": 1,
        "Left Ventricular Hypertrophy": 2,
        "Atrial Fibrillation": 1,
        "Other Abnormality": 1
    }
    resting_ecg_num = resting_ecg_map.get(resting_ecg, 0)
    
    exercise_angina_num = 1 if exercise_angina == "Yes" else 0
    
    st_slope_map = {
        "Upsloping": 0,
        "Flat": 1,
        "Downsloping": 2
    }
    st_slope_num = st_slope_map.get(st_slope, 0)
    
    return np.array([[
        age, sex_num, chest_pain_num, resting_bp, cholesterol,
        fasting_bs_num, resting_ecg_num, max_hr, exercise_angina_num,
        oldpeak, st_slope_num
    ]])

if __name__ == '__main__':
    # Initialize the predictor
    try:
        if hasattr(predictor, 'initialize_model'):
            predictor.initialize_model()
        elif hasattr(predictor, 'generate_synthetic_data'):
            # Train the model if not already trained
            if not predictor.is_trained:
                predictor.train_model()
        print("Model initialized successfully!")
    except Exception as e:
        print(f"Model initialization failed: {e}")
    
    # Initialize database connection
    try:
        if hasattr(db_manager, 'initialize_connection'):
            db_manager.initialize_connection()
        print("Database connection successful!")
    except Exception as e:
        print(f"Database connection failed: {e}")
        # Exit if database connection fails since we only use real database
        exit(1)
    
    # Run Flask app
    app.run(host='0.0.0.0', port=5000, debug=True)