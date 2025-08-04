import React, { useState, useEffect } from 'react';
import SatelliteImagery from './SatelliteImagery';
import {
  Box,
  Card,
  CardContent,
  Typography,
  Button,
  TextField,
  Grid,
  Chip,
  Alert,
  CircularProgress,
  Accordion,
  AccordionSummary,
  AccordionDetails,
  List,
  ListItem,
  ListItemText,
  Divider,
  IconButton,
  Dialog,
  DialogTitle,
  DialogContent,
  DialogActions
} from '@mui/material';
import {
  ExpandMore as ExpandMoreIcon,
  Warning as WarningIcon,
  CheckCircle as CheckCircleIcon,
  Error as ErrorIcon,
  Send as SendIcon,
  LocationOn as LocationIcon,
  Security as SecurityIcon,
  NetworkCheck as NetworkIcon,
  Psychology as PsychologyIcon,
  Satellite as SatelliteIcon
} from '@mui/icons-material';

const AdvancedFeatures = () => {
  const [activeTab, setActiveTab] = useState(0);
  const [loading, setLoading] = useState(false);
  const [results, setResults] = useState({});
  const [error, setError] = useState(null);

  // Form states
  const [misinformationText, setMisinformationText] = useState('');
  const [riskParams, setRiskParams] = useState({
    rainfall: 50,
    humidity: 70,
    temperature: 30,
    wind_speed: 15
  });
  const [sosData, setSosData] = useState({
    user_location: { lat: 40.7128, lng: -74.0060 },
    disaster_type: 'flash_flood',
    user_condition: '',
    panic_level: 'HIGH'
  });
  const [safetyQuestion, setSafetyQuestion] = useState('');
  const [meshNodeData, setMeshNodeData] = useState({
    device_type: 'mobile',
    location: { lat: 40.7128, lng: -74.0060 },
    has_internet: true,
    battery_level: 85
  });

  const tabs = [
    { label: 'AI Misinformation Detection', icon: <SecurityIcon /> },
    { label: 'Offline Risk Prediction', icon: <WarningIcon /> },
    { label: 'SOS Alert System', icon: <SendIcon /> },
    { label: 'Safety Advice Bot', icon: <PsychologyIcon /> },
    { label: 'Smart Beacon Mesh', icon: <NetworkIcon /> },
    { label: 'Satellite Imagery', icon: <SatelliteIcon /> }
  ];

  const analyzeMisinformation = async () => {
    if (!misinformationText.trim()) {
      setError('Please enter text to analyze');
      return;
    }

    setLoading(true);
    setError(null);

    try {
      const response = await fetch('/api/advanced/misinformation/analyze', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ text: misinformationText, source: 'user_input' })
      });

      const data = await response.json();
      setResults(prev => ({ ...prev, misinformation: data }));
    } catch (err) {
      setError('Failed to analyze misinformation');
    } finally {
      setLoading(false);
    }
  };

  const predictRisk = async (disasterType) => {
    setLoading(true);
    setError(null);

    try {
      const endpoint = `/api/advanced/risk/${disasterType}`;
      const response = await fetch(endpoint, {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({
          disaster_type: disasterType,
          parameters: riskParams
        })
      });

      const data = await response.json();
      setResults(prev => ({ ...prev, [disasterType]: data }));
    } catch (err) {
      setError(`Failed to predict ${disasterType} risk`);
    } finally {
      setLoading(false);
    }
  };

  const triggerSOS = async () => {
    setLoading(true);
    setError(null);

    try {
      const response = await fetch('/api/advanced/sos/trigger', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify(sosData)
      });

      const data = await response.json();
      setResults(prev => ({ ...prev, sos: data }));
    } catch (err) {
      setError('Failed to trigger SOS alert');
    } finally {
      setLoading(false);
    }
  };

  const getSafetyAdvice = async () => {
    setLoading(true);
    setError(null);

    try {
      const response = await fetch('/api/advanced/safety/advice', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({
          disaster_type: sosData.disaster_type,
          user_location: sosData.user_location,
          user_condition: sosData.user_condition,
          risk_level: 'HIGH'
        })
      });

      const data = await response.json();
      setResults(prev => ({ ...prev, safety: data }));
    } catch (err) {
      setError('Failed to get safety advice');
    } finally {
      setLoading(false);
    }
  };

  const askSafetyQuestion = async () => {
    if (!safetyQuestion.trim()) {
      setError('Please enter a safety question');
      return;
    }

    setLoading(true);
    setError(null);

    try {
      const response = await fetch('/api/advanced/safety/question', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({
          question: safetyQuestion,
          disaster_type: sosData.disaster_type
        })
      });

      const data = await response.json();
      setResults(prev => ({ ...prev, question: data }));
    } catch (err) {
      setError('Failed to get answer');
    } finally {
      setLoading(false);
    }
  };

  const registerMeshNode = async () => {
    setLoading(true);
    setError(null);

    try {
      const response = await fetch('/api/advanced/mesh/register', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify(meshNodeData)
      });

      const data = await response.json();
      setResults(prev => ({ ...prev, mesh: data }));
    } catch (err) {
      setError('Failed to register mesh node');
    } finally {
      setLoading(false);
    }
  };

  const getMeshStatus = async () => {
    setLoading(true);
    setError(null);

    try {
      const response = await fetch('/api/advanced/mesh/status');
      const data = await response.json();
      setResults(prev => ({ ...prev, meshStatus: data }));
    } catch (err) {
      setError('Failed to get mesh status');
    } finally {
      setLoading(false);
    }
  };

  const renderMisinformationTab = () => (
    <Box>
      <Typography variant="h6" gutterBottom>
        AI-Powered Misinformation Detection
      </Typography>
      <Typography variant="body2" color="text.secondary" paragraph>
        Analyze news, social media posts, and other content for misinformation using advanced AI models.
      </Typography>
      
      <TextField
        fullWidth
        multiline
        rows={4}
        variant="outlined"
        label="Enter text to analyze"
        value={misinformationText}
        onChange={(e) => setMisinformationText(e.target.value)}
        margin="normal"
      />
      
      <Button
        variant="contained"
        onClick={analyzeMisinformation}
        disabled={loading}
        startIcon={loading ? <CircularProgress size={20} /> : <SecurityIcon />}
        sx={{ mt: 2 }}
      >
        Analyze for Misinformation
      </Button>

      {results.misinformation && (
        <Card sx={{ mt: 3 }}>
          <CardContent>
            <Typography variant="h6" gutterBottom>
              Analysis Results
            </Typography>
            <Grid container spacing={2}>
              <Grid item xs={12} md={6}>
                <Typography variant="subtitle2">Classification:</Typography>
                <Chip
                  label={results.misinformation.analysis.classification}
                  color={results.misinformation.analysis.classification === 'FAKE' ? 'error' : 
                         results.misinformation.analysis.classification === 'REAL' ? 'success' : 'warning'}
                  sx={{ mt: 1 }}
                />
              </Grid>
              <Grid item xs={12} md={6}>
                <Typography variant="subtitle2">Confidence:</Typography>
                <Typography variant="body2">
                  {(results.misinformation.analysis.confidence_score * 100).toFixed(1)}%
                </Typography>
              </Grid>
              <Grid item xs={12}>
                <Typography variant="subtitle2">Risk Factors:</Typography>
                <Box sx={{ mt: 1 }}>
                  {results.misinformation.analysis.risk_factors.map((factor, index) => (
                    <Chip key={index} label={factor} size="small" sx={{ mr: 1, mb: 1 }} />
                  ))}
                </Box>
              </Grid>
              <Grid item xs={12}>
                <Typography variant="subtitle2">Correction Suggestion:</Typography>
                <Typography variant="body2" sx={{ mt: 1 }}>
                  {results.misinformation.analysis.correction_suggestion}
                </Typography>
              </Grid>
            </Grid>
          </CardContent>
        </Card>
      )}
    </Box>
  );

  const renderRiskPredictionTab = () => (
    <Box>
      <Typography variant="h6" gutterBottom>
        Offline Disaster Risk Prediction
      </Typography>
      <Typography variant="body2" color="text.secondary" paragraph>
        Predict disaster risks using offline AI models that work without internet connectivity.
      </Typography>

      <Grid container spacing={2} sx={{ mb: 3 }}>
        <Grid item xs={6} md={3}>
          <TextField
            fullWidth
            type="number"
            label="Rainfall (mm)"
            value={riskParams.rainfall}
            onChange={(e) => setRiskParams(prev => ({ ...prev, rainfall: parseFloat(e.target.value) }))}
          />
        </Grid>
        <Grid item xs={6} md={3}>
          <TextField
            fullWidth
            type="number"
            label="Humidity (%)"
            value={riskParams.humidity}
            onChange={(e) => setRiskParams(prev => ({ ...prev, humidity: parseFloat(e.target.value) }))}
          />
        </Grid>
        <Grid item xs={6} md={3}>
          <TextField
            fullWidth
            type="number"
            label="Temperature (°C)"
            value={riskParams.temperature}
            onChange={(e) => setRiskParams(prev => ({ ...prev, temperature: parseFloat(e.target.value) }))}
          />
        </Grid>
        <Grid item xs={6} md={3}>
          <TextField
            fullWidth
            type="number"
            label="Wind Speed (km/h)"
            value={riskParams.wind_speed}
            onChange={(e) => setRiskParams(prev => ({ ...prev, wind_speed: parseFloat(e.target.value) }))}
          />
        </Grid>
      </Grid>

      <Grid container spacing={2}>
        <Grid item xs={12} md={6}>
          <Button
            fullWidth
            variant="outlined"
            onClick={() => predictRisk('flash-flood')}
            disabled={loading}
            startIcon={<WarningIcon />}
          >
            Predict Flash Flood Risk
          </Button>
        </Grid>
        <Grid item xs={12} md={6}>
          <Button
            fullWidth
            variant="outlined"
            onClick={() => predictRisk('heatwave')}
            disabled={loading}
            startIcon={<WarningIcon />}
          >
            Predict Heatwave Risk
          </Button>
        </Grid>
        <Grid item xs={12} md={6}>
          <Button
            fullWidth
            variant="outlined"
            onClick={() => predictRisk('landslide')}
            disabled={loading}
            startIcon={<WarningIcon />}
          >
            Predict Landslide Risk
          </Button>
        </Grid>
        <Grid item xs={12} md={6}>
          <Button
            fullWidth
            variant="outlined"
            onClick={() => predictRisk('wildfire')}
            disabled={loading}
            startIcon={<WarningIcon />}
          >
            Predict Wildfire Risk
          </Button>
        </Grid>
      </Grid>

      {Object.keys(results).some(key => ['flash-flood', 'heatwave', 'landslide', 'wildfire'].includes(key)) && (
        <Box sx={{ mt: 3 }}>
          {['flash-flood', 'heatwave', 'landslide', 'wildfire'].map(disasterType => (
            results[disasterType] && (
              <Card key={disasterType} sx={{ mb: 2 }}>
                <CardContent>
                  <Typography variant="h6" gutterBottom>
                    {disasterType.replace('-', ' ').toUpperCase()} Risk Prediction
                  </Typography>
                  <Grid container spacing={2}>
                    <Grid item xs={6}>
                      <Typography variant="subtitle2">Risk Level:</Typography>
                      <Chip
                        label={results[disasterType].prediction.risk_level}
                        color={results[disasterType].prediction.risk_level === 'HIGH' ? 'error' : 
                               results[disasterType].prediction.risk_level === 'MEDIUM' ? 'warning' : 'success'}
                      />
                    </Grid>
                    <Grid item xs={6}>
                      <Typography variant="subtitle2">Risk Score:</Typography>
                      <Typography variant="body2">
                        {(results[disasterType].prediction.risk_score * 100).toFixed(1)}%
                      </Typography>
                    </Grid>
                    <Grid item xs={12}>
                      <Typography variant="subtitle2">Recommendations:</Typography>
                      <List dense>
                        {results[disasterType].prediction.recommendations.map((rec, index) => (
                          <ListItem key={index}>
                            <ListItemText primary={rec} />
                          </ListItem>
                        ))}
                      </List>
                    </Grid>
                  </Grid>
                </CardContent>
              </Card>
            )
          ))}
        </Box>
      )}
    </Box>
  );

  const renderSOSTab = () => (
    <Box>
      <Typography variant="h6" gutterBottom>
        SOS Alert System
      </Typography>
      <Typography variant="body2" color="text.secondary" paragraph>
        Send emergency alerts to government and rescue contacts when in danger.
      </Typography>

      <Grid container spacing={2} sx={{ mb: 3 }}>
        <Grid item xs={12} md={6}>
          <TextField
            fullWidth
            select
            label="Disaster Type"
            value={sosData.disaster_type}
            onChange={(e) => setSosData(prev => ({ ...prev, disaster_type: e.target.value }))}
            SelectProps={{ native: true }}
          >
            <option value="flash_flood">Flash Flood</option>
            <option value="heatwave">Heatwave</option>
            <option value="landslide">Landslide</option>
            <option value="wildfire">Wildfire</option>
            <option value="earthquake">Earthquake</option>
            <option value="tsunami">Tsunami</option>
          </TextField>
        </Grid>
        <Grid item xs={12} md={6}>
          <TextField
            fullWidth
            select
            label="Panic Level"
            value={sosData.panic_level}
            onChange={(e) => setSosData(prev => ({ ...prev, panic_level: e.target.value }))}
            SelectProps={{ native: true }}
          >
            <option value="LOW">Low</option>
            <option value="MEDIUM">Medium</option>
            <option value="HIGH">High</option>
            <option value="CRITICAL">Critical</option>
          </TextField>
        </Grid>
        <Grid item xs={12}>
          <TextField
            fullWidth
            multiline
            rows={2}
            label="User Condition (optional)"
            value={sosData.user_condition}
            onChange={(e) => setSosData(prev => ({ ...prev, user_condition: e.target.value }))}
            placeholder="e.g., trapped, injured, elderly person needs help"
          />
        </Grid>
      </Grid>

      <Button
        variant="contained"
        color="error"
        onClick={triggerSOS}
        disabled={loading}
        startIcon={loading ? <CircularProgress size={20} /> : <SendIcon />}
        sx={{ mr: 2 }}
      >
        Trigger SOS Alert
      </Button>

      <Button
        variant="outlined"
        onClick={getSafetyAdvice}
        disabled={loading}
        startIcon={<PsychologyIcon />}
      >
        Get Safety Advice
      </Button>

      {results.sos && (
        <Alert severity="success" sx={{ mt: 2 }}>
          SOS alert triggered successfully! Emergency contacts have been notified.
        </Alert>
      )}

      {results.safety && (
        <Card sx={{ mt: 3 }}>
          <CardContent>
            <Typography variant="h6" gutterBottom>
              Safety Advice
            </Typography>
            <Typography variant="body2" paragraph>
              {results.safety.advice.safety_advice}
            </Typography>
            
            <Typography variant="subtitle2" gutterBottom>
              Priority Actions:
            </Typography>
            <List dense>
              {results.safety.advice.priority_actions.map((action, index) => (
                <ListItem key={index}>
                  <ListItemText primary={action} />
                </ListItem>
              ))}
            </List>

            <Typography variant="subtitle2" gutterBottom>
              Safety Checklist:
            </Typography>
            <List dense>
              {results.safety.advice.checklist.map((item, index) => (
                <ListItem key={index}>
                  <ListItemText primary={item} />
                </ListItem>
              ))}
            </List>
          </CardContent>
        </Card>
      )}
    </Box>
  );

  const renderSafetyBotTab = () => (
    <Box>
      <Typography variant="h6" gutterBottom>
        AI Safety Advice Bot
      </Typography>
      <Typography variant="body2" color="text.secondary" paragraph>
        Ask safety questions and get AI-generated advice for emergency situations.
      </Typography>

      <TextField
        fullWidth
        multiline
        rows={3}
        variant="outlined"
        label="Ask a safety question"
        value={safetyQuestion}
        onChange={(e) => setSafetyQuestion(e.target.value)}
        margin="normal"
        placeholder="e.g., What should I do if floodwater rises? How do I prepare for a heatwave?"
      />
      
      <Button
        variant="contained"
        onClick={askSafetyQuestion}
        disabled={loading}
        startIcon={loading ? <CircularProgress size={20} /> : <PsychologyIcon />}
        sx={{ mt: 2 }}
      >
        Ask Question
      </Button>

      {results.question && (
        <Card sx={{ mt: 3 }}>
          <CardContent>
            <Typography variant="h6" gutterBottom>
              AI Response
            </Typography>
            <Typography variant="body2" paragraph>
              {results.question.answer.answer}
            </Typography>
            
            <Typography variant="subtitle2" gutterBottom>
              Recommended Actions:
            </Typography>
            <Box>
              {results.question.answer.recommended_actions.map((action, index) => (
                <Chip key={index} label={action} size="small" sx={{ mr: 1, mb: 1 }} />
              ))}
            </Box>
          </CardContent>
        </Card>
      )}
    </Box>
  );

  const renderMeshTab = () => (
    <Box>
      <Typography variant="h6" gutterBottom>
        Smart Beacon Mesh Network
      </Typography>
      <Typography variant="body2" color="text.secondary" paragraph>
        Offline rescue network that enables SOS transmission via Bluetooth mesh when internet fails.
      </Typography>

      <Grid container spacing={2} sx={{ mb: 3 }}>
        <Grid item xs={12} md={6}>
          <TextField
            fullWidth
            select
            label="Device Type"
            value={meshNodeData.device_type}
            onChange={(e) => setMeshNodeData(prev => ({ ...prev, device_type: e.target.value }))}
            SelectProps={{ native: true }}
          >
            <option value="mobile">Mobile Phone</option>
            <option value="tablet">Tablet</option>
            <option value="laptop">Laptop</option>
            <option value="iot_device">IoT Device</option>
          </TextField>
        </Grid>
        <Grid item xs={12} md={6}>
          <TextField
            fullWidth
            type="number"
            label="Battery Level (%)"
            value={meshNodeData.battery_level}
            onChange={(e) => setMeshNodeData(prev => ({ ...prev, battery_level: parseFloat(e.target.value) }))}
          />
        </Grid>
        <Grid item xs={12}>
          <Button
            fullWidth
            variant="outlined"
            onClick={registerMeshNode}
            disabled={loading}
            startIcon={<NetworkIcon />}
            sx={{ mb: 2 }}
          >
            Register Mesh Node
          </Button>
          
          <Button
            fullWidth
            variant="contained"
            onClick={getMeshStatus}
            disabled={loading}
            startIcon={<NetworkIcon />}
          >
            Get Mesh Network Status
          </Button>
        </Grid>
      </Grid>

      {results.mesh && (
        <Alert severity="success" sx={{ mb: 2 }}>
          Mesh node registered successfully! Node ID: {results.mesh.node_id}
        </Alert>
      )}

      {results.meshStatus && (
        <Card>
          <CardContent>
            <Typography variant="h6" gutterBottom>
              Mesh Network Status
            </Typography>
            <Grid container spacing={2}>
              <Grid item xs={4}>
                <Typography variant="subtitle2">Total Nodes:</Typography>
                <Typography variant="h4">{results.meshStatus.mesh_status.total_nodes}</Typography>
              </Grid>
              <Grid item xs={4}>
                <Typography variant="subtitle2">Internet Nodes:</Typography>
                <Typography variant="h4">{results.meshStatus.mesh_status.internet_nodes}</Typography>
              </Grid>
              <Grid item xs={4}>
                <Typography variant="subtitle2">Connections:</Typography>
                <Typography variant="h4">{results.meshStatus.mesh_status.total_connections}</Typography>
              </Grid>
            </Grid>
          </CardContent>
        </Card>
      )}
    </Box>
  );

  const renderTabContent = () => {
    switch (activeTab) {
      case 0: return renderMisinformationTab();
      case 1: return renderRiskPredictionTab();
      case 2: return renderSOSTab();
      case 3: return renderSafetyBotTab();
      case 4: return renderMeshTab();
      case 5: return <SatelliteImagery />;
      default: return null;
    }
  };

  return (
    <Box sx={{ p: 3 }}>
      <Typography variant="h4" gutterBottom>
        Advanced AI Features
      </Typography>
      <Typography variant="body1" color="text.secondary" paragraph>
        Cutting-edge AI-powered disaster intelligence and emergency response capabilities.
      </Typography>

      {error && (
        <Alert severity="error" sx={{ mb: 3 }} onClose={() => setError(null)}>
          {error}
        </Alert>
      )}

      <Box sx={{ borderBottom: 1, borderColor: 'divider', mb: 3 }}>
        <Grid container spacing={1}>
          {tabs.map((tab, index) => (
            <Grid item key={index}>
              <Button
                variant={activeTab === index ? 'contained' : 'outlined'}
                onClick={() => setActiveTab(index)}
                startIcon={tab.icon}
                sx={{ minWidth: 'auto', px: 2 }}
              >
                {tab.label}
              </Button>
            </Grid>
          ))}
        </Grid>
      </Box>

      {renderTabContent()}
    </Box>
  );
};

export default AdvancedFeatures; 