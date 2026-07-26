import { Moon, Sun } from 'lucide-react';
import { useNavigate } from 'react-router-dom';
import { useTheme } from './context/ThemeContext';
import logoImage from './assets/maize_logo.png';

export default function Navbar() {
  const navigate = useNavigate();
  const { theme, toggleTheme } = useTheme();

  return (
    <nav style={{ 
      position: 'sticky',
      top: 0,
      zIndex: 50,
      borderBottom: '1px solid var(--color-border)',
      backdropFilter: 'blur(12px)',
      backgroundColor: 'var(--color-surface)'
    }}>
      <div style={{ 
        maxWidth: '1280px',
        margin: '0 auto',
        padding: '0 32px'
      }}>
        <div style={{ 
          display: 'flex',
          alignItems: 'center',
          justifyContent: 'space-between',
          height: '64px'
        }}>
          
          {/* Logo & Brand */}
          <button 
            onClick={() => navigate("/")}
            style={{
              display: 'flex',
              alignItems: 'center',
              gap: '12px',
              border: 'none',
              background: 'none',
              cursor: 'pointer',
              padding: 0,
              transition: 'opacity 0.2s'
            }}
            onMouseOver={(e) => e.currentTarget.style.opacity = '0.9'}
            onMouseOut={(e) => e.currentTarget.style.opacity = '1'}
          >
            <img 
              src={logoImage} 
              alt="Maize Vision Logo" 
              width="36"
              height="36"
              style={{ 
                objectFit: 'contain',
                borderRadius: '50%'
              }}
            />
            <div style={{ 
              display: 'flex',
              flexDirection: 'column',
              alignItems: 'flex-start'
            }}>
              <span style={{ 
                fontSize: '14px',
                fontWeight: 'bold',
                color: 'var(--color-text-primary)'
              }}>
                Maize Vision
              </span>
              <span style={{ 
                fontSize: '12px',
                color: 'var(--color-text-muted)'
              }}>
                Disease Detection
              </span>
            </div>
          </button>

          {/* Theme Toggle */}
          <button
            onClick={toggleTheme}
            style={{
              width: '40px',
              height: '40px',
              borderRadius: '8px',
              display: 'flex',
              alignItems: 'center',
              justifyContent: 'center',
              border: 'none',
              cursor: 'pointer',
              backgroundColor: 'var(--color-surface-secondary)',
              color: 'var(--color-text-primary)',
              transition: 'transform 0.2s'
            }}
            onMouseOver={(e) => e.currentTarget.style.transform = 'scale(1.05)'}
            onMouseOut={(e) => e.currentTarget.style.transform = 'scale(1)'}
            aria-label="Toggle theme"
          >
            {theme === 'dark' ? (
              <Sun size={20} />
            ) : (
              <Moon size={20} />
            )}
          </button>
        </div>
      </div>
    </nav>
  );
}