from reportlab.lib.pagesizes import letter, A4
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.units import inch
from reportlab.lib import colors
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle, PageBreak
from reportlab.platypus.flowables import HRFlowable
from reportlab.lib.enums import TA_CENTER, TA_LEFT, TA_RIGHT
from datetime import datetime
import io

class PDFReportGenerator:
    def __init__(self):
        self.styles = getSampleStyleSheet()
        self.setup_custom_styles()
    
    def setup_custom_styles(self):
        """Setup custom styles for the report"""
        
        # Title style
        self.styles.add(ParagraphStyle(
            name='CustomTitle',
            parent=self.styles['Title'],
            fontSize=24,
            spaceAfter=30,
            alignment=TA_CENTER,
            textColor=colors.darkblue
        ))
        
        # Header style
        self.styles.add(ParagraphStyle(
            name='CustomHeader',
            parent=self.styles['Heading1'],
            fontSize=16,
            spaceAfter=12,
            textColor=colors.darkred,
            borderWidth=1,
            borderColor=colors.darkred,
            borderPadding=5
        ))
        
        # Subheader style
        self.styles.add(ParagraphStyle(
            name='CustomSubHeader',
            parent=self.styles['Heading2'],
            fontSize=14,
            spaceAfter=8,
            textColor=colors.darkblue
        ))
        
        # Risk high style
        self.styles.add(ParagraphStyle(
            name='RiskHigh',
            parent=self.styles['Normal'],
            fontSize=14,
            textColor=colors.red,
            backColor=colors.mistyrose,
            borderWidth=1,
            borderColor=colors.red,
            borderPadding=8,
            alignment=TA_CENTER
        ))
        
        # Risk low style
        self.styles.add(ParagraphStyle(
            name='RiskLow',
            parent=self.styles['Normal'],
            fontSize=14,
            textColor=colors.green,
            backColor=colors.lightgreen,
            borderWidth=1,
            borderColor=colors.green,
            borderPadding=8,
            alignment=TA_CENTER
        ))
    
    def generate_report(self, patient_data, prediction, probability):
        """Generate PDF report for heart disease prediction"""
        
        # Create buffer for PDF
        buffer = io.BytesIO()
        
        # Create document
        doc = SimpleDocTemplate(
            buffer,
            pagesize=A4,
            rightMargin=0.75*inch,
            leftMargin=0.75*inch,
            topMargin=1*inch,
            bottomMargin=1*inch
        )
        
        # Build story (content)
        story = []
        
        # Title
        story.append(Paragraph("Heart Disease Risk Assessment Report", self.styles['CustomTitle']))
        story.append(Spacer(1, 20))
        
        # Report metadata
        report_date = datetime.now().strftime("%B %d, %Y at %I:%M %p")
        story.append(Paragraph(f"<b>Report Generated:</b> {report_date}", self.styles['Normal']))
        story.append(Spacer(1, 20))
        
        # Horizontal line
        story.append(HRFlowable(width="100%", thickness=2, lineCap='round', color=colors.darkblue))
        story.append(Spacer(1, 20))
        
        # Executive Summary
        story.append(Paragraph("Executive Summary", self.styles['CustomHeader']))
        
        risk_percentage = probability[0][1] * 100
        confidence = max(probability[0]) * 100
        
        if prediction == 1:
            risk_text = f"<b>HIGH RISK</b> - The analysis indicates a {risk_percentage:.1f}% probability of heart disease."
            story.append(Paragraph(risk_text, self.styles['RiskHigh']))
        else:
            risk_text = f"<b>LOW RISK</b> - The analysis indicates a {risk_percentage:.1f}% probability of heart disease."
            story.append(Paragraph(risk_text, self.styles['RiskLow']))
        
        story.append(Spacer(1, 10))
        story.append(Paragraph(f"<b>Prediction Confidence:</b> {confidence:.1f}%", self.styles['Normal']))
        story.append(Spacer(1, 20))
        
        # Patient Information Section
        story.append(Paragraph("Patient Information", self.styles['CustomHeader']))
        
        patient_info_data = [
            ['Parameter', 'Value', 'Reference/Notes'],
            ['Patient Name', patient_data.get('patient_name', 'N/A'), 'Full patient name'],
            ['Patient ID', str(patient_data.get('patient_id', 'N/A')), 'Unique patient identifier'],
            ['Age', f"{patient_data['age']} years", 'Risk increases with age'],
            ['Sex', patient_data['sex'], 'Males have higher baseline risk'],
            ['Chest Pain Type', patient_data['chest_pain'], 'Typical angina indicates higher risk'],
        ]
        
        patient_table = Table(patient_info_data, colWidths=[2*inch, 1.5*inch, 3*inch])
        patient_table.setStyle(TableStyle([
            ('BACKGROUND', (0, 0), (-1, 0), colors.darkblue),
            ('TEXTCOLOR', (0, 0), (-1, 0), colors.whitesmoke),
            ('ALIGN', (0, 0), (-1, -1), 'LEFT'),
            ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
            ('FONTSIZE', (0, 0), (-1, 0), 12),
            ('BOTTOMPADDING', (0, 0), (-1, 0), 12),
            ('BACKGROUND', (0, 1), (-1, -1), colors.beige),
            ('GRID', (0, 0), (-1, -1), 1, colors.black),
            ('VALIGN', (0, 0), (-1, -1), 'MIDDLE'),
            ('FONTSIZE', (0, 1), (-1, -1), 10),
        ]))
        
        story.append(patient_table)
        story.append(Spacer(1, 20))
        
        # Vital Signs and Test Results
        story.append(Paragraph("Vital Signs & Test Results", self.styles['CustomHeader']))
        
        # Interpret values
        bp_status = self.interpret_blood_pressure(patient_data['resting_bp'])
        chol_status = self.interpret_cholesterol(patient_data['cholesterol'])
        hr_status = self.interpret_heart_rate(patient_data['max_hr'], patient_data['age'])
        
        vitals_data = [
            ['Test/Measurement', 'Value', 'Status', 'Notes'],
            ['Resting Blood Pressure', f"{patient_data['resting_bp']} mm Hg", bp_status['status'], bp_status['note']],
            ['Total Cholesterol', f"{patient_data['cholesterol']} mg/dL", chol_status['status'], chol_status['note']],
            ['Maximum Heart Rate', f"{patient_data['max_hr']} bpm", hr_status['status'], hr_status['note']],
            ['Fasting Blood Sugar > 120', patient_data['fasting_bs'], 
             'Risk Factor' if patient_data['fasting_bs'] == 'Yes' else 'Normal', 
             'Diabetes indicator'],
            ['Exercise Induced Angina', patient_data['exercise_angina'], 
             'Risk Factor' if patient_data['exercise_angina'] == 'Yes' else 'Normal',
             'Chest pain during exercise'],
            ['Resting ECG', patient_data['resting_ecg'], 
             'Abnormal' if patient_data['resting_ecg'] != 'Normal' else 'Normal',
             'Heart electrical activity'],
            ['ST Depression (Oldpeak)', f"{patient_data['oldpeak']}", 
             'Abnormal' if patient_data['oldpeak'] > 1.0 else 'Normal',
             'Exercise stress test result'],
            ['ST Slope', patient_data['st_slope'], 
             'Risk Factor' if patient_data['st_slope'] == 'Downsloping' else 'Normal',
             'Exercise ECG pattern'],
        ]
        
        vitals_table = Table(vitals_data, colWidths=[1.8*inch, 1.2*inch, 1*inch, 2.5*inch])
        vitals_table.setStyle(TableStyle([
            ('BACKGROUND', (0, 0), (-1, 0), colors.darkblue),
            ('TEXTCOLOR', (0, 0), (-1, 0), colors.whitesmoke),
            ('ALIGN', (0, 0), (-1, -1), 'LEFT'),
            ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
            ('FONTSIZE', (0, 0), (-1, 0), 10),
            ('BOTTOMPADDING', (0, 0), (-1, 0), 12),
            ('BACKGROUND', (0, 1), (-1, -1), colors.beige),
            ('GRID', (0, 0), (-1, -1), 1, colors.black),
            ('VALIGN', (0, 0), (-1, -1), 'MIDDLE'),
            ('FONTSIZE', (0, 1), (-1, -1), 9),
        ]))
        
        story.append(vitals_table)
        story.append(Spacer(1, 20))
        
        # Risk Factors Analysis
        story.append(Paragraph("Risk Factors Analysis", self.styles['CustomHeader']))
        
        risk_factors = self.analyze_risk_factors(patient_data, prediction, probability)
        
        for factor in risk_factors:
            story.append(Paragraph(f"<b>• {factor['name']}:</b> {factor['description']}", 
                                 self.styles['Normal']))
            story.append(Spacer(1, 8))
        
        story.append(Spacer(1, 20))
        
        # Recommendations
        story.append(Paragraph("Recommendations", self.styles['CustomHeader']))
        
        recommendations = self.generate_recommendations(patient_data, prediction, probability)
        
        for rec in recommendations:
            story.append(Paragraph(f"• {rec}", self.styles['Normal']))
            story.append(Spacer(1, 8))
        
        story.append(Spacer(1, 30))
        
        # Disclaimer
        story.append(Paragraph("Important Disclaimer", self.styles['CustomSubHeader']))
        disclaimer_text = """
        This report is generated by an artificial intelligence system for educational and informational 
        purposes only. It should not be used as a substitute for professional medical advice, diagnosis, 
        or treatment. Always seek the advice of your physician or other qualified health provider with 
        any questions you may have regarding a medical condition. Never disregard professional medical 
        advice or delay in seeking it because of something you have read in this report.
        
        The prediction model is trained on historical data and may not account for all individual 
        factors that could influence heart disease risk. This tool should be used as a supplementary 
        resource alongside proper medical evaluation and testing.
        """
        
        story.append(Paragraph(disclaimer_text, self.styles['Normal']))
        
        # Build PDF
        doc.build(story)
        
        # Get PDF data
        buffer.seek(0)
        pdf_data = buffer.getvalue()
        buffer.close()
        
        return pdf_data
    
    def interpret_blood_pressure(self, bp):
        """Interpret blood pressure values"""
        if bp < 120:
            return {'status': 'Normal', 'note': 'Optimal blood pressure'}
        elif bp < 130:
            return {'status': 'Elevated', 'note': 'Above normal, monitor closely'}
        elif bp < 140:
            return {'status': 'Stage 1 HTN', 'note': 'High blood pressure - consult doctor'}
        else:
            return {'status': 'Stage 2 HTN', 'note': 'High blood pressure - requires treatment'}
    
    def interpret_cholesterol(self, cholesterol):
        """Interpret cholesterol values"""
        if cholesterol < 200:
            return {'status': 'Desirable', 'note': 'Low risk for heart disease'}
        elif cholesterol < 240:
            return {'status': 'Borderline', 'note': 'Moderate risk - lifestyle changes needed'}
        else:
            return {'status': 'High', 'note': 'High risk - medical intervention may be needed'}
    
    def interpret_heart_rate(self, max_hr, age):
        """Interpret maximum heart rate"""
        predicted_max = 220 - age
        percentage = (max_hr / predicted_max) * 100
        
        if percentage >= 85:
            return {'status': 'Good', 'note': 'Good cardiovascular fitness'}
        elif percentage >= 70:
            return {'status': 'Fair', 'note': 'Average cardiovascular fitness'}
        else:
            return {'status': 'Poor', 'note': 'Below expected - may indicate poor fitness'}
    
    def analyze_risk_factors(self, patient_data, prediction, probability):
        """Analyze individual risk factors"""
        risk_factors = []
        
        # Age factor
        if patient_data['age'] > 55:
            risk_factors.append({
                'name': 'Advanced Age',
                'description': f"At {patient_data['age']} years, age is a significant risk factor for heart disease."
            })
        
        # Sex factor
        if patient_data['sex'] == 'Male':
            risk_factors.append({
                'name': 'Male Sex',
                'description': 'Males have a higher baseline risk of heart disease, especially after age 45.'
            })
        
        # Blood pressure
        if patient_data['resting_bp'] > 140:
            risk_factors.append({
                'name': 'High Blood Pressure',
                'description': f"Blood pressure of {patient_data['resting_bp']} mm Hg is in the hypertensive range."
            })
        
        # Cholesterol
        if patient_data['cholesterol'] > 240:
            risk_factors.append({
                'name': 'High Cholesterol',
                'description': f"Cholesterol level of {patient_data['cholesterol']} mg/dL is above recommended levels."
            })
        
        # Chest pain
        if patient_data['chest_pain'] == 'Typical Angina':
            risk_factors.append({
                'name': 'Typical Angina',
                'description': 'Typical angina symptoms indicate potential coronary artery disease.'
            })
        
        # Exercise angina
        if patient_data['exercise_angina'] == 'Yes':
            risk_factors.append({
                'name': 'Exercise-Induced Angina',
                'description': 'Chest pain during exercise suggests coronary insufficiency.'
            })
        
        return risk_factors
    
    def generate_recommendations(self, patient_data, prediction, probability):
        """Generate personalized recommendations"""
        recommendations = []
        
        # General recommendations
        recommendations.append("Consult with a cardiologist for comprehensive heart health evaluation")
        recommendations.append("Follow up with your primary care physician to discuss these results")
        
        # Specific recommendations based on risk factors
        if patient_data['resting_bp'] > 130:
            recommendations.append("Monitor blood pressure regularly and consider lifestyle modifications or medication")
        
        if patient_data['cholesterol'] > 200:
            recommendations.append("Consider dietary changes to reduce cholesterol levels and discuss statin therapy with your doctor")
        
        if patient_data['exercise_angina'] == 'Yes':
            recommendations.append("Undergo stress testing or cardiac catheterization as recommended by your physician")
        
        if patient_data['max_hr'] < (220 - patient_data['age']) * 0.7:
            recommendations.append("Consider a supervised exercise program to improve cardiovascular fitness")
        
        # Lifestyle recommendations
        recommendations.append("Maintain a heart-healthy diet rich in fruits, vegetables, and whole grains")
        recommendations.append("Engage in regular physical activity (at least 150 minutes of moderate exercise per week)")
        recommendations.append("Avoid smoking and limit alcohol consumption")
        recommendations.append("Manage stress through relaxation techniques or counseling")
        recommendations.append("Maintain a healthy weight (BMI 18.5-24.9)")
        
        if prediction == 1:
            recommendations.append("Given the high-risk prediction, prioritize immediate medical consultation")
            recommendations.append("Consider more frequent monitoring of cardiovascular risk factors")
        
        return recommendations
