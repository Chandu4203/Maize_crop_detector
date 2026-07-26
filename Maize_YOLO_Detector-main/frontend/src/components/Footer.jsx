import { Github, Mail } from 'lucide-react';
import logoImage from '../assets/maize_logo.png';

export default function Footer() {
  return (
    <footer style={{ 
      position: 'fixed',
      bottom: 0,
      left: 0,
      right: 0,
      width: '100%',
      padding: '20px 0',
      borderTop: '1px solid var(--color-border)',
      backgroundColor: 'var(--color-surface)',
      zIndex: 40
    }}>
      <div style={{ 
        maxWidth: '1280px',
        margin: '0 auto',
        padding: '0 32px',
        display: 'flex',
        alignItems: 'center',
        justifyContent: 'space-between',
        flexWrap: 'wrap',
        gap: '20px'
      }}>
        
        {/* Logo & Copyright */}
        <div style={{ 
          display: 'flex',
          alignItems: 'center',
          gap: '12px'
        }}>
          <img 
            src={logoImage} 
            alt="Maize Vision Logo" 
            width="32"
            height="32"
            style={{ 
              objectFit: 'contain',
              borderRadius: '50%'
            }}
          />
          <span style={{ 
            fontSize: '13px',
            color: 'var(--color-text-muted)'
          }}>
            © 2026 Maize Vision • Disease Detection System
          </span>
        </div>

        {/* Contact Links */}
        <div style={{ 
          display: 'flex',
          alignItems: 'center',
          gap: '24px'
        }}>
          <a 
            href="mailto:maize-vision@team.com" 
            style={{ 
              display: 'flex',
              alignItems: 'center',
              gap: '6px',
              fontSize: '13px',
              color: 'var(--color-text-secondary)',
              textDecoration: 'none',
              transition: 'opacity 0.2s'
            }}
            onMouseOver={(e) => e.currentTarget.style.opacity = '0.7'}
            onMouseOut={(e) => e.currentTarget.style.opacity = '1'}
          >
            <Mail size={16} />
            maize-vision@team.com
          </a>
          <a 
            href="https://github.com/AdhimulamBhargavSaiViswanath-05/Maize_YOLO_Detector" 
            target="_blank"
            rel="noopener noreferrer"
            style={{ 
              display: 'flex',
              alignItems: 'center',
              gap: '6px',
              fontSize: '13px',
              color: 'var(--color-text-secondary)',
              textDecoration: 'none',
              transition: 'opacity 0.2s'
            }}
            onMouseOver={(e) => e.currentTarget.style.opacity = '0.7'}
            onMouseOut={(e) => e.currentTarget.style.opacity = '1'}
          >
            <Github size={16} />
            View on GitHub
          </a>
        </div>
      </div>
    </footer>
  );
}
