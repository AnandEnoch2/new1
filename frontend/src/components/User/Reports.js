import React, { useState } from 'react';
import { Container, Row, Col, Card, Table, Button, Modal, Badge } from 'react-bootstrap';
import { useQuery } from '@tanstack/react-query';
import { useToast } from '../../context/ToastContext';
import axios from 'axios';

const UserReports = () => {
  const [selectedTest, setSelectedTest] = useState(null);
  const [showModal, setShowModal] = useState(false);
  const [downloading, setDownloading] = useState(null);
  
  const { success: showSuccess, error: showError } = useToast();

  const { data: reports = [], isLoading } = useQuery({
    queryKey: ['userReports'],
    queryFn: async () => {
      const response = await axios.get('/user_reports_data');
      return response.data.tests || [];
    }
  });

  const handleViewDetails = (test) => {
    setSelectedTest(test);
    setShowModal(true);
  };

  const handleDownloadPDF = async (test) => {
    setDownloading(test.id);
    
    try {
      const pdfData = {
        user_name: test.user_name || 'Patient',
        test_id: test.id,
        age: test.age,
        sex: test.sex,
        chest_pain_type: test.chest_pain_type,
        resting_bp: test.resting_bp,
        cholesterol: test.cholesterol,
        fasting_bs: test.fasting_bs,
        resting_ecg: test.resting_ecg,
        max_hr: test.max_hr,
        exercise_angina: test.exercise_angina,
        oldpeak: test.oldpeak,
        st_slope: test.st_slope,
        risk_probability: test.risk_probability,
        confidence: test.confidence,
        risk_level: test.risk_level,
        test_date: test.test_date_str
      };

      const response = await axios.post('/generate_user_report', pdfData);
      
      if (response.data.success) {
        // Convert base64 to blob and trigger download
        const byteCharacters = atob(response.data.pdf_data);
        const byteNumbers = new Array(byteCharacters.length);
        for (let i = 0; i < byteCharacters.length; i++) {
          byteNumbers[i] = byteCharacters.charCodeAt(i);
        }
        const byteArray = new Uint8Array(byteNumbers);
        const blob = new Blob([byteArray], {type: 'application/octet-stream'});
        
        const url = window.URL.createObjectURL(blob);
        const a = document.createElement('a');
        a.style.display = 'none';
        a.href = url;
        a.download = response.data.filename;
        a.target = '_self';
        document.body.appendChild(a);
        a.click();
        
        setTimeout(() => {
          window.URL.revokeObjectURL(url);
          document.body.removeChild(a);
        }, 100);
        
        showSuccess('Report downloaded successfully!');
      } else {
        showError('Failed to generate report. Please try again.');
      }
    } catch (error) {
      showError('Error downloading report. Please try again.');
    } finally {
      setDownloading(null);
    }
  };

  const getRiskBadgeVariant = (riskLevel) => {
    switch (riskLevel) {
      case 'Low': return 'success';
      case 'Moderate': return 'warning';
      case 'High': return 'danger';
      default: return 'secondary';
    }
  };

  if (isLoading) {
    return (
      <Container fluid className="py-4">
        <div className="d-flex justify-content-center align-items-center" style={{ minHeight: '400px' }}>
          <div className="spinner-custom"></div>
        </div>
      </Container>
    );
  }

  return (
    <Container fluid className="py-4 fade-in">
      <Row className="mb-4">
        <Col>
          <h1 className="h2 mb-3 text-success fw-bold">
            <i className="fas fa-file-medical me-3"></i>
            My Health Reports
          </h1>
          <p className="text-muted">View and download your cardiovascular health assessment reports</p>
        </Col>
      </Row>

      {reports.length > 0 ? (
        <Row>
          <Col>
            <Card className="custom-card">
              <Card.Header className="bg-light border-0 py-3">
                <h5 className="fw-semibold mb-0">
                  <i className="fas fa-history me-2 text-primary"></i>
                  Assessment History ({reports.length} {reports.length === 1 ? 'report' : 'reports'})
                </h5>
              </Card.Header>
              <Card.Body className="p-0">
                <div className="table-responsive">
                  <Table className="table-custom mb-0">
                    <thead>
                      <tr>
                        <th>Date</th>
                        <th>Risk Assessment</th>
                        <th>Key Metrics</th>
                        <th>Actions</th>
                      </tr>
                    </thead>
                    <tbody>
                      {reports.map((test, index) => (
                        <tr key={index}>
                          <td>
                            <div>
                              <div className="fw-semibold">
                                {new Date(test.test_date_str).toLocaleDateString()}
                              </div>
                              <small className="text-muted">
                                {new Date(test.test_date_str).toLocaleTimeString()}
                              </small>
                            </div>
                          </td>
                          <td>
                            <div className="mb-2">
                              <Badge 
                                bg={getRiskBadgeVariant(test.risk_level)}
                                className="badge-custom"
                              >
                                {test.risk_level} Risk
                              </Badge>
                            </div>
                            <div className="small text-muted">
                              <div>Probability: {(test.risk_probability * 100).toFixed(1)}%</div>
                              <div>Confidence: {(test.confidence * 100).toFixed(1)}%</div>
                            </div>
                          </td>
                          <td>
                            <div className="small">
                              <div><strong>Age:</strong> {test.age}</div>
                              <div><strong>BP:</strong> {test.resting_bp} mmHg</div>
                              <div><strong>Cholesterol:</strong> {test.cholesterol} mg/dl</div>
                              <div><strong>Max HR:</strong> {test.max_hr} bpm</div>
                            </div>
                          </td>
                          <td>
                            <div className="d-flex gap-2">
                              <Button
                                size="sm"
                                variant="outline-primary"
                                onClick={() => handleViewDetails(test)}
                              >
                                <i className="fas fa-eye"></i>
                              </Button>
                              <Button
                                size="sm"
                                variant="outline-success"
                                onClick={() => handleDownloadPDF(test)}
                                disabled={downloading === test.id}
                              >
                                {downloading === test.id ? (
                                  <div className="spinner-border spinner-border-sm"></div>
                                ) : (
                                  <i className="fas fa-download"></i>
                                )}
                              </Button>
                            </div>
                          </td>
                        </tr>
                      ))}
                    </tbody>
                  </Table>
                </div>
              </Card.Body>
            </Card>
          </Col>
        </Row>
      ) : (
        <Row>
          <Col>
            <Card className="custom-card text-center p-5">
              <i className="fas fa-chart-line fa-4x text-muted mb-4"></i>
              <h3>No Health Assessments Yet</h3>
              <p className="text-muted mb-4">
                Take your first heart health assessment to start tracking your cardiovascular health.
              </p>
              <Button 
                variant="success" 
                size="lg" 
                className="btn-custom-success"
                href="/user_predict"
              >
                <i className="fas fa-stethoscope me-2"></i>
                Start First Assessment
              </Button>
            </Card>
          </Col>
        </Row>
      )}

      {/* Details Modal */}
      <Modal show={showModal} onHide={() => setShowModal(false)} size="lg">
        <Modal.Header closeButton className="modal-header-custom">
          <Modal.Title className="modal-title-custom">
            <i className="fas fa-file-medical me-2"></i>
            Assessment Details
          </Modal.Title>
        </Modal.Header>
        <Modal.Body>
          {selectedTest && (
            <Row>
              <Col md={6}>
                <h6 className="text-primary mb-3">Assessment Parameters</h6>
                <Table size="sm" className="table-borderless">
                  <tbody>
                    <tr>
                      <td><strong>Age:</strong></td>
                      <td>{selectedTest.age}</td>
                    </tr>
                    <tr>
                      <td><strong>Sex:</strong></td>
                      <td>{selectedTest.sex === 'M' ? 'Male' : 'Female'}</td>
                    </tr>
                    <tr>
                      <td><strong>Chest Pain Type:</strong></td>
                      <td>{selectedTest.chest_pain_type}</td>
                    </tr>
                    <tr>
                      <td><strong>Resting BP:</strong></td>
                      <td>{selectedTest.resting_bp} mmHg</td>
                    </tr>
                    <tr>
                      <td><strong>Cholesterol:</strong></td>
                      <td>{selectedTest.cholesterol} mg/dl</td>
                    </tr>
                    <tr>
                      <td><strong>Fasting Blood Sugar:</strong></td>
                      <td>{selectedTest.fasting_bs === '1' ? 'High' : 'Normal'}</td>
                    </tr>
                    <tr>
                      <td><strong>Resting ECG:</strong></td>
                      <td>{selectedTest.resting_ecg}</td>
                    </tr>
                    <tr>
                      <td><strong>Max Heart Rate:</strong></td>
                      <td>{selectedTest.max_hr}</td>
                    </tr>
                    <tr>
                      <td><strong>Exercise Angina:</strong></td>
                      <td>{selectedTest.exercise_angina === 'Y' ? 'Yes' : 'No'}</td>
                    </tr>
                    <tr>
                      <td><strong>Oldpeak:</strong></td>
                      <td>{selectedTest.oldpeak}</td>
                    </tr>
                    <tr>
                      <td><strong>ST Slope:</strong></td>
                      <td>{selectedTest.st_slope}</td>
                    </tr>
                  </tbody>
                </Table>
              </Col>
              <Col md={6}>
                <h6 className="text-success mb-3">Assessment Results</h6>
                <div className={`alert alert-${getRiskBadgeVariant(selectedTest.risk_level)}`}>
                  <h5 className="alert-heading">
                    <i className={`fas ${
                      selectedTest.risk_level === 'Low' ? 'fa-check-circle' :
                      selectedTest.risk_level === 'Moderate' ? 'fa-exclamation-triangle' : 'fa-exclamation-circle'
                    } me-2`}></i>
                    {selectedTest.risk_level} Risk
                  </h5>
                  <p><strong>Probability:</strong> {(selectedTest.risk_probability * 100).toFixed(1)}%</p>
                  <p><strong>Confidence:</strong> {(selectedTest.confidence * 100).toFixed(1)}%</p>
                  <hr />
                  <p className="mb-0">
                    <strong>Assessment Date:</strong> {new Date(selectedTest.test_date_str).toLocaleDateString()}
                  </p>
                </div>
                
                <div className="mt-3">
                  <h6 className="text-info mb-3">Recommendations</h6>
                  <div className="small">
                    {selectedTest.risk_level === 'Low' && (
                      <div className="alert alert-success">
                        <i className="fas fa-thumbs-up me-2"></i>
                        Continue maintaining a healthy lifestyle with regular exercise and balanced diet.
                      </div>
                    )}
                    {selectedTest.risk_level === 'Moderate' && (
                      <div className="alert alert-warning">
                        <i className="fas fa-exclamation-triangle me-2"></i>
                        Consider lifestyle modifications and regular follow-ups with your healthcare provider.
                      </div>
                    )}
                    {selectedTest.risk_level === 'High' && (
                      <div className="alert alert-danger">
                        <i className="fas fa-exclamation-circle me-2"></i>
                        Please consult with your healthcare provider immediately for further evaluation.
                      </div>
                    )}
                  </div>
                </div>
              </Col>
            </Row>
          )}
        </Modal.Body>
        <Modal.Footer>
          <Button variant="secondary" onClick={() => setShowModal(false)}>
            Close
          </Button>
          <Button 
            variant="success"
            onClick={() => selectedTest && handleDownloadPDF(selectedTest)}
            className="btn-custom-success"
          >
            <i className="fas fa-download me-2"></i>
            Download Report
          </Button>
        </Modal.Footer>
      </Modal>
    </Container>
  );
};

export default UserReports;