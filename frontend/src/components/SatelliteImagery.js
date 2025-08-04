import React, { useState, useEffect, useRef } from 'react';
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
  Select,
  MenuItem,
  FormControl,
  InputLabel,
  Slider,
  List,
  ListItem,
  ListItemText,
  Divider,
  Paper
} from '@mui/material';
import {
  Satellite as SatelliteIcon,
  Sensors as SensorsIcon,
  Map as MapIcon,
  Warning as WarningIcon,
  CheckCircle as CheckCircleIcon,
  Refresh as RefreshIcon
} from '@mui/icons-material';

const SatelliteImagery = () => {
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState(null);
  const [sensorData, setSensorData] = useState(null);
  const [satelliteData, setSatelliteData] = useState(null);
  const [analysis, setAnalysis] = useState(null);
  
  // Form states
  const [disasterType, setDisasterType] = useState('flood');
  const [location, setLocation] = useState({ lat: 40.7128, lng: -74.0060 });
  const [radius, setRadius] = useState(50);
  const [layerType, setLayerType] = useState('TRUE_COLOR');
  const [country, setCountry] = useState('');

  const mapRef = useRef(null);

  const disasterTypes = [
    { value: 'flood', label: 'Flood', layer: 'NDWI' },
    { value: 'wildfire', label: 'Wildfire', layer: 'NDVI' },
    { value: 'drought', label: 'Drought', layer: 'NDVI' },
    { value: 'landslide', label: 'Landslide', layer: 'NDVI' },
    { value: 'earthquake', label: 'Earthquake', layer: 'TRUE_COLOR' },
    { value: 'tsunami', label: 'Tsunami', layer: 'NDWI' },
    { value: 'heatwave', label: 'Heatwave', layer: 'TRUE_COLOR' }
  ];

  const layerTypes = [
    { value: 'TRUE_COLOR', label: 'True Color' },
    { value: 'NDVI', label: 'Vegetation Index (NDVI)' },
    { value: 'NDWI', label: 'Water Index (NDWI)' },
    { value: 'FALSE_COLOR', label: 'False Color' }
  ];

  const countries = [
    { code: 'US', name: 'United States' },
    { code: 'IN', name: 'India' },
    { code: 'CN', name: 'China' },
    { code: 'BR', name: 'Brazil' },
    { code: 'AU', name: 'Australia' },
    { code: 'CA', name: 'Canada' },
    { code: 'DE', name: 'Germany' },
    { code: 'FR', name: 'France' },
    { code: 'GB', name: 'United Kingdom' },
    { code: 'JP', name: 'Japan' }
  ];

  const fetchSensorData = async () => {
    setLoading(true);
    setError(null);

    try {
      const response = await fetch('/api/advanced/satellite/sensors', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({
          country: country || undefined,
          bbox: undefined
        })
      });

      const data = await response.json();
      if (data.status === 'success') {
        setSensorData(data.data);
      } else {
        throw new Error('Failed to fetch sensor data');
      }
    } catch (err) {
      setError('Failed to fetch sensor data: ' + err.message);
    } finally {
      setLoading(false);
    }
  };

  const fetchSatelliteTiles = async () => {
    setLoading(true);
    setError(null);

    try {
      const response = await fetch('/api/advanced/satellite/tiles', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({
          layer_type: layerType,
          bbox: undefined
        })
      });

      const data = await response.json();
      if (data.status === 'success') {
        setSatelliteData(data.data);
      } else {
        throw new Error('Failed to fetch satellite tiles');
      }
    } catch (err) {
      setError('Failed to fetch satellite tiles: ' + err.message);
    } finally {
      setLoading(false);
    }
  };

  const analyzeDisasterArea = async () => {
    setLoading(true);
    setError(null);

    try {
      const response = await fetch('/api/advanced/satellite/analysis', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({
          disaster_type: disasterType,
          location: location,
          radius_km: radius
        })
      });

      const data = await response.json();
      if (data.status === 'success') {
        setAnalysis(data.analysis);
      } else {
        throw new Error('Failed to analyze disaster area');
      }
    } catch (err) {
      setError('Failed to analyze disaster area: ' + err.message);
    } finally {
      setLoading(false);
    }
  };

  const handleDisasterTypeChange = (event) => {
    const selectedType = event.target.value;
    setDisasterType(selectedType);
    
    // Auto-select appropriate layer type
    const disaster = disasterTypes.find(d => d.value === selectedType);
    if (disaster) {
      setLayerType(disaster.layer);
    }
  };

  const renderSensorData = () => {
    if (!sensorData) return null;

    return (
      <Card sx={{ mb: 3 }}>
        <CardContent>
          <Typography variant="h6" gutterBottom>
            <SensorsIcon sx={{ mr: 1, verticalAlign: 'middle' }} />
            Live Sensor Data
          </Typography>
          
          <Grid container spacing={2} sx={{ mb: 2 }}>
            <Grid item xs={6} md={3}>
              <Typography variant="subtitle2">Total Sensors:</Typography>
              <Typography variant="h4">{sensorData.total_count}</Typography>
            </Grid>
            <Grid item xs={6} md={3}>
              <Typography variant="subtitle2">Active Sensors:</Typography>
              <Typography variant="h4">{sensorData.processed_count}</Typography>
            </Grid>
            <Grid item xs={6} md={3}>
              <Typography variant="subtitle2">Source:</Typography>
              <Chip label={sensorData.source} color="primary" />
            </Grid>
            <Grid item xs={6} md={3}>
              <Typography variant="subtitle2">Last Updated:</Typography>
              <Typography variant="body2">
                {new Date(sensorData.timestamp).toLocaleTimeString()}
              </Typography>
            </Grid>
          </Grid>

          <Typography variant="subtitle2" gutterBottom>
            Recent Sensor Readings:
          </Typography>
          
          <List dense>
            {sensorData.sensors.slice(0, 5).map((sensor, index) => (
              <React.Fragment key={sensor.id}>
                <ListItem>
                  <ListItemText
                    primary={sensor.name}
                    secondary={
                      <Box>
                        <Typography variant="body2">
                          Location: {sensor.location.lat.toFixed(4)}, {sensor.location.lng.toFixed(4)}
                        </Typography>
                        {Object.entries(sensor.measurements).map(([type, data]) => (
                          <Chip
                            key={type}
                            label={`${type}: ${data.value}${data.unit}`}
                            size="small"
                            sx={{ mr: 1, mb: 1 }}
                            color="success"
                          />
                        ))}
                      </Box>
                    }
                  />
                </ListItem>
                {index < sensorData.sensors.length - 1 && <Divider />}
              </React.Fragment>
            ))}
          </List>
        </CardContent>
      </Card>
    );
  };

  const renderSatelliteData = () => {
    if (!satelliteData) return null;

    return (
      <Card sx={{ mb: 3 }}>
        <CardContent>
          <Typography variant="h6" gutterBottom>
            <SatelliteIcon sx={{ mr: 1, verticalAlign: 'middle' }} />
            Satellite Imagery
          </Typography>
          
          <Grid container spacing={2}>
            <Grid item xs={12} md={6}>
              <Typography variant="subtitle2">Layer Type:</Typography>
              <Chip label={satelliteData.layer_type} color="secondary" />
            </Grid>
            <Grid item xs={12} md={6}>
              <Typography variant="subtitle2">Time Range:</Typography>
              <Typography variant="body2">{satelliteData.time_range}</Typography>
            </Grid>
            <Grid item xs={12}>
              <Typography variant="subtitle2">WMS URL:</Typography>
              <Typography variant="body2" sx={{ wordBreak: 'break-all', fontSize: '0.8rem' }}>
                {satelliteData.wms_url}
              </Typography>
            </Grid>
            <Grid item xs={12}>
              <Typography variant="subtitle2">Attribution:</Typography>
              <Typography variant="body2">{satelliteData.attribution}</Typography>
            </Grid>
          </Grid>
        </CardContent>
      </Card>
    );
  };

  const renderAnalysis = () => {
    if (!analysis) return null;

    const riskAssessment = analysis.risk_assessment;
    const sensorAnalysis = analysis.sensor_analysis;

    return (
      <Card sx={{ mb: 3 }}>
        <CardContent>
          <Typography variant="h6" gutterBottom>
            <WarningIcon sx={{ mr: 1, verticalAlign: 'middle' }} />
            Disaster Analysis Results
          </Typography>
          
          <Grid container spacing={3}>
            <Grid item xs={12} md={6}>
              <Typography variant="subtitle1" gutterBottom>
                Risk Assessment
              </Typography>
              
              <Box sx={{ mb: 2 }}>
                <Typography variant="subtitle2">Risk Level:</Typography>
                <Chip
                  label={riskAssessment.risk_level}
                  color={
                    riskAssessment.risk_level === 'HIGH' ? 'error' :
                    riskAssessment.risk_level === 'MEDIUM' ? 'warning' : 'success'
                  }
                  sx={{ mr: 1 }}
                />
              </Box>
              
              <Box sx={{ mb: 2 }}>
                <Typography variant="subtitle2">Risk Score:</Typography>
                <Typography variant="h4">
                  {(riskAssessment.risk_score * 100).toFixed(1)}%
                </Typography>
              </Box>
              
              <Box sx={{ mb: 2 }}>
                <Typography variant="subtitle2">Confidence:</Typography>
                <Typography variant="body2">
                  {(riskAssessment.confidence * 100).toFixed(1)}%
                </Typography>
              </Box>
              
              <Box>
                <Typography variant="subtitle2">Sensors Analyzed:</Typography>
                <Typography variant="body2">
                  {riskAssessment.sensors_analyzed} sensors
                </Typography>
              </Box>
            </Grid>
            
            <Grid item xs={12} md={6}>
              <Typography variant="subtitle1" gutterBottom>
                Sensor Analysis
              </Typography>
              
              <Box sx={{ mb: 2 }}>
                <Typography variant="subtitle2">Anomalies Detected:</Typography>
                <Typography variant="h4" color="error">
                  {sensorAnalysis.anomalies_detected}
                </Typography>
              </Box>
              
              {sensorAnalysis.risk_indicators.length > 0 && (
                <Box>
                  <Typography variant="subtitle2">Risk Indicators:</Typography>
                  {sensorAnalysis.risk_indicators.map((indicator, index) => (
                    <Chip
                      key={index}
                      label={indicator}
                      color="error"
                      size="small"
                      sx={{ mr: 1, mb: 1 }}
                    />
                  ))}
                </Box>
              )}
            </Grid>
          </Grid>
        </CardContent>
      </Card>
    );
  };

  return (
    <Box sx={{ p: 3 }}>
      <Typography variant="h4" gutterBottom>
        Satellite Imagery & Sensor Integration
      </Typography>
      <Typography variant="body1" color="text.secondary" paragraph>
        Real-time environmental monitoring using OpenSenseMap sensors and Sentinel Hub satellite imagery.
      </Typography>

      {error && (
        <Alert severity="error" sx={{ mb: 3 }} onClose={() => setError(null)}>
          {error}
        </Alert>
      )}

      <Grid container spacing={3} sx={{ mb: 3 }}>
        <Grid item xs={12} md={4}>
          <FormControl fullWidth>
            <InputLabel>Disaster Type</InputLabel>
            <Select
              value={disasterType}
              label="Disaster Type"
              onChange={handleDisasterTypeChange}
            >
              {disasterTypes.map((type) => (
                <MenuItem key={type.value} value={type.value}>
                  {type.label}
                </MenuItem>
              ))}
            </Select>
          </FormControl>
        </Grid>
        
        <Grid item xs={12} md={4}>
          <FormControl fullWidth>
            <InputLabel>Satellite Layer</InputLabel>
            <Select
              value={layerType}
              label="Satellite Layer"
              onChange={(e) => setLayerType(e.target.value)}
            >
              {layerTypes.map((layer) => (
                <MenuItem key={layer.value} value={layer.value}>
                  {layer.label}
                </MenuItem>
              ))}
            </Select>
          </FormControl>
        </Grid>
        
        <Grid item xs={12} md={4}>
          <FormControl fullWidth>
            <InputLabel>Country (Optional)</InputLabel>
            <Select
              value={country}
              label="Country (Optional)"
              onChange={(e) => setCountry(e.target.value)}
            >
              <MenuItem value="">All Countries</MenuItem>
              {countries.map((country) => (
                <MenuItem key={country.code} value={country.code}>
                  {country.name}
                </MenuItem>
              ))}
            </Select>
          </FormControl>
        </Grid>
        
        <Grid item xs={12} md={6}>
          <Typography variant="subtitle2" gutterBottom>
            Analysis Radius: {radius} km
          </Typography>
          <Slider
            value={radius}
            onChange={(e, newValue) => setRadius(newValue)}
            min={10}
            max={200}
            step={10}
            marks
            valueLabelDisplay="auto"
          />
        </Grid>
        
        <Grid item xs={12} md={6}>
          <Typography variant="subtitle2" gutterBottom>
            Location (Lat, Lng)
          </Typography>
          <Grid container spacing={1}>
            <Grid item xs={6}>
              <TextField
                fullWidth
                type="number"
                label="Latitude"
                value={location.lat}
                onChange={(e) => setLocation(prev => ({ ...prev, lat: parseFloat(e.target.value) }))}
                size="small"
              />
            </Grid>
            <Grid item xs={6}>
              <TextField
                fullWidth
                type="number"
                label="Longitude"
                value={location.lng}
                onChange={(e) => setLocation(prev => ({ ...prev, lng: parseFloat(e.target.value) }))}
                size="small"
              />
            </Grid>
          </Grid>
        </Grid>
      </Grid>

      <Box sx={{ mb: 3 }}>
        <Button
          variant="contained"
          onClick={fetchSensorData}
          disabled={loading}
          startIcon={loading ? <CircularProgress size={20} /> : <SensorsIcon />}
          sx={{ mr: 2 }}
        >
          Fetch Sensor Data
        </Button>
        
        <Button
          variant="contained"
          onClick={fetchSatelliteTiles}
          disabled={loading}
          startIcon={loading ? <CircularProgress size={20} /> : <SatelliteIcon />}
          sx={{ mr: 2 }}
        >
          Get Satellite Tiles
        </Button>
        
        <Button
          variant="contained"
          color="primary"
          onClick={analyzeDisasterArea}
          disabled={loading}
          startIcon={loading ? <CircularProgress size={20} /> : <MapIcon />}
        >
          Analyze Disaster Area
        </Button>
      </Box>

      {renderSensorData()}
      {renderSatelliteData()}
      {renderAnalysis()}

      <Paper sx={{ p: 2, mt: 3 }}>
        <Typography variant="h6" gutterBottom>
          Integration Features
        </Typography>
        <Grid container spacing={2}>
          <Grid item xs={12} md={4}>
            <Typography variant="subtitle2" color="primary">
              🌍 OpenSenseMap Integration
            </Typography>
            <Typography variant="body2">
              Real-time environmental sensor data from crowdsourced weather stations worldwide.
            </Typography>
          </Grid>
          <Grid item xs={12} md={4}>
            <Typography variant="subtitle2" color="primary">
              🛰️ Sentinel Hub Satellite Data
            </Typography>
            <Typography variant="body2">
              High-resolution satellite imagery with multiple spectral bands for disaster detection.
            </Typography>
          </Grid>
          <Grid item xs={12} md={4}>
            <Typography variant="subtitle2" color="primary">
              🤖 AI-Powered Analysis
            </Typography>
            <Typography variant="body2">
              Combined analysis of ground sensors and satellite data for accurate disaster assessment.
            </Typography>
          </Grid>
        </Grid>
      </Paper>
    </Box>
  );
};

export default SatelliteImagery; 