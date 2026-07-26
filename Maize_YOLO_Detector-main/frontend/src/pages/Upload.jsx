import { useNavigate } from "react-router-dom";
import { useState } from "react";
import { Upload, CheckCircle2, Camera, FileImage, AlertCircle } from "lucide-react";
import Navbar from "../Navbar";
import Footer from "../components/Footer";
import LoadingSpinner from "../components/LoadingSpinner";
import { api } from "../services/api";

export default function UploadPage() {
  const navigate = useNavigate();
  const [isProcessing, setIsProcessing] = useState(false);
  const [isHovering, setIsHovering] = useState(false);
  const [error, setError] = useState(null);

  const handleUpload = async (e) => {
    const file = e.target.files[0];
    if (!file) return;

    // Validate file type
    if (!file.type.startsWith('image/')) {
      alert('Please upload an image file (PNG, JPG, JPEG)');
      return;
    }

    // Validate file size (max 10MB)
    if (file.size > 10 * 1024 * 1024) {
      alert('File size must be less than 10MB');
      return;
    }

    // Create temporary blob URL for immediate display
    const imageUrl = URL.createObjectURL(file);
    
    // Show loading
    setIsProcessing(true);
    setError(null);
    
    try {
      // Call real API
      const result = await api.uploadImage(file);
      
      console.log('Detection result:', result);
      
      // Navigate to results with real data
      navigate("/results", { 
        state: { 
          detectionId: result.id,
          detectionData: result,
          imageUrl: imageUrl,  // Temporary display
          filename: file.name 
        } 
      });
    } catch (error) {
      console.error('Upload error:', error);
      setError(error.message || 'Upload failed. Please try again.');
      setIsProcessing(false);
    }
  };

  return (
    <div style={{ minHeight: '100vh', display: 'flex', flexDirection: 'column', paddingBottom: '100px' }}>
      <Navbar />
      
      {isProcessing && <LoadingSpinner message="Analyzing leaf with AI detection model..." />}
      
      <main style={{ flex: 1, paddingBottom: '40px' }}>
        <div style={{ maxWidth: '1280px', margin: '0 auto', padding: '80px 32px' }}>
          
          {/* Header */}
          <div style={{ marginBottom: '64px' }}>
            <h1 style={{ 
              fontSize: '48px',
              fontWeight: 'bold',
              marginBottom: '20px',
              color: 'var(--color-text-primary)'
            }}>
              Maize Leaf Disease Detection
            </h1>
            
            <p style={{ 
              fontSize: '18px',
              maxWidth: '896px',
              lineHeight: '1.75',
              color: 'var(--color-text-secondary)'
            }}>
              Upload an image of your maize leaf for instant AI analysis with disease identification
              and treatment recommendations.
            </p>
          </div>

          {/* Upload Area */}
          <label 
            style={{
              display: 'block',
              borderRadius: '16px',
              padding: '48px',
              cursor: 'pointer',
              border: `2px dashed ${isHovering ? 'var(--color-primary)' : 'var(--color-border)'}`,
              marginBottom: '64px',
              transition: 'all 0.2s',
              backgroundColor: 'var(--color-surface)'
            }}
            onMouseEnter={() => setIsHovering(true)}
            onMouseLeave={() => setIsHovering(false)}
          >
            <div style={{ display: 'flex', alignItems: 'flex-start', gap: '32px' }}>
              
              {/* Icon */}
              <div style={{ 
                width: '80px',
                height: '80px',
                borderRadius: '16px',
                display: 'flex',
                alignItems: 'center',
                justifyContent: 'center',
                flexShrink: 0,
                backgroundColor: 'var(--color-primary-bg)'
              }}>
                <Upload size={40} style={{ color: 'var(--color-primary)' }} />
              </div>

              {/* Text */}
              <div style={{ flex: 1 }}>
                <p style={{ 
                  fontSize: '24px',
                  fontWeight: '600',
                  marginBottom: '8px',
                  color: 'var(--color-text-primary)'
                }}>
                  Drop your maize leaf image here
                </p>
                <p style={{ 
                  fontSize: '16px',
                  marginBottom: '20px',
                  color: 'var(--color-text-muted)'
                }}>
                  or click to browse from your device
                </p>
                
                {/* Formats */}
                <div style={{ 
                  display: 'flex',
                  alignItems: 'center',
                  gap: '16px',
                  fontSize: '16px',
                  fontWeight: '500',
                  color: 'var(--color-text-secondary)'
                }}>
                  <span style={{ display: 'flex', alignItems: 'center', gap: '8px' }}>
                    <FileImage size={20} />
                    PNG, JPG, JPEG
                  </span>
                  <span>•</span>
                  <span>Max 10MB</span>
                </div>
              </div>
            </div>

            <input 
              type="file" 
              style={{ display: 'none' }}
              accept="image/png,image/jpeg,image/jpg"
              onChange={handleUpload} 
            />
          </label>

          {/* Error Message */}
          {error && (
            <div style={{
              marginBottom: '32px',
              borderRadius: '12px',
              padding: '16px 20px',
              backgroundColor: '#fee',
              border: '1px solid #fcc',
              color: '#c00',
              fontSize: '16px',
              display: 'flex',
              alignItems: 'center',
              gap: '12px'
            }}>
              <AlertCircle size={20} style={{ flexShrink: 0 }} />
              <span>{error}</span>
            </div>
          )}

          {/* Tips Section */}
          <div>
            <h2 style={{ 
              fontSize: '24px',
              fontWeight: 'bold',
              marginBottom: '32px',
              color: 'var(--color-text-primary)'
            }}>
              Tips for Best Results
            </h2>
            
            <div style={{ 
              display: 'grid',
              gridTemplateColumns: 'repeat(auto-fit, minmax(280px, 1fr))',
              gap: '32px'
            }}>
              {/* Tip 1 */}
              <div style={{ 
                borderRadius: '16px',
                padding: '24px',
                border: '1px solid var(--color-border)',
                backgroundColor: 'var(--color-surface)'
              }}>
                <div style={{ 
                  width: '48px',
                  height: '48px',
                  borderRadius: '16px',
                  display: 'flex',
                  alignItems: 'center',
                  justifyContent: 'center',
                  marginBottom: '16px',
                  backgroundColor: 'var(--color-primary-bg)'
                }}>
                  <CheckCircle2 size={24} style={{ color: 'var(--color-primary)' }} />
                </div>
                <h3 style={{ 
                  fontSize: '18px',
                  fontWeight: '600',
                  marginBottom: '8px',
                  color: 'var(--color-text-primary)'
                }}>
                  Good Lighting
                </h3>
                <p style={{ 
                  fontSize: '14px',
                  lineHeight: '1.5',
                  color: 'var(--color-text-muted)'
                }}>
                  Capture in natural daylight for accurate detection
                </p>
              </div>
              
              {/* Tip 2 */}
              <div style={{ 
                borderRadius: '16px',
                padding: '24px',
                border: '1px solid var(--color-border)',
                backgroundColor: 'var(--color-surface)'
              }}>
                <div style={{ 
                  width: '48px',
                  height: '48px',
                  borderRadius: '16px',
                  display: 'flex',
                  alignItems: 'center',
                  justifyContent: 'center',
                  marginBottom: '16px',
                  backgroundColor: 'var(--color-primary-bg)'
                }}>
                  <Camera size={24} style={{ color: 'var(--color-primary)' }} />
                </div>
                <h3 style={{ 
                  fontSize: '18px',
                  fontWeight: '600',
                  marginBottom: '8px',
                  color: 'var(--color-text-primary)'
                }}>
                  Clear Focus
                </h3>
                <p style={{ 
                  fontSize: '14px',
                  lineHeight: '1.5',
                  color: 'var(--color-text-muted)'
                }}>
                  Ensure the leaf is sharp with visible details
                </p>
              </div>
              
              {/* Tip 3 */}
              <div style={{ 
                borderRadius: '16px',
                padding: '24px',
                border: '1px solid var(--color-border)',
                backgroundColor: 'var(--color-surface)'
              }}>
                <div style={{ 
                  width: '48px',
                  height: '48px',
                  borderRadius: '16px',
                  display: 'flex',
                  alignItems: 'center',
                  justifyContent: 'center',
                  marginBottom: '16px',
                  backgroundColor: 'var(--color-primary-bg)'
                }}>
                  <FileImage size={24} style={{ color: 'var(--color-primary)' }} />
                </div>
                <h3 style={{ 
                  fontSize: '18px',
                  fontWeight: '600',
                  marginBottom: '8px',
                  color: 'var(--color-text-primary)'
                }}>
                  Fill the Frame
                </h3>
                <p style={{ 
                  fontSize: '14px',
                  lineHeight: '1.5',
                  color: 'var(--color-text-muted)'
                }}>
                  Leaf should occupy most of the image area
                </p>
              </div>
            </div>
          </div>
        </div>
      </main>

      <Footer />
      
      <style>{`
        @keyframes pulse {
          0%, 100% { opacity: 1; }
          50% { opacity: 0.5; }
        }
      `}</style>
    </div>
  );
}
