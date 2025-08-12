"""
Heart Disease Prevention Information Module
Contains comprehensive information about heart disease prevention, risk factors, and lifestyle recommendations.
"""

PREVENTION_CATEGORIES = {
    "lifestyle": {
        "title": "Lifestyle Modifications",
        "icon": "🏃‍♂️",
        "recommendations": [
            {
                "title": "Regular Physical Activity",
                "description": "Engage in at least 150 minutes of moderate-intensity aerobic activity or 75 minutes of vigorous-intensity aerobic activity per week.",
                "tips": [
                    "Start with 10-15 minutes of walking daily",
                    "Gradually increase duration and intensity",
                    "Include strength training exercises 2 days per week",
                    "Choose activities you enjoy to maintain consistency",
                    "Take stairs instead of elevators when possible"
                ],
                "benefits": "Improves heart function, reduces blood pressure, and helps maintain healthy weight"
            },
            {
                "title": "Stress Management",
                "description": "Chronic stress can contribute to heart disease by raising blood pressure and triggering unhealthy behaviors.",
                "tips": [
                    "Practice deep breathing exercises daily",
                    "Try meditation or mindfulness techniques",
                    "Maintain work-life balance",
                    "Get adequate sleep (7-9 hours per night)",
                    "Consider yoga or tai chi",
                    "Stay connected with family and friends"
                ],
                "benefits": "Reduces blood pressure, improves sleep quality, and promotes overall well-being"
            },
            {
                "title": "Smoking Cessation",
                "description": "Smoking is one of the most significant risk factors for heart disease.",
                "tips": [
                    "Set a quit date and stick to it",
                    "Consider nicotine replacement therapy",
                    "Seek support from healthcare providers",
                    "Avoid triggers and smoking environments",
                    "Replace smoking habits with healthy activities",
                    "Join smoking cessation programs"
                ],
                "benefits": "Reduces risk of heart attack by 50% within one year of quitting"
            }
        ]
    },
    "nutrition": {
        "title": "Heart-Healthy Nutrition",
        "icon": "🥗",
        "recommendations": [
            {
                "title": "Mediterranean Diet",
                "description": "Follow a diet rich in fruits, vegetables, whole grains, lean proteins, and healthy fats.",
                "tips": [
                    "Eat fish at least twice per week",
                    "Choose olive oil over saturated fats",
                    "Include nuts and seeds in your diet",
                    "Consume plenty of colorful fruits and vegetables",
                    "Limit red meat and processed foods",
                    "Choose whole grains over refined grains"
                ],
                "benefits": "Reduces inflammation, improves cholesterol levels, and supports heart health"
            },
            {
                "title": "Sodium Reduction",
                "description": "Limit sodium intake to less than 2,300mg per day (ideally 1,500mg for high blood pressure).",
                "tips": [
                    "Read nutrition labels carefully",
                    "Cook meals at home more often",
                    "Use herbs and spices instead of salt",
                    "Limit processed and packaged foods",
                    "Choose fresh or frozen vegetables over canned",
                    "Rinse canned foods to remove excess sodium"
                ],
                "benefits": "Helps control blood pressure and reduces strain on the heart"
            },
            {
                "title": "Healthy Weight Management",
                "description": "Maintain a healthy BMI (18.5-24.9) through balanced nutrition and regular exercise.",
                "tips": [
                    "Practice portion control",
                    "Eat slowly and mindfully",
                    "Keep a food diary",
                    "Plan healthy meals and snacks",
                    "Stay hydrated with water",
                    "Limit sugary drinks and alcohol"
                ],
                "benefits": "Reduces burden on heart, improves blood pressure, and enhances overall health"
            }
        ]
    },
    "medical": {
        "title": "Medical Management",
        "icon": "🏥",
        "recommendations": [
            {
                "title": "Regular Health Screenings",
                "description": "Monitor key health indicators through regular medical check-ups.",
                "tips": [
                    "Check blood pressure at least annually",
                    "Monitor cholesterol levels every 4-6 years",
                    "Screen for diabetes every 3 years after age 45",
                    "Discuss family history with your doctor",
                    "Keep track of your numbers and trends",
                    "Follow up on abnormal results promptly"
                ],
                "benefits": "Early detection and treatment of risk factors prevents heart disease progression"
            },
            {
                "title": "Medication Adherence",
                "description": "Take prescribed medications as directed by your healthcare provider.",
                "tips": [
                    "Set daily reminders for medications",
                    "Use pill organizers for complex regimens",
                    "Understand the purpose of each medication",
                    "Report side effects to your doctor",
                    "Never stop medications without consulting your doctor",
                    "Keep an updated medication list"
                ],
                "benefits": "Maintains optimal control of blood pressure, cholesterol, and other risk factors"
            },
            {
                "title": "Professional Support",
                "description": "Work with healthcare professionals to develop a comprehensive heart health plan.",
                "tips": [
                    "Establish care with a primary care physician",
                    "Consider consultation with a cardiologist if high risk",
                    "Work with a registered dietitian for nutrition guidance",
                    "Join cardiac rehabilitation programs if recommended",
                    "Participate in support groups",
                    "Communicate openly with your healthcare team"
                ],
                "benefits": "Provides expert guidance and personalized care for optimal heart health"
            }
        ]
    },
    "risk_factors": {
        "title": "Understanding Risk Factors",
        "icon": "⚠️",
        "recommendations": [
            {
                "title": "Modifiable Risk Factors",
                "description": "Risk factors you can control through lifestyle changes and medical treatment.",
                "tips": [
                    "High blood pressure (>130/80 mmHg)",
                    "High cholesterol (LDL >100 mg/dL)",
                    "Smoking and tobacco use",
                    "Physical inactivity",
                    "Obesity (BMI >30)",
                    "Diabetes and prediabetes",
                    "Unhealthy diet",
                    "Excessive alcohol consumption"
                ],
                "benefits": "Focusing on modifiable risk factors can significantly reduce heart disease risk"
            },
            {
                "title": "Non-Modifiable Risk Factors",
                "description": "Risk factors you cannot change but should be aware of for monitoring.",
                "tips": [
                    "Age (men >45, women >55)",
                    "Gender (men at higher risk)",
                    "Family history of heart disease",
                    "Previous heart attack or stroke",
                    "Genetic factors",
                    "Race and ethnicity"
                ],
                "benefits": "Understanding these factors helps guide more intensive prevention strategies"
            }
        ]
    }
}

