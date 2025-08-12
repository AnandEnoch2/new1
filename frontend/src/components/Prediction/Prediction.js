import React, { useState } from 'react';
import { Container, Row, Col, Card, Form, Button, Alert, Modal } from 'react-bootstrap';
import { useAuth } from '../../context/AuthContext';
import { useToast } from '../../context/ToastContext';
import axios from 'axios';

const Prediction = ({ isUserMode = false }) => {
  const [formData, setFormData] = useState({
    age: '',
    sex: '',
    chest_pain_type: '',
    resting_bp: '',
    cholesterol: '',
    fasting_bs: '',
    resting_ecg: '',
    max_hr: '',
    exercise_angina: '',
    oldpeak: '',
    st_slope: ''
  });
  
  const [currentTab, setCurrentTab] = useState(0);
  const [loading, setLoading] = useState(false);
  const [result, setResult] = useState(null);
  const [showResult, setShowResult] = useState(false);
  
  const { isAdmin } = useAuth();
  const { success: showSuccess, error: showError } = useToast();

  const tabs = [
    { name: 'Demographics', icon: 'fas fa-user' },
    { name: 'Symptoms', icon: 'fas fa-heartbeat' },
    { name: 'Vital Signs', icon: 'fas fa-thermometer-half' },
    { name: 'Laboratory', icon: 'fas fa-flask' },
    { name: 'Review', icon: 'fas fa-check-circle' }
  ];

  const handleChange = (e) => {
    setFormData({
      ...formData,
      [e.target.name]: e.target.value
    });
  };

  const handleSubmit = async (e) => {
    e.preventDefault();
    setLoading(true);

    try {
      const endpoint = isUserMode ? '/user_predict' : '/predict';
      const response = await axios.post(endpoint, formData);
      
      if (response.data.success || response.status === 200) {
        setResult(response.data);
        setShowResult(true);
        showSuccess('Assessment completed successfully!');
      } else {
        showError('Failed to complete assessment. Please try again.');
      }
    } catch (error) {
      showError('An error occurred during assessment. Please check your inputs and try again.');
    } finally {
      setLoading(false);
    }
  };

  const nextTab = () => {
    if (currentTab < tabs.length - 1) {
      setCurrentTab(currentTab + 1);
    }
  };

  const prevTab = () => {
    if (currentTab > 0) {
      setCurrentTab(currentTab - 1);
    }
  };

  const renderTabContent = () => {
    switch (currentTab) {
      case 0: // Demographics
        return (
          <div className="fade-in">
            <h5 className="mb-4 text-primary fw-semibold">
              <i className="fas fa-user me-2"></i>Basic Information
            </h5>
            <Row>
              <Col md={6}>
                <Form.Group className="mb-3">
                  <Form.Label className="form-label-custom">Age</Form.Label>
                  <Form.Control
                    type="number"
                    name="age"
                    value={formData.age}
                    onChange={handleChange}
                    className="form-control-custom"
                    placeholder="Enter age"
                    min="1"
                    max="120"
                    required
                  />
                </Form.Group>
              </Col>
              <Col md={6}>
                <Form.Group className="mb-3">
                  <Form.Label className="form-label-custom">Sex</Form.Label>
                  <Form.Select
                    name="sex"
                    value={formData.sex}
                    onChange={handleChange}
                    className="form-control-custom"
                    required
                  >
                    <option value="">Select sex</option>
                    <option value="Male">Male</option>
                    <option value="Female">Female</option>
                  </Form.Select>
                </Form.Group>
              </Col>
            </Row>
          </div>
        );

      case 1: // Symptoms
        return (
          <div className="fade-in">
            <h5 className="mb-4 text-primary fw-semibold">
              <i className="fas fa-heartbeat me-2"></i>Symptoms & Pain Assessment
            </h5>
            <Row>
              <Col md={6}>
                <Form.Group className="mb-3">
                  <Form.Label className="form-label-custom">Chest Pain Type</Form.Label>
                  <Form.Select
                    name="chest_pain_type"
                    value={formData.chest_pain_type}
                    onChange={handleChange}
                    className="form-control-custom"
                    required
                  >
                    <option value="">Select chest pain type</option>
                    <option value="Typical Angina">Typical Angina</option>
                    <option value="Atypical Angina">Atypical Angina</option>
                    <option value="Non-anginal Pain">Non-anginal Pain</option>
                    <option value="Asymptomatic">Asymptomatic</option>
                  </Form.Select>
                </Form.Group>
              </Col>
              <Col md={6}>
                <Form.Group className="mb-3">
                  <Form.Label className="form-label-custom">Exercise Induced Angina</Form.Label>
                  <Form.Select
                    name="exercise_angina"
                    value={formData.exercise_angina}
                    onChange={handleChange}
                    className="form-control-custom"
                    required
                  >
                    <option value="">Select option</option>
                    <option value="Yes">Yes</option>
                    <option value="No">No</option>
                  </Form.Select>
                </Form.Group>
              </Col>
            </Row>
          </div>
        );

      case 2: // Vital Signs
        return (
          <div className="fade-in">
            <h5 className="mb-4 text-primary fw-semibold">
              <i className="fas fa-thermometer-half me-2"></i>Vital Signs
            </h5>
            <Row>
              <Col md={6}>
                <Form.Group className="mb-3">
                  <Form.Label className="form-label-custom">Resting Blood Pressure (mmHg)</Form.Label>
                  <Form.Control
                    type="number"
                    name="resting_bp"
                    value={formData.resting_bp}
                    onChange={handleChange}
                    className="form-control-custom"
                    placeholder="e.g., 120"
                    min="80"
                    max="200"
                    required
                  />
                </Form.Group>
              </Col>
              <Col md={6}>
                <Form.Group className="mb-3">
                  <Form.Label className="form-label-custom">Maximum Heart Rate</Form.Label>
                  <Form.Control
                    type="number"
                    name="max_hr"
                    value={formData.max_hr}
                    onChange={handleChange}
                    className="form-control-custom"
                    placeholder="e.g., 150"
                    min="60"
                    max="220"
                    required
                  />
                </Form.Group>
              </Col>
            </Row>
            <Row>
              <Col md={6}>
                <Form.Group className="mb-3">
                  <Form.Label className="form-label-custom">Oldpeak (ST Depression)</Form.Label>
                  <Form.Control
                    type="number"
                    step="0.1"
                    name="oldpeak"
                    value={formData.oldpeak}
                    onChange={handleChange}
                    className="form-control-custom"
                    placeholder="e.g., 1.0"
                    min="0"
                    max="10"
                    required
                  />
                </Form.Group>
              </Col>
              <Col md={6}>
                <Form.Group className="mb-3">
                  <Form.Label className="form-label-custom">ST Slope</Form.Label>
                  <Form.Select
                    name="st_slope"
                    value={formData.st_slope}
                    onChange={handleChange}
                    className="form-control-custom"
                    required
                  >
                    <option value="">Select ST slope</option>
                    <option value="Upsloping">Upsloping</option>
                    <option value="Flat">Flat</option>
                    <option value="Downsloping">Downsloping</option>
                  </Form.Select>
                </Form.Group>
              </Col>
            </Row>
          </div>
        );

      case 3: // Laboratory
        return (
          <div className="fade-in">
            <h5 className="mb-4 text-primary fw-semibold">
              <i className="fas fa-flask me-2"></i>Laboratory Tests
            </h5>
            <Row>
              <Col md={6}>
                <Form.Group className="mb-3">
                  <Form.Label className="form-label-custom">Cholesterol (mg/dl)</Form.Label>
                  <Form.Control
                    type="number"
                    name="cholesterol"
                    value={formData.cholesterol}
                    onChange={handleChange}
                    className="form-control-custom"
                    placeholder="e.g., 200"
                    min="100"
                    max="600"
                    required
                  />
                </Form.Group>
              </Col>
              <Col md={6}>
                <Form.Group className="mb-3">
                  <Form.Label className="form-label-custom">Fasting Blood Sugar > 120 mg/dl</Form.Label>
                  <Form.Select
                    name="fasting_bs"
                    value={formData.fasting_bs}
                    onChange={handleChange}
                    className="form-control-custom"
                    required
                  >
                    <option value="">Select option</option>
                    <option value="Yes">Yes (> 120 mg/dl)</option>
                    <option value="No">No (≤ 120 mg/dl)</option>
                  </Form.Select>
                </Form.Group>
              </Col>
            </Row>
            <Row>
              <Col md={12}>
                <Form.Group className="mb-3">
                  <Form.Label className="form-label-custom">Resting ECG Results</Form.Label>
                  <Form.Select
                    name="resting_ecg"
                    value={formData.resting_ecg}
                    onChange={handleChange}
                    className="form-control-custom"
                    required
                  >
                    <option value="">Select ECG result</option>
                    <option value="Normal">Normal</option>
                    <option value="ST-T Wave Abnormality">ST-T Wave Abnormality</option>
                    <option value="Left Ventricular Hypertrophy">Left Ventricular Hypertrophy</option>
                  </Form.Select>
                </Form.Group>
              </Col>
            </Row>
          </div>
        );

      case 4: // Review
        return (
          <div className="fade-in">
            <h5 className="mb-4 text-primary fw-semibold">
              <i className="fas fa-check-circle me-2"></i>Review Assessment
            </h5>
            <div className="row">
              <div className="col-md-6">
                <Card className="mb-3 border-0 bg-light">
                  <Card.Body>
                    <h6 className="text-primary mb-3">Demographics</h6>
                    <p><strong>Age:</strong> {formData.age} years</p>
                    <p><strong>Sex:</strong> {formData.sex}</p>
                  </Card.Body>
                </Card>
                <Card className="mb-3 border-0 bg-light">
                  <Card.Body>
                    <h6 className="text-primary mb-3">Symptoms</h6>
                    <p><strong>Chest Pain:</strong> {formData.chest_pain_type}</p>
                    <p><strong>Exercise Angina:</strong> {formData.exercise_angina}</p>
                  </Card.Body>
                </Card>
              </div>
              <div className="col-md-6">
                <Card className="mb-3 border-0 bg-light">
                  <Card.Body>
                    <h6 className="text-primary mb-3">Vital Signs</h6>
                    <p><strong>Blood Pressure:</strong> {formData.resting_bp} mmHg</p>
                    <p><strong>Max Heart Rate:</strong> {formData.max_hr} bpm</p>
                    <p><strong>Oldpeak:</strong> {formData.oldpeak}</p>
                    <p><strong>ST Slope:</strong> {formData.st_slope}</p>
                  </Card.Body>
                </Card>
                <Card className="mb-3 border-0 bg-light">
                  <Card.Body>
                    <h6 className="text-primary mb-3">Laboratory</h6>
                    <p><strong>Cholesterol:</strong> {formData.cholesterol} mg/dl</p>
                    <p><strong>Fasting Blood Sugar:</strong> {formData.fasting_bs}</p>
                    <p><strong>Resting ECG:</strong> {formData.resting_ecg}</p>
                  </Card.Body>
                </Card>
              </div>
            </div>
          </div>
        );

      default:
        return null;
    }
  };

  return (
    <Container fluid className="py-4 fade-in">
      <Row className="mb-4">
        <Col>
          <h1 className="h2 mb-3 text-primary fw-bold">
            <i className="fas fa-stethoscope me-3"></i>
            {isUserMode ? 'Heart Health Assessment' : 'Patient Assessment'}
          </h1>
          <p className="text-muted">
            {isUserMode 
              ? 'Complete your comprehensive heart health evaluation' 
              : 'Conduct a comprehensive cardiovascular risk assessment'
            }
          </p>
        </Col>
      </Row>

      <Row>
        <Col lg={3} className="mb-4">
          <Card className="custom-card">
            <Card.Body className="p-0">
              <div className="nav flex-column nav-pills">
                {tabs.map((tab, index) => (
                  <button
                    key={index}
                    className={`nav-link text-start border-0 rounded-0 ${
                      currentTab === index ? 'active bg-primary text-white' : 'text-muted'
                    }`}
                    onClick={() => setCurrentTab(index)}
                    type="button"
                  >
                    <i className={`${tab.icon} me-2`}></i>
                    {tab.name}
                    {currentTab > index && (
                      <i className="fas fa-check-circle float-end text-success"></i>
                    )}
                  </button>
                ))}
              </div>
            </Card.Body>
          </Card>
        </Col>

        <Col lg={9}>
          <Card className="custom-card">
            <Card.Body className="p-4">
              <Form onSubmit={handleSubmit}>
                {renderTabContent()}

                <div className="d-flex justify-content-between mt-4 pt-3 border-top">
                  <Button
                    variant="outline-secondary"
                    onClick={prevTab}
                    disabled={currentTab === 0}
                  >
                    <i className="fas fa-arrow-left me-2"></i>Previous
                  </Button>

                  {currentTab < tabs.length - 1 ? (
                    <Button
                      variant="primary"
                      onClick={nextTab}
                      className="btn-custom-primary"
                    >
                      Next<i className="fas fa-arrow-right ms-2"></i>
                    </Button>
                  ) : (
                    <Button
                      type="submit"
                      className="btn btn-custom-success"
                      disabled={loading}
                    >
                      {loading ? (
                        <>
                          <div className="spinner-border spinner-border-sm me-2"></div>
                          Processing...
                        </>
                      ) : (
                        <>
                          <i className="fas fa-chart-line me-2"></i>
                          Generate Assessment
                        </>
                      )}
                    </Button>
                  )}
                </div>
              </Form>
            </Card.Body>
          </Card>
        </Col>
      </Row>

      {/* Results Modal */}
      <Modal show={showResult} onHide={() => setShowResult(false)} size="lg">
        <Modal.Header closeButton className="modal-header-custom">
          <Modal.Title className="modal-title-custom">
            <i className="fas fa-heartbeat me-2"></i>
            Assessment Results
          </Modal.Title>
        </Modal.Header>
        <Modal.Body>
          {result && (
            <div className="text-center">
              <div className={`stats-icon ${
                result.risk_level === 'Low' ? 'success' :
                result.risk_level === 'Moderate' ? 'warning' : 'danger'
              } mx-auto mb-4`} style={{ width: '80px', height: '80px', fontSize: '2rem' }}>
                <i className={`fas ${
                  result.risk_level === 'Low' ? 'fa-check-circle' :
                  result.risk_level === 'Moderate' ? 'fa-exclamation-triangle' : 'fa-exclamation-circle'
                }`}></i>
              </div>
              
              <h3 className={`fw-bold text-${
                result.risk_level === 'Low' ? 'success' :
                result.risk_level === 'Moderate' ? 'warning' : 'danger'
              }`}>
                {result.risk_level} Risk Level
              </h3>
              
              <p className="lead mb-4">
                Cardiovascular Risk Probability: <strong>{(result.risk_probability * 100).toFixed(1)}%</strong>
              </p>
              
              <div className="alert alert-info">
                <i className="fas fa-info-circle me-2"></i>
                <strong>Confidence Level:</strong> {(result.confidence * 100).toFixed(1)}%
              </div>
            </div>
          )}
        </Modal.Body>
        <Modal.Footer>
          <Button variant="secondary" onClick={() => setShowResult(false)}>
            Close
          </Button>
          <Button variant="primary" className="btn-custom-primary">
            <i className="fas fa-download me-2"></i>
            Download Report
          </Button>
        </Modal.Footer>
      </Modal>
    </Container>
  );
};

export default Prediction;