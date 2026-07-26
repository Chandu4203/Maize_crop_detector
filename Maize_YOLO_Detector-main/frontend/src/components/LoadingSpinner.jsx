export default function LoadingSpinner({ message = "Processing..." }) {
  return (
    <div style={{
      position: 'fixed',
      top: 0,
      left: 0,
      right: 0,
      bottom: 0,
      display: 'flex',
      alignItems: 'center',
      justifyContent: 'center',
      backdropFilter: 'blur(8px)',
      backgroundColor: 'rgba(0, 0, 0, 0.5)',
      zIndex: 50
    }}>
      <div style={{
        borderRadius: '16px',
        padding: '32px',
        boxShadow: '0 25px 50px -12px rgba(0, 0, 0, 0.5)',
        textAlign: 'center',
        maxWidth: '384px',
        margin: '0 16px',
        backgroundColor: 'var(--color-surface)'
      }}>
        {/* Spinner */}
        <div style={{ 
          width: '64px',
          height: '64px',
          border: '4px solid var(--color-primary-bg)',
          borderTopColor: 'var(--color-primary)',
          borderRadius: '50%',
          animation: 'spin 1s linear infinite',
          margin: '0 auto 16px'
        }}></div>
        
        <p style={{
          fontSize: '20px',
          fontWeight: '600',
          marginBottom: '8px',
          color: 'var(--color-text-primary)'
        }}>
          {message}
        </p>
        <p style={{
          fontSize: '14px',
          color: 'var(--color-text-muted)'
        }}>
          Analyzing your maize leaf image...
        </p>
      </div>
      <style>{`
        @keyframes spin {
          to { transform: rotate(360deg); }
        }
      `}</style>
    </div>
  );
}