WARNING_SIGNS = {
    "emergency": {
        "title": "🚨 Emergency Signs - Call 911",
        "description": "These symptoms require immediate medical attention. Do not drive yourself - call 911 or have someone else drive you to the emergency room.",
        "signs": [
            {
                "symptom": "Chest pain or pressure",
                "description": "Crushing, squeezing, or burning pain in chest lasting more than a few minutes or comes and goes"
            },
            {
                "symptom": "Pain radiating to other areas",
                "description": "Pain or discomfort spreading to arms, back, neck, jaw, teeth, or upper abdomen"
            },
            {
                "symptom": "Severe shortness of breath",
                "description": "Sudden, severe difficulty breathing with or without chest discomfort"
            },
            {
                "symptom": "Loss of consciousness",
                "description": "Fainting, near-fainting, or sudden dizziness with chest pain"
            },
            {
                "symptom": "Cold sweats with chest pain",
                "description": "Breaking out in a cold sweat accompanied by nausea, vomiting, or chest discomfort"
            },
            {
                "symptom": "Cardiac arrest symptoms",
                "description": "Sudden collapse, no pulse, not breathing, or loss of consciousness"
            },
            {
                "symptom": "Stroke-like symptoms",
                "description": "Sudden severe headache, numbness, weakness, confusion, or trouble speaking"
            }
        ],
        "note": "Women may experience different symptoms including unusual fatigue, nausea, or back pain without typical chest pain."
    },
    "warning": {
        "title": "⚡ Warning Signs - Contact Doctor",
        "description": "These symptoms suggest possible heart problems and should be evaluated by your healthcare provider within 24-48 hours.",
        "signs": [
            {
                "symptom": "Unusual fatigue",
                "description": "Extreme tiredness or weakness that is new or much worse than usual, especially in women"
            },
            {
                "symptom": "Swelling (edema)",
                "description": "Swelling in legs, ankles, feet, or sudden weight gain (2-3 pounds overnight)"
            },
            {
                "symptom": "Heart rhythm changes",
                "description": "Rapid, slow, or irregular heartbeat, palpitations, or fluttering in chest"
            },
            {
                "symptom": "Persistent cough",
                "description": "Cough that produces white or pink blood-tinged mucus, especially when lying down"
            },
            {
                "symptom": "Exercise intolerance",
                "description": "New or worsening shortness of breath during normal activities or exercise"
            },
            {
                "symptom": "Chest discomfort patterns",
                "description": "Recurring mild chest pain, pressure, or discomfort, especially with activity"
            },
            {
                "symptom": "Sleep disturbances",
                "description": "Waking up short of breath or unable to sleep lying flat"
            },
            {
                "symptom": "Digestive symptoms",
                "description": "Persistent heartburn, nausea, or indigestion not related to food"
            }
        ],
        "note": "Heart disease symptoms can vary significantly between individuals. Trust your instincts - if something feels wrong, seek medical evaluation."
    }
}

