import React, { useState } from 'react';
import { Container, Row, Col, Card, Table, Button, Modal, Form, Alert } from 'react-bootstrap';
import { useQuery, useMutation, useQueryClient } from '@tanstack/react-query';
import { useToast } from '../../context/ToastContext';
import axios from 'axios';

const PatientManagement = () => {
  const [showAddModal, setShowAddModal] = useState(false);
  const [showEditModal, setShowEditModal] = useState(false);
  const [selectedPatient, setSelectedPatient] = useState(null);
  const [newPatient, setNewPatient] = useState({
    full_name: '',
    date_of_birth: '',
    gender: '',
    phone: '',
    email: '',
    address: '',
    emergency_contact_name: '',
    emergency_contact_phone: ''
  });

  const { success: showSuccess, error: showError } = useToast();
  const queryClient = useQueryClient();

  const { data: patients = [], isLoading } = useQuery({
    queryKey: ['patients'],
    queryFn: async () => {
      const response = await axios.get('/patients_data');
      return response.data.patients || [];
    }
  });

  const addPatientMutation = useMutation({
    mutationFn: async (patientData) => {
      const response = await axios.post('/add_patient', patientData);
      return response.data;
    },
    onSuccess: () => {
      queryClient.invalidateQueries(['patients']);
      setShowAddModal(false);
      setNewPatient({
        full_name: '',
        date_of_birth: '',
        gender: '',
        phone: '',
        email: '',
        address: '',
        emergency_contact_name: '',
        emergency_contact_phone: ''
      });
      showSuccess('Patient added successfully!');
    },
    onError: (error) => {
      showError('Failed to add patient. Please try again.');
    }
  });

  const updatePatientMutation = useMutation({
    mutationFn: async (patientData) => {
      const response = await axios.post(`/edit_patient/${selectedPatient.id}`, patientData);
      return response.data;
    },
    onSuccess: () => {
      queryClient.invalidateQueries(['patients']);
      setShowEditModal(false);
      setSelectedPatient(null);
      showSuccess('Patient updated successfully!');
    },
    onError: (error) => {
      showError('Failed to update patient. Please try again.');
    }
  });

  const handleAddPatient = (e) => {
    e.preventDefault();
    addPatientMutation.mutate(newPatient);
  };

  const handleUpdatePatient = (e) => {
    e.preventDefault();
    updatePatientMutation.mutate(selectedPatient);
  };

  const handleEditClick = (patient) => {
    setSelectedPatient({ ...patient });
    setShowEditModal(true);
  };

  const handleNewPatientChange = (e) => {
    setNewPatient({
      ...newPatient,
      [e.target.name]: e.target.value
    });
  };

  const handleSelectedPatientChange = (e) => {
    setSelectedPatient({
      ...selectedPatient,
      [e.target.name]: e.target.value
    });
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
          <div className="d-flex justify-content-between align-items-center">
            <div>
              <h1 className="h2 mb-3 text-primary fw-bold">
                <i className="fas fa-users me-3"></i>
                Patient Management
              </h1>
              <p className="text-muted">Manage patient records and information</p>
            </div>
            <Button 
              className="btn-custom-primary"
              onClick={() => setShowAddModal(true)}
            >
              <i className="fas fa-plus me-2"></i>
              Add New Patient
            </Button>
          </div>
        </Col>
      </Row>

      <Row>
        <Col>
          <Card className="custom-card">
            <Card.Header className="bg-light border-0 py-3">
              <h5 className="fw-semibold mb-0">
                <i className="fas fa-list me-2 text-info"></i>
                Patient Directory ({patients.length} {patients.length === 1 ? 'patient' : 'patients'})
              </h5>
            </Card.Header>
            <Card.Body className="p-0">
              {patients.length > 0 ? (
                <div className="table-responsive">
                  <Table className="table-custom mb-0">
                    <thead>
                      <tr>
                        <th>Patient</th>
                        <th>Contact Information</th>
                        <th>Emergency Contact</th>
                        <th>Registration Date</th>
                        <th>Actions</th>
                      </tr>
                    </thead>
                    <tbody>
                      {patients.map((patient, index) => (
                        <tr key={index}>
                          <td>
                            <div className="d-flex align-items-center">
                              <div className="stats-icon primary me-3" style={{ width: '40px', height: '40px', fontSize: '1rem' }}>
                                <i className="fas fa-user"></i>
                              </div>
                              <div>
                                <div className="fw-semibold">{patient.full_name}</div>
                                <small className="text-muted">
                                  ID: {patient.id} • {patient.gender} • DOB: {patient.date_of_birth}
                                </small>
                              </div>
                            </div>
                          </td>
                          <td>
                            <div className="small">
                              <div><i className="fas fa-phone me-1 text-success"></i> {patient.phone}</div>
                              <div><i className="fas fa-envelope me-1 text-info"></i> {patient.email}</div>
                              <div><i className="fas fa-map-marker-alt me-1 text-warning"></i> {patient.address}</div>
                            </div>
                          </td>
                          <td>
                            <div className="small">
                              <div className="fw-semibold">{patient.emergency_contact_name}</div>
                              <div><i className="fas fa-phone me-1 text-danger"></i> {patient.emergency_contact_phone}</div>
                            </div>
                          </td>
                          <td>
                            <div className="text-muted small">
                              {patient.registration_date ? new Date(patient.registration_date).toLocaleDateString() : 'N/A'}
                            </div>
                          </td>
                          <td>
                            <div className="d-flex gap-2">
                              <Button
                                size="sm"
                                variant="outline-primary"
                                onClick={() => handleEditClick(patient)}
                              >
                                <i className="fas fa-edit"></i>
                              </Button>
                              <Button
                                size="sm"
                                variant="outline-info"
                                onClick={() => {/* Navigate to patient tests */}}
                              >
                                <i className="fas fa-stethoscope"></i>
                              </Button>
                            </div>
                          </td>
                        </tr>
                      ))}
                    </tbody>
                  </Table>
                </div>
              ) : (
                <div className="text-center py-5">
                  <i className="fas fa-users fa-3x text-muted mb-3"></i>
                  <h5>No Patients Registered</h5>
                  <p className="text-muted">Add your first patient to start managing their health records.</p>
                  <Button 
                    className="btn-custom-primary"
                    onClick={() => setShowAddModal(true)}
                  >
                    <i className="fas fa-plus me-2"></i>
                    Add First Patient
                  </Button>
                </div>
              )}
            </Card.Body>
          </Card>
        </Col>
      </Row>

      {/* Add Patient Modal */}
      <Modal show={showAddModal} onHide={() => setShowAddModal(false)} size="lg">
        <Modal.Header closeButton className="modal-header-custom">
          <Modal.Title className="modal-title-custom">
            <i className="fas fa-user-plus me-2"></i>
            Add New Patient
          </Modal.Title>
        </Modal.Header>
        <Form onSubmit={handleAddPatient}>
          <Modal.Body>
            <Row>
              <Col md={6}>
                <Form.Group className="mb-3">
                  <Form.Label className="form-label-custom">Full Name</Form.Label>
                  <Form.Control
                    type="text"
                    name="full_name"
                    value={newPatient.full_name}
                    onChange={handleNewPatientChange}
                    className="form-control-custom"
                    required
                  />
                </Form.Group>
              </Col>
              <Col md={6}>
                <Form.Group className="mb-3">
                  <Form.Label className="form-label-custom">Date of Birth</Form.Label>
                  <Form.Control
                    type="date"
                    name="date_of_birth"
                    value={newPatient.date_of_birth}
                    onChange={handleNewPatientChange}
                    className="form-control-custom"
                    required
                  />
                </Form.Group>
              </Col>
            </Row>
            <Row>
              <Col md={6}>
                <Form.Group className="mb-3">
                  <Form.Label className="form-label-custom">Gender</Form.Label>
                  <Form.Select
                    name="gender"
                    value={newPatient.gender}
                    onChange={handleNewPatientChange}
                    className="form-control-custom"
                    required
                  >
                    <option value="">Select Gender</option>
                    <option value="Male">Male</option>
                    <option value="Female">Female</option>
                    <option value="Other">Other</option>
                  </Form.Select>
                </Form.Group>
              </Col>
              <Col md={6}>
                <Form.Group className="mb-3">
                  <Form.Label className="form-label-custom">Phone</Form.Label>
                  <Form.Control
                    type="tel"
                    name="phone"
                    value={newPatient.phone}
                    onChange={handleNewPatientChange}
                    className="form-control-custom"
                    required
                  />
                </Form.Group>
              </Col>
            </Row>
            <Row>
              <Col md={6}>
                <Form.Group className="mb-3">
                  <Form.Label className="form-label-custom">Email</Form.Label>
                  <Form.Control
                    type="email"
                    name="email"
                    value={newPatient.email}
                    onChange={handleNewPatientChange}
                    className="form-control-custom"
                    required
                  />
                </Form.Group>
              </Col>
              <Col md={6}>
                <Form.Group className="mb-3">
                  <Form.Label className="form-label-custom">Address</Form.Label>
                  <Form.Control
                    type="text"
                    name="address"
                    value={newPatient.address}
                    onChange={handleNewPatientChange}
                    className="form-control-custom"
                    required
                  />
                </Form.Group>
              </Col>
            </Row>
            <Row>
              <Col md={6}>
                <Form.Group className="mb-3">
                  <Form.Label className="form-label-custom">Emergency Contact Name</Form.Label>
                  <Form.Control
                    type="text"
                    name="emergency_contact_name"
                    value={newPatient.emergency_contact_name}
                    onChange={handleNewPatientChange}
                    className="form-control-custom"
                    required
                  />
                </Form.Group>
              </Col>
              <Col md={6}>
                <Form.Group className="mb-3">
                  <Form.Label className="form-label-custom">Emergency Contact Phone</Form.Label>
                  <Form.Control
                    type="tel"
                    name="emergency_contact_phone"
                    value={newPatient.emergency_contact_phone}
                    onChange={handleNewPatientChange}
                    className="form-control-custom"
                    required
                  />
                </Form.Group>
              </Col>
            </Row>
          </Modal.Body>
          <Modal.Footer>
            <Button variant="secondary" onClick={() => setShowAddModal(false)}>
              Cancel
            </Button>
            <Button 
              type="submit" 
              className="btn-custom-primary"
              disabled={addPatientMutation.isLoading}
            >
              {addPatientMutation.isLoading ? (
                <>
                  <div className="spinner-border spinner-border-sm me-2"></div>
                  Adding...
                </>
              ) : (
                <>
                  <i className="fas fa-save me-2"></i>
                  Add Patient
                </>
              )}
            </Button>
          </Modal.Footer>
        </Form>
      </Modal>

      {/* Edit Patient Modal */}
      <Modal show={showEditModal} onHide={() => setShowEditModal(false)} size="lg">
        <Modal.Header closeButton className="modal-header-custom">
          <Modal.Title className="modal-title-custom">
            <i className="fas fa-edit me-2"></i>
            Edit Patient Information
          </Modal.Title>
        </Modal.Header>
        <Form onSubmit={handleUpdatePatient}>
          <Modal.Body>
            {selectedPatient && (
              <>
                <Row>
                  <Col md={6}>
                    <Form.Group className="mb-3">
                      <Form.Label className="form-label-custom">Full Name</Form.Label>
                      <Form.Control
                        type="text"
                        name="full_name"
                        value={selectedPatient.full_name}
                        onChange={handleSelectedPatientChange}
                        className="form-control-custom"
                        required
                      />
                    </Form.Group>
                  </Col>
                  <Col md={6}>
                    <Form.Group className="mb-3">
                      <Form.Label className="form-label-custom">Date of Birth</Form.Label>
                      <Form.Control
                        type="date"
                        name="date_of_birth"
                        value={selectedPatient.date_of_birth}
                        onChange={handleSelectedPatientChange}
                        className="form-control-custom"
                        required
                      />
                    </Form.Group>
                  </Col>
                </Row>
                <Row>
                  <Col md={6}>
                    <Form.Group className="mb-3">
                      <Form.Label className="form-label-custom">Gender</Form.Label>
                      <Form.Select
                        name="gender"
                        value={selectedPatient.gender}
                        onChange={handleSelectedPatientChange}
                        className="form-control-custom"
                        required
                      >
                        <option value="">Select Gender</option>
                        <option value="Male">Male</option>
                        <option value="Female">Female</option>
                        <option value="Other">Other</option>
                      </Form.Select>
                    </Form.Group>
                  </Col>
                  <Col md={6}>
                    <Form.Group className="mb-3">
                      <Form.Label className="form-label-custom">Phone</Form.Label>
                      <Form.Control
                        type="tel"
                        name="phone"
                        value={selectedPatient.phone}
                        onChange={handleSelectedPatientChange}
                        className="form-control-custom"
                        required
                      />
                    </Form.Group>
                  </Col>
                </Row>
                <Row>
                  <Col md={6}>
                    <Form.Group className="mb-3">
                      <Form.Label className="form-label-custom">Email</Form.Label>
                      <Form.Control
                        type="email"
                        name="email"
                        value={selectedPatient.email}
                        onChange={handleSelectedPatientChange}
                        className="form-control-custom"
                        required
                      />
                    </Form.Group>
                  </Col>
                  <Col md={6}>
                    <Form.Group className="mb-3">
                      <Form.Label className="form-label-custom">Address</Form.Label>
                      <Form.Control
                        type="text"
                        name="address"
                        value={selectedPatient.address}
                        onChange={handleSelectedPatientChange}
                        className="form-control-custom"
                        required
                      />
                    </Form.Group>
                  </Col>
                </Row>
                <Row>
                  <Col md={6}>
                    <Form.Group className="mb-3">
                      <Form.Label className="form-label-custom">Emergency Contact Name</Form.Label>
                      <Form.Control
                        type="text"
                        name="emergency_contact_name"
                        value={selectedPatient.emergency_contact_name}
                        onChange={handleSelectedPatientChange}
                        className="form-control-custom"
                        required
                      />
                    </Form.Group>
                  </Col>
                  <Col md={6}>
                    <Form.Group className="mb-3">
                      <Form.Label className="form-label-custom">Emergency Contact Phone</Form.Label>
                      <Form.Control
                        type="tel"
                        name="emergency_contact_phone"
                        value={selectedPatient.emergency_contact_phone}
                        onChange={handleSelectedPatientChange}
                        className="form-control-custom"
                        required
                      />
                    </Form.Group>
                  </Col>
                </Row>
              </>
            )}
          </Modal.Body>
          <Modal.Footer>
            <Button variant="secondary" onClick={() => setShowEditModal(false)}>
              Cancel
            </Button>
            <Button 
              type="submit" 
              className="btn-custom-primary"
              disabled={updatePatientMutation.isLoading}
            >
              {updatePatientMutation.isLoading ? (
                <>
                  <div className="spinner-border spinner-border-sm me-2"></div>
                  Updating...
                </>
              ) : (
                <>
                  <i className="fas fa-save me-2"></i>
                  Update Patient
                </>
              )}
            </Button>
          </Modal.Footer>
        </Form>
      </Modal>
    </Container>
  );
};

export default PatientManagement;