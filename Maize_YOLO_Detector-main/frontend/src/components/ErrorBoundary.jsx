import { Component } from 'react';
import { AlertTriangle } from 'lucide-react';

class ErrorBoundary extends Component {
  state = { hasError: false, error: null };

  static getDerivedStateFromError(error) {
    return { hasError: true, error };
  }

  componentDidCatch(error, errorInfo) {
    console.error('Error caught by boundary:', error, errorInfo);
  }

  render() {
    if (this.state.hasError) {
      return (
        <div style={{ 
          minHeight: '100vh',
          display: 'flex',
          alignItems: 'center',
          justifyContent: 'center',
          padding: '16px',
          backgroundColor: 'var(--color-background)'
        }}>
          <div style={{ 
            borderRadius: '16px',
            padding: '32px',
            maxWidth: '448px',
            textAlign: 'center',
            boxShadow: '0 20px 25px -5px rgba(0, 0, 0, 0.1)',
            border: '1px solid var(--color-border)',
            backgroundColor: 'var(--color-surface)'
          }}>
            <div style={{ 
              width: '64px',
              height: '64px',
              borderRadius: '50%',
              display: 'flex',
              alignItems: 'center',
              justifyContent: 'center',
              margin: '0 auto 16px',
              backgroundColor: 'var(--color-danger-bg)'
            }}>
              <AlertTriangle size={32} style={{ color: 'var(--color-danger)' }} />
            </div>
            <h1 style={{ 
              fontSize: '24px',
              fontWeight: 'bold',
              marginBottom: '8px',
              color: 'var(--color-text-primary)'
            }}>
              Something went wrong
            </h1>
            <p style={{ 
              marginBottom: '24px',
              color: 'var(--color-text-secondary)'
            }}>
              We encountered an unexpected error. Please refresh the page and try again.
            </p>
            <button 
              onClick={() => window.location.reload()}
              style={{ 
                padding: '12px 24px',
                fontWeight: '500',
                borderRadius: '8px',
                border: 'none',
                cursor: 'pointer',
                transition: 'opacity 0.2s',
                boxShadow: '0 1px 3px 0 rgba(0, 0, 0, 0.1)',
                backgroundColor: 'var(--color-primary)',
                color: 'white'
              }}
              onMouseOver={(e) => e.currentTarget.style.opacity = '0.9'}
              onMouseOut={(e) => e.currentTarget.style.opacity = '1'}
            >
              Refresh Page
            </button>
          </div>
        </div>
      );
    }

    return this.props.children;
  }
}

export default ErrorBoundary;