MYTHS_AND_FACTS = [
    {
        "myth": "Heart disease only affects older men",
        "fact": "Heart disease affects people of all ages and genders. It's the leading cause of death for both men and women."
    },
    {
        "myth": "If you have no symptoms, you don't have heart disease",
        "fact": "Heart disease can be silent. Many people have no symptoms until they have a heart attack."
    },
    {
        "myth": "Taking supplements can replace a healthy diet",
        "fact": "Supplements cannot replace the benefits of a balanced, heart-healthy diet rich in whole foods."
    },
    {
        "myth": "You can't exercise if you have heart disease",
        "fact": "Most people with heart disease benefit from regular, appropriate exercise under medical supervision."
    },
    {
        "myth": "Heart disease is inevitable if it runs in your family",
        "fact": "While family history increases risk, lifestyle changes can significantly reduce your chances of developing heart disease."
    }
]

def get_prevention_info():
    """Return all prevention information"""
    return {
        "categories": PREVENTION_CATEGORIES,
        "warning_signs": WARNING_SIGNS,
        "myths_facts": MYTHS_AND_FACTS
    }

def get_risk_level_recommendations(risk_level):
    """Get specific recommendations based on risk level"""
    if risk_level.lower() in ['high', 'very high']:
        return {
            "priority": "high",
            "immediate_actions": [
                "Schedule appointment with cardiologist within 1-2 weeks",
                "Start or intensify medication as prescribed",
                "Begin supervised exercise program",
                "Implement strict dietary changes",
                "Monitor blood pressure daily"
            ],
            "lifestyle_focus": "Aggressive lifestyle modifications with medical supervision"
        }
    elif risk_level.lower() == 'moderate':
        return {
            "priority": "moderate",
            "immediate_actions": [
                "Schedule follow-up with primary care physician",
                "Begin heart-healthy diet modifications",
                "Start regular exercise routine",
                "Monitor risk factors monthly",
                "Consider stress reduction techniques"
            ],
            "lifestyle_focus": "Consistent lifestyle improvements with regular monitoring"
        }
    else:  # Low risk
        return {
            "priority": "preventive",
            "immediate_actions": [
                "Maintain current healthy habits",
                "Schedule annual health screenings",
                "Continue regular exercise routine",
                "Follow heart-healthy diet",
                "Stay aware of risk factors"
            ],
            "lifestyle_focus": "Maintain healthy lifestyle for continued prevention"
        }