import { useLocation, useNavigate } from "react-router-dom";
import { useEffect, useState } from "react";
import { AlertTriangle, Activity, FileText, RotateCcw, CheckCircle2, AlertCircle } from "lucide-react";
import Navbar from "../Navbar";
import Footer from "../components/Footer";
import LoadingSpinner from "../components/LoadingSpinner";
import { api } from "../services/api";

export default function Results() {
  const { state } = useLocation();
  const navigate = useNavigate();
  const [isLoading, setIsLoading] = useState(false);
  const [detectionData, setDetectionData] = useState(state?.detectionData || null);
  const [error, setError] = useState(null);

  useEffect(() => {
    // If we have detection data from navigation, use it
    if (state?.detectionData) {
      setDetectionData(state.detectionData);
      return;
    }

    // If we only have detection ID, fetch the data
    if (state?.detectionId) {
      const fetchDetection = async () => {
        setIsLoading(true);
        try {
          const data = await api.getDetection(state.detectionId);
          setDetectionData(data);
        } catch (err) {
          console.error('Failed to fetch detection:', err);
          setError(err.message || 'Failed to load detection results');
        } finally {
          setIsLoading(false);
        }
      };
      fetchDetection();
    } else {
      // No data or ID, redirect to upload
      navigate('/upload');
    }
  }, [state, navigate]);

  if (isLoading) {
    return <LoadingSpinner message="Loading detection results..." />;
  }

  if (error) {
    return (
      <div style={{ minHeight: '100vh', display: 'flex', flexDirection: 'column' }}>
        <Navbar />
        <main style={{ flex: 1, display: 'flex', alignItems: 'center', justifyContent: 'center', padding: '32px' }}>
          <div style={{ textAlign: 'center', maxWidth: '500px' }}>
            <AlertCircle size={64} style={{ color: 'var(--color-danger)', marginBottom: '24px' }} />
            <h2 style={{ fontSize: '24px', marginBottom: '16px', color: 'var(--color-text-primary)' }}>Error Loading Results</h2>
            <p style={{ fontSize: '16px', color: 'var(--color-text-secondary)', marginBottom: '32px' }}>{error}</p>
            <button
              onClick={() => navigate('/upload')}
              style={{
                backgroundColor: 'var(--color-primary)',
                color: 'white',
                padding: '12px 32px',
                borderRadius: '8px',
                border: 'none',
                fontSize: '16px',
                fontWeight: '600',
                cursor: 'pointer'
              }}
            >
              Back to Upload
            </button>
          </div>
        </main>
        <Footer />
      </div>
    );
  }

  if (!detectionData) {
    return null; // Will redirect in useEffect
  }

  // Handle case when no diseases detected (empty detections array)
  const hasDetections = detectionData.detections && detectionData.detections.length > 0;
  
  // Extract detection data (matching database format)
  let detection, disease, confidence, areaPercentage, severityLevel;
  
  if (hasDetections) {
    // Disease detected - use first detection
    detection = detectionData.detections[0];
    disease = detection.disease_name;
    confidence = (detection.confidence * 100).toFixed(2);
    areaPercentage = detection.affected_area_percentage?.toFixed(2) || '0.00';
    severityLevel = detection.severity;
  } else {
    // No disease detected - create healthy status
    detection = {};
    disease = 'Healthy';
    confidence = '100.00';
    areaPercentage = '0.00';
    severityLevel = 'healthy';
  }
  
  const timestamp = detectionData.upload_timestamp || detectionData.created_at;
  const filename = state?.filename || detectionData.original_filename;
  
  // Get detection ID - use detection.id if available, otherwise use upload_id
  const detectionId = detection.id || detectionData.detections?.[0]?.id || detectionData.upload_id || state?.detectionId;
  
  // Check if leaf is healthy
  const isHealthy = disease?.toLowerCase() === 'healthy' || severityLevel?.toLowerCase() === 'healthy' || !hasDetections;
  
  // Get image URLs from backend
  // For healthy leaves, show original image. For diseased leaves, show result with bounding boxes
  let resultImageUrl, originalImageUrl;
  
  if (detectionData.result_image_url) {
    // Use the URL provided in the response
    resultImageUrl = `${import.meta.env.VITE_API_BASE_URL || 'http://localhost:8000'}${detectionData.result_image_url}`;
    
    // For original image
    if (!hasDetections && detectionData.upload_id) {
      // No detections - use upload_id to get original
      originalImageUrl = `${import.meta.env.VITE_API_BASE_URL || 'http://localhost:8000'}/api/upload/${detectionData.upload_id}/original-image`;
    } else if (detectionId) {
      // Has detections - use detection ID
      originalImageUrl = api.getOriginalImageUrl(detectionId);
    } else {
      // Fallback to result image
      originalImageUrl = resultImageUrl;
    }
  } else if (detectionId) {
    // Fall back to detection ID based URLs
    resultImageUrl = api.getResultImageUrl(detectionId);
    originalImageUrl = api.getOriginalImageUrl(detectionId);
  } else {
    // Last resort - use placeholder or state image
    resultImageUrl = state?.imageUrl || '/placeholder.jpg';
    originalImageUrl = resultImageUrl;
  }
  
  const displayImageUrl = isHealthy ? originalImageUrl : resultImageUrl;

  const severityLabels = {
    mild: "Mild",
    moderate: "Moderate",
    severe: "Severe",
    healthy: "Healthy"
  };

  const getSeverityColor = (level) => {
    if (level === 'severe') return 'var(--color-danger)';
    if (level === 'moderate') return 'var(--color-warning)';
    if (level === 'healthy') return '#10b981'; // Green for healthy
    return 'var(--color-mild)';
  };

  const getSeverityBgColor = (level) => {
    if (level === 'severe') return 'rgba(220, 38, 38, 0.06)';
    if (level === 'moderate') return 'rgba(217, 119, 6, 0.06)';
    if (level === 'healthy') return 'rgba(16, 185, 129, 0.06)';
    return 'rgba(74, 124, 89, 0.06)';
  };

  const getSeverityBorderColor = (level) => {
    if (level === 'severe') return 'rgba(220, 38, 38, 0.25)';
    if (level === 'moderate') return 'rgba(217, 119, 6, 0.25)';
    if (level === 'healthy') return 'rgba(16, 185, 129, 0.25)';
    return 'rgba(74, 124, 89, 0.25)';
  };

  return (
    <div style={{ minHeight: '100vh', display: 'flex', flexDirection: 'column', paddingBottom: '100px' }}>
      <Navbar />
      
      <main style={{ flex: 1, padding: '64px 32px 80px' }}>
        {/* Header */}
        <div style={{ maxWidth: '1280px', margin: '0 auto 48px' }}>
          <h1 style={{ 
            fontSize: '48px',
            fontWeight: 'bold',
            marginBottom: '16px',
            color: 'var(--color-text-primary)'
          }}>
            Detection Results
          </h1>
          <p style={{ 
            fontSize: '18px',
            color: 'var(--color-text-secondary)'
          }}>
            Analysis completed • {new Date(timestamp).toLocaleString()}
          </p>
        </div>

        <div style={{ 
          maxWidth: '1280px',
          margin: '0 auto',
          display: 'grid',
          gridTemplateColumns: 'repeat(auto-fit, minmax(450px, 1fr))',
          gap: '48px',
          alignItems: 'stretch'
        }}>

          {/* LEFT - IMAGE */}
          <div style={{ display: 'flex', flexDirection: 'column' }}>
            <div style={{ 
              borderRadius: '16px',
              padding: '40px',
              border: '1px solid var(--color-border)',
              backgroundColor: 'var(--color-surface)',
              display: 'flex',
              flexDirection: 'column',
              flex: 1
            }}>
              <h2 style={{ 
                fontSize: '24px',
                fontWeight: 'bold',
                marginBottom: '24px',
                color: 'var(--color-text-primary)'
              }}>
                Analyzed Image
              </h2>
              
              <img
                src={displayImageUrl}
                alt="Analyzed Leaf"
                style={{ 
                  width: '100%',
                  borderRadius: '12px',
                  objectFit: 'contain',
                  flex: 1,
                  minHeight: '300px',
                  border: '1px solid var(--color-border)',
                  backgroundColor: 'var(--color-surface-secondary)'
                }}
              />

              <div style={{ 
                marginTop: '24px',
                display: 'flex',
                alignItems: 'center',
                gap: '10px',
                fontSize: '14px',
                color: 'var(--color-text-muted)'
              }}>
                <FileText size={16} />
                <span style={{ fontWeight: '500' }}>{filename}</span>
              </div>

              <div style={{ 
                marginTop: '24px',
                display: 'flex',
                alignItems: 'center',
                gap: '8px',
                padding: '12px 20px',
                borderRadius: '12px',
                backgroundColor: 'var(--color-accent-bg)',
                color: 'var(--color-accent)',
                border: '1.5px solid var(--color-accent-border)'
              }}>
                <AlertCircle size={20} />
                <span style={{ fontWeight: '600', fontSize: '16px' }}>Detection Complete</span>
              </div>
            </div>
          </div>

          {/* RIGHT - DETECTION DATA */}
          <div style={{ display: 'flex', flexDirection: 'column', gap: '24px', flex: 1 }}>

            {/* Disease Detection */}
            <div style={{ 
              borderRadius: '16px',
              padding: '40px',
              border: '1px solid var(--color-border)',
              backgroundColor: 'var(--color-surface)'
            }}>
              <div style={{ 
                display: 'flex',
                alignItems: 'flex-start',
                justifyContent: 'space-between',
                marginBottom: '24px'
              }}>
                <div>
                  <p style={{ 
                    fontSize: '14px',
                    fontWeight: '600',
                    marginBottom: '8px',
                    color: 'var(--color-text-muted)'
                  }}>
                    {isHealthy ? 'HEALTH STATUS' : 'DETECTED DISEASE'}
                  </p>
                  <h2 style={{ 
                    fontSize: '30px',
                    fontWeight: 'bold',
                    color: 'var(--color-text-primary)'
                  }}>
                    {isHealthy ? 'No disease found' : disease}
                  </h2>
                </div>
                <div style={{ 
                  width: '56px',
                  height: '56px',
                  borderRadius: '16px',
                  display: 'flex',
                  alignItems: 'center',
                  justifyContent: 'center',
                  backgroundColor: isHealthy ? 'rgba(16, 185, 129, 0.1)' : 'var(--color-danger-bg)'
                }}>
                  {isHealthy ? (
                    <CheckCircle2 size={28} style={{ color: '#10b981' }} />
                  ) : (
                    <AlertTriangle size={28} style={{ color: 'var(--color-danger)' }} />
                  )}
                </div>
              </div>

              <div style={{ 
                display: 'flex',
                alignItems: 'center',
                gap: '10px',
                padding: '12px 20px',
                borderRadius: '12px',
                backgroundColor: 'var(--color-success-bg)',
                color: 'var(--color-success)',
                border: '1.5px solid rgba(74, 124, 89, 0.2)'
              }}>
                <CheckCircle2 size={20} />
                <span style={{ fontSize: '18px', fontWeight: 'bold' }}>{confidence}% Confidence</span>
              </div>
            </div>

            {/* Severity & Area */}
            <div style={{ 
              borderRadius: '16px',
              padding: '40px',
              border: `1px solid ${getSeverityBorderColor(severityLevel)}`,
              backgroundColor: getSeverityBgColor(severityLevel)
            }}>
              <div style={{ 
                display: 'flex',
                alignItems: 'center',
                gap: '12px',
                marginBottom: '24px'
              }}>
                <Activity size={28} style={{ color: getSeverityColor(severityLevel) }} />
                <h3 style={{ 
                  fontSize: '24px',
                  fontWeight: 'bold',
                  color: 'var(--color-text-primary)'
                }}>
                  {isHealthy ? 'Health Status' : 'Severity & Affected Area'}
                </h3>
              </div>

              <div style={{ 
                display: 'grid',
                gridTemplateColumns: 'repeat(2, 1fr)',
                gap: '24px',
                marginBottom: '24px'
              }}>
                <div>
                  <p style={{ 
                    fontSize: '14px',
                    fontWeight: '600',
                    marginBottom: '8px',
                    color: 'var(--color-text-muted)'
                  }}>
                    {isHealthy ? 'STATUS' : 'SEVERITY LEVEL'}
                  </p>
                  <p style={{ 
                    fontSize: '30px',
                    fontWeight: 'bold',
                    color: getSeverityColor(severityLevel)
                  }}>
                    {severityLabels[severityLevel]}
                  </p>
                </div>
                <div>
                  <p style={{ 
                    fontSize: '14px',
                    fontWeight: '600',
                    marginBottom: '8px',
                    color: 'var(--color-text-muted)'
                  }}>
                    {isHealthy ? 'DISEASE COVERAGE' : 'AFFECTED AREA'}
                  </p>
                  <p style={{ 
                    fontSize: '30px',
                    fontWeight: 'bold',
                    color: 'var(--color-text-primary)'
                  }}>
                    {areaPercentage}%
                  </p>
                </div>
              </div>

              {/* Progress Bar */}
              <div style={{ 
                width: '100%',
                borderRadius: '9999px',
                height: '16px',
                backgroundColor: 'rgba(0,0,0,0.08)'
              }}>
                <div style={{ 
                  height: '16px',
                  borderRadius: '9999px',
                  width: `${areaPercentage}%`,
                  backgroundColor: getSeverityColor(severityLevel),
                  transition: 'all 0.3s'
                }}></div>
              </div>
            </div>

            {/* Action Buttons */}
            <button
              onClick={() => navigate("/")}
              style={{
                width: '100%',
                padding: '16px',
                borderRadius: '12px',
                fontSize: '18px',
                fontWeight: 'bold',
                display: 'flex',
                alignItems: 'center',
                justifyContent: 'center',
                gap: '12px',
                border: 'none',
                cursor: 'pointer',
                transition: 'all 0.2s',
                backgroundColor: 'var(--color-primary)',
                color: '#ffffff'
              }}
              onMouseOver={(e) => e.currentTarget.style.opacity = '0.9'}
              onMouseOut={(e) => e.currentTarget.style.opacity = '1'}
            >
              <RotateCcw size={20} />
              <span>Analyze Another Image</span>
            </button>
          </div>
        </div>
      </main>

      <Footer />
    </div>
  );
}
