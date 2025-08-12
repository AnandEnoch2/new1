import pandas as pd
import numpy as np
from sklearn.ensemble import RandomForestClassifier
from sklearn.model_selection import train_test_split, cross_val_score
from sklearn.preprocessing import StandardScaler
from sklearn.metrics import accuracy_score, precision_score, recall_score, f1_score, confusion_matrix
import pickle
import os

class HeartDiseasePredictor:
    def __init__(self):
        self.model = RandomForestClassifier(
            n_estimators=100,
            random_state=42,
            max_depth=10,
            min_samples_split=5,
            min_samples_leaf=2
        )
        self.scaler = StandardScaler()
        self.is_trained = False
        self.X_train = None
        self.X_test = None
        self.y_train = None
        self.y_test = None
        self.feature_importance = None
    
    def generate_synthetic_data(self):
        """Generate synthetic heart disease data for training"""
        np.random.seed(42)
        
        # Generate 1000 samples
        n_samples = 1000
        
        # Age: 25-80 years, higher age increases risk
        age = np.random.normal(50, 15, n_samples)
        age = np.clip(age, 25, 80)
        
        # Sex: 0=Female, 1=Male (males have higher risk)
        sex = np.random.binomial(1, 0.6, n_samples)
        
        # Chest Pain Type: 0-3 (higher values indicate lower risk)
        chest_pain = np.random.choice([0, 1, 2, 3], n_samples, p=[0.2, 0.3, 0.3, 0.2])
        
        # Resting Blood Pressure: 90-200 mmHg
        resting_bp = np.random.normal(130, 20, n_samples)
        resting_bp = np.clip(resting_bp, 90, 200)
        
        # Cholesterol: 100-400 mg/dl
        cholesterol = np.random.normal(240, 50, n_samples)
        cholesterol = np.clip(cholesterol, 100, 400)
        
        # Fasting Blood Sugar: 0=No, 1=Yes
        fasting_bs = np.random.binomial(1, 0.15, n_samples)
        
        # Resting ECG: 0=Normal, 1=ST-T abnormality, 2=LV hypertrophy
        resting_ecg = np.random.choice([0, 1, 2], n_samples, p=[0.6, 0.3, 0.1])
        
        # Maximum Heart Rate: 80-200 bpm
        max_hr = np.random.normal(150, 25, n_samples)
        max_hr = np.clip(max_hr, 80, 200)
        
        # Exercise Induced Angina: 0=No, 1=Yes
        exercise_angina = np.random.binomial(1, 0.3, n_samples)
        
        # ST Depression: 0-6
        oldpeak = np.random.exponential(1, n_samples)
        oldpeak = np.clip(oldpeak, 0, 6)
        
        # ST Slope: 0=Up, 1=Flat, 2=Down
        st_slope = np.random.choice([0, 1, 2], n_samples, p=[0.4, 0.4, 0.2])
        
        # Create target variable based on risk factors
        risk_score = (
            (age - 25) / 55 * 0.2 +  # Age factor
            sex * 0.15 +  # Male factor
            (3 - chest_pain) / 3 * 0.15 +  # Chest pain factor (inverted)
            (resting_bp - 90) / 110 * 0.1 +  # BP factor
            (cholesterol - 100) / 300 * 0.1 +  # Cholesterol factor
            fasting_bs * 0.05 +  # Fasting BS factor
            resting_ecg / 2 * 0.1 +  # ECG factor
            (200 - max_hr) / 120 * 0.15 +  # Max HR factor (inverted)
            exercise_angina * 0.2 +  # Exercise angina factor
            oldpeak / 6 * 0.15 +  # Oldpeak factor
            st_slope / 2 * 0.1  # ST slope factor
        )
        
        # Add some noise and convert to binary
        risk_score += np.random.normal(0, 0.1, n_samples)
        target = (risk_score > 0.5).astype(int)
        
        # Create DataFrame
        data = pd.DataFrame({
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
            'target': target
        })
        
        return data
    
    def load_data(self):
        """Load heart disease data"""
        # Try to load from CSV file, if not available generate synthetic data
        try:
            if os.path.exists('data/heart_disease_data.csv'):
                data = pd.read_csv('data/heart_disease_data.csv')
            else:
                data = self.generate_synthetic_data()
                # Save generated data for consistency
                os.makedirs('data', exist_ok=True)
                data.to_csv('data/heart_disease_data.csv', index=False)
        except Exception as e:
            print(f"Error loading data: {e}")
            data = self.generate_synthetic_data()
        
        return data
    
    def train_model(self):
        """Train the heart disease prediction model"""
        try:
            # Load data
            data = self.load_data()
            
            # Separate features and target
            X = data.drop('target', axis=1)
            y = data['target']
            
            # Split data
            self.X_train, self.X_test, self.y_train, self.y_test = train_test_split(
                X, y, test_size=0.2, random_state=42, stratify=y
            )
            
            # Scale features
            self.X_train_scaled = self.scaler.fit_transform(self.X_train)
            self.X_test_scaled = self.scaler.transform(self.X_test)
            
            # Train model
            self.model.fit(self.X_train_scaled, self.y_train)
            
            # Store feature importance
            self.feature_importance = self.model.feature_importances_
            
            self.is_trained = True
            
            print("Model trained successfully!")
            print(f"Training accuracy: {self.model.score(self.X_train_scaled, self.y_train):.3f}")
            print(f"Test accuracy: {self.model.score(self.X_test_scaled, self.y_test):.3f}")
            
        except Exception as e:
            print(f"Error training model: {e}")
            raise e
    
    def predict(self, input_data):
        """Make prediction on input data"""
        if not self.is_trained:
            raise Exception("Model is not trained yet. Please train the model first.")
        
        try:
            # Scale input data
            input_scaled = self.scaler.transform(input_data)
            
            # Make prediction
            prediction = self.model.predict(input_scaled)
            probability = self.model.predict_proba(input_scaled)
            
            return prediction[0], probability
            
        except Exception as e:
            raise Exception(f"Error making prediction: {e}")
    
    def get_model_metrics(self):
        """Get model performance metrics"""
        if not self.is_trained:
            raise Exception("Model is not trained yet.")
        
        # Make predictions on test set
        y_pred = self.model.predict(self.X_test_scaled)
        
        metrics = {
            'accuracy': accuracy_score(self.y_test, y_pred),
            'precision': precision_score(self.y_test, y_pred),
            'recall': recall_score(self.y_test, y_pred),
            'f1': f1_score(self.y_test, y_pred)
        }
        
        return metrics
    
    def get_feature_importance(self):
        """Get feature importance scores"""
        if not self.is_trained:
            raise Exception("Model is not trained yet.")
        
        return self.feature_importance
    
    def get_confusion_matrix(self):
        """Get confusion matrix"""
        if not self.is_trained:
            raise Exception("Model is not trained yet.")
        
        y_pred = self.model.predict(self.X_test_scaled)
        return confusion_matrix(self.y_test, y_pred)
    
    def cross_validate(self, cv_folds=5):
        """Perform cross-validation"""
        if not self.is_trained:
            raise Exception("Model is not trained yet.")
        
        # Use the training data for cross-validation
        cv_scores = cross_val_score(
            self.model, self.X_train_scaled, self.y_train, 
            cv=cv_folds, scoring='accuracy'
        )
        
        return {
            'mean_cv_score': cv_scores.mean(),
            'std_cv_score': cv_scores.std(),
            'cv_scores': cv_scores
        }
