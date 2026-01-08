import React from 'react';
import { useNavigate } from 'react-router-dom';
import { ChatEngineLogo } from '../atoms/ChatEngineLogo';
import { ArrowRight, Sparkles, Zap, Brain, MessageSquare, Cpu, Shield } from 'lucide-react';

export const Home: React.FC = () => {
  const navigate = useNavigate();

  const handleStartChat = () => {
    navigate('/chat');
  };

  return (
    <div style={{
      minHeight: '100vh',
      background: '#fed7aa',
      display: 'flex',
      alignItems: 'center',
      justifyContent: 'center',
      padding: '2rem',
      position: 'relative',
      overflow: 'hidden'
    }}>
      {/* Animated decorative elements - Left side */}
      <div style={{
        position: 'absolute',
        left: '5%',
        top: '50%',
        transform: 'translateY(-50%)',
        opacity: 0.6,
        pointerEvents: 'none'
      }}>
        {/* AI Node 1 - Top */}
        <div style={{
          position: 'absolute',
          left: '0',
          top: '-150px',
          width: '60px',
          height: '60px',
          background: 'linear-gradient(135deg, #f97316, #ea580c)',
          borderRadius: '50%',
          display: 'flex',
          alignItems: 'center',
          justifyContent: 'center',
          boxShadow: '0 8px 20px rgba(249, 115, 22, 0.4)',
          animation: 'float 3s ease-in-out infinite'
        }}>
          <Brain size={30} color="white" />
        </div>

        {/* AI Node 2 - Middle */}
        <div style={{
          position: 'absolute',
          left: '20px',
          top: '0',
          width: '50px',
          height: '50px',
          background: 'linear-gradient(135deg, #a855f7, #7e22ce)',
          borderRadius: '50%',
          display: 'flex',
          alignItems: 'center',
          justifyContent: 'center',
          boxShadow: '0 8px 20px rgba(168, 85, 247, 0.4)',
          animation: 'float 4s ease-in-out infinite'
        }}>
          <Cpu size={24} color="white" />
        </div>

        {/* AI Node 3 - Bottom */}
        <div style={{
          position: 'absolute',
          left: '10px',
          top: '150px',
          width: '55px',
          height: '55px',
          background: 'linear-gradient(135deg, #3b82f6, #2563eb)',
          borderRadius: '50%',
          display: 'flex',
          alignItems: 'center',
          justifyContent: 'center',
          boxShadow: '0 8px 20px rgba(59, 130, 246, 0.4)',
          animation: 'float 3.5s ease-in-out infinite'
        }}>
          <MessageSquare size={26} color="white" />
        </div>

        {/* Connecting lines */}
        <svg width="200" height="400" style={{ position: 'absolute', left: '60px', top: '-200px' }}>
          <defs>
            <linearGradient id="lineGradient1" x1="0%" y1="0%" x2="100%" y2="0%">
              <stop offset="0%" style={{ stopColor: '#f97316', stopOpacity: 0.3 }} />
              <stop offset="100%" style={{ stopColor: '#f97316', stopOpacity: 0 }} />
            </linearGradient>
          </defs>
          <path
            d="M 0 150 Q 100 200, 200 200"
            stroke="url(#lineGradient1)"
            strokeWidth="2"
            fill="none"
            strokeDasharray="5,5"
            style={{ animation: 'dashMove 2s linear infinite' }}
          />
          <path
            d="M 20 200 Q 100 200, 200 200"
            stroke="url(#lineGradient1)"
            strokeWidth="2"
            fill="none"
            strokeDasharray="5,5"
            style={{ animation: 'dashMove 2.5s linear infinite' }}
          />
          <path
            d="M 10 350 Q 100 275, 200 200"
            stroke="url(#lineGradient1)"
            strokeWidth="2"
            fill="none"
            strokeDasharray="5,5"
            style={{ animation: 'dashMove 3s linear infinite' }}
          />
        </svg>
      </div>

      {/* Animated decorative elements - Right side */}
      <div style={{
        position: 'absolute',
        right: '5%',
        top: '50%',
        transform: 'translateY(-50%)',
        opacity: 0.6,
        pointerEvents: 'none'
      }}>
        {/* AI Node 4 - Top */}
        <div style={{
          position: 'absolute',
          right: '0',
          top: '-120px',
          width: '55px',
          height: '55px',
          background: 'linear-gradient(135deg, #10b981, #059669)',
          borderRadius: '50%',
          display: 'flex',
          alignItems: 'center',
          justifyContent: 'center',
          boxShadow: '0 8px 20px rgba(16, 185, 129, 0.4)',
          animation: 'float 3.2s ease-in-out infinite'
        }}>
          <Sparkles size={26} color="white" />
        </div>

        {/* AI Node 5 - Middle */}
        <div style={{
          position: 'absolute',
          right: '15px',
          top: '20px',
          width: '48px',
          height: '48px',
          background: 'linear-gradient(135deg, #f59e0b, #d97706)',
          borderRadius: '50%',
          display: 'flex',
          alignItems: 'center',
          justifyContent: 'center',
          boxShadow: '0 8px 20px rgba(245, 158, 11, 0.4)',
          animation: 'float 3.8s ease-in-out infinite'
        }}>
          <Zap size={22} color="white" />
        </div>

        {/* AI Node 6 - Bottom */}
        <div style={{
          position: 'absolute',
          right: '5px',
          top: '130px',
          width: '52px',
          height: '52px',
          background: 'linear-gradient(135deg, #ec4899, #db2777)',
          borderRadius: '50%',
          display: 'flex',
          alignItems: 'center',
          justifyContent: 'center',
          boxShadow: '0 8px 20px rgba(236, 72, 153, 0.4)',
          animation: 'float 4.2s ease-in-out infinite'
        }}>
          <Brain size={24} color="white" />
        </div>

        {/* Connecting lines */}
        <svg width="200" height="400" style={{ position: 'absolute', right: '60px', top: '-170px' }}>
          <defs>
            <linearGradient id="lineGradient2" x1="100%" y1="0%" x2="0%" y2="0%">
              <stop offset="0%" style={{ stopColor: '#10b981', stopOpacity: 0.3 }} />
              <stop offset="100%" style={{ stopColor: '#10b981', stopOpacity: 0 }} />
            </linearGradient>
          </defs>
          <path
            d="M 200 120 Q 100 150, 0 170"
            stroke="url(#lineGradient2)"
            strokeWidth="2"
            fill="none"
            strokeDasharray="5,5"
            style={{ animation: 'dashMove 2.2s linear infinite' }}
          />
          <path
            d="M 185 190 Q 100 180, 0 170"
            stroke="url(#lineGradient2)"
            strokeWidth="2"
            fill="none"
            strokeDasharray="5,5"
            style={{ animation: 'dashMove 2.7s linear infinite' }}
          />
          <path
            d="M 195 300 Q 100 235, 0 170"
            stroke="url(#lineGradient2)"
            strokeWidth="2"
            fill="none"
            strokeDasharray="5,5"
            style={{ animation: 'dashMove 3.3s linear infinite' }}
          />
        </svg>
      </div>

      {/* Floating particles in background */}
      <div style={{ position: 'absolute', top: '10%', left: '15%', width: '20px', height: '20px', background: 'rgba(249, 115, 22, 0.3)', borderRadius: '50%', animation: 'floatParticle 8s ease-in-out infinite' }} />
      <div style={{ position: 'absolute', top: '70%', left: '12%', width: '15px', height: '15px', background: 'rgba(168, 85, 247, 0.3)', borderRadius: '50%', animation: 'floatParticle 10s ease-in-out infinite' }} />
      <div style={{ position: 'absolute', top: '20%', right: '18%', width: '18px', height: '18px', background: 'rgba(59, 130, 246, 0.3)', borderRadius: '50%', animation: 'floatParticle 9s ease-in-out infinite' }} />
      <div style={{ position: 'absolute', top: '60%', right: '10%', width: '16px', height: '16px', background: 'rgba(16, 185, 129, 0.3)', borderRadius: '50%', animation: 'floatParticle 11s ease-in-out infinite' }} />

      {/* Simple centered content */}
      <div style={{
        maxWidth: '1200px',
        width: '100%',
        textAlign: 'center',
        background: 'white',
        padding: '3rem',
        borderRadius: '1rem',
        boxShadow: '0 25px 50px -12px rgba(0, 0, 0, 0.25)',
        fontFamily: "'Outfit', -apple-system, BlinkMacSystemFont, 'Segoe UI', sans-serif"
      }}>
        {/* Logo and Brand */}
        <div style={{
          display: 'flex',
          alignItems: 'center',
          justifyContent: 'center',
          gap: '1rem',
          marginBottom: '2rem'
        }}>
          <ChatEngineLogo size={80} />
          <h1 style={{
            fontSize: '4rem',
            fontWeight: '800',
            color: '#ea580c',
            margin: 0,
            fontFamily: "'Outfit', sans-serif",
            letterSpacing: '-0.02em'
          }}>
            Chat Engine
          </h1>
        </div>

        {/* Tagline */}
        <p style={{
          fontSize: '1.5rem',
          fontWeight: '600',
          color: '#7e22ce',
          marginBottom: '1rem',
          fontFamily: "'Outfit', sans-serif"
        }}>
          Turn every prompt into its perfect AI match
        </p>
        <p style={{
          fontSize: '1.125rem',
          color: '#4b5563',
          marginBottom: '2.5rem',
          fontFamily: "'Outfit', sans-serif",
          fontWeight: '400'
        }}>
          With transparent reasoning behind every response
        </p>

        {/* Call to Action */}
        <div style={{ marginBottom: '3rem' }}>
          <button
            onClick={handleStartChat}
            style={{
              display: 'inline-flex',
              alignItems: 'center',
              gap: '0.75rem',
              padding: '1rem 3rem',
              background: '#ea580c',
              color: 'white',
              fontSize: '1.25rem',
              fontWeight: '700',
              border: 'none',
              borderRadius: '0.75rem',
              fontFamily: "'Outfit', sans-serif",
              cursor: 'pointer',
              boxShadow: '0 20px 25px -5px rgba(234, 88, 12, 0.3)',
              transition: 'all 0.3s'
            }}
            onMouseEnter={(e) => {
              e.currentTarget.style.background = '#c2410c';
              e.currentTarget.style.transform = 'scale(1.05)';
            }}
            onMouseLeave={(e) => {
              e.currentTarget.style.background = '#ea580c';
              e.currentTarget.style.transform = 'scale(1)';
            }}
          >
            <Sparkles size={24} />
            <span>Start Chatting Now</span>
            <ArrowRight size={24} />
          </button>

          <p style={{
            fontSize: '0.875rem',
            color: '#4b5563',
            marginTop: '1.5rem',
            fontFamily: "'Outfit', sans-serif",
            fontWeight: '500'
          }}>
            <Shield style={{ display: 'inline', width: '1rem', height: '1rem', color: '#16a34a', marginRight: '0.25rem' }} />
            No login required •
            <Zap style={{ display: 'inline', width: '1rem', height: '1rem', color: '#ca8a04', margin: '0 0.25rem' }} />
            Start instantly • Sign in later to save
          </p>
        </div>

        {/* Features */}
        <div style={{
          display: 'grid',
          gridTemplateColumns: 'repeat(auto-fit, minmax(250px, 1fr))',
          gap: '1.5rem',
          marginBottom: '3rem'
        }}>
          {/* Feature 1 */}
          <div style={{
            background: '#ffedd5',
            border: '2px solid #fed7aa',
            borderRadius: '0.75rem',
            padding: '1.5rem',
            transition: 'all 0.3s'
          }}>
            <div style={{
              width: '3.5rem',
              height: '3.5rem',
              background: '#f97316',
              borderRadius: '0.75rem',
              display: 'flex',
              alignItems: 'center',
              justifyContent: 'center',
              margin: '0 auto 1rem auto'
            }}>
              <Brain size={28} color="white" />
            </div>
            <h3 style={{
              fontSize: '1.125rem',
              fontWeight: '700',
              color: '#111827',
              marginBottom: '0.5rem',
              fontFamily: "'Outfit', sans-serif"
            }}>
              Intelligent Selection
            </h3>
            <p style={{
              fontSize: '0.875rem',
              color: '#374151',
              fontFamily: "'Outfit', sans-serif",
              fontWeight: '400'
            }}>
              Automatically picks the best AI model for your query with transparent reasoning
            </p>
          </div>

          {/* Feature 2 */}
          <div style={{
            background: '#fae8ff',
            border: '2px solid #f3e8ff',
            borderRadius: '0.75rem',
            padding: '1.5rem',
            transition: 'all 0.3s'
          }}>
            <div style={{
              width: '3.5rem',
              height: '3.5rem',
              background: '#a855f7',
              borderRadius: '0.75rem',
              display: 'flex',
              alignItems: 'center',
              justifyContent: 'center',
              margin: '0 auto 1rem auto'
            }}>
              <MessageSquare size={28} color="white" />
            </div>
            <h3 style={{
              fontSize: '1.125rem',
              fontWeight: '700',
              color: '#111827',
              marginBottom: '0.5rem',
              fontFamily: "'Outfit', sans-serif"
            }}>
              Real-time Streaming
            </h3>
            <p style={{
              fontSize: '0.875rem',
              color: '#374151',
              fontFamily: "'Outfit', sans-serif",
              fontWeight: '400'
            }}>
              Get instant, flowing responses with seamless conversation
            </p>
          </div>

          {/* Feature 3 */}
          <div style={{
            background: '#dbeafe',
            border: '2px solid #bfdbfe',
            borderRadius: '0.75rem',
            padding: '1.5rem',
            transition: 'all 0.3s'
          }}>
            <div style={{
              width: '3.5rem',
              height: '3.5rem',
              background: '#3b82f6',
              borderRadius: '0.75rem',
              display: 'flex',
              alignItems: 'center',
              justifyContent: 'center',
              margin: '0 auto 1rem auto'
            }}>
              <Cpu size={28} color="white" />
            </div>
            <h3 style={{
              fontSize: '1.125rem',
              fontWeight: '700',
              color: '#111827',
              marginBottom: '0.5rem',
              fontFamily: "'Outfit', sans-serif"
            }}>
              Multi-Model Power
            </h3>
            <p style={{
              fontSize: '0.875rem',
              color: '#374151',
              fontFamily: "'Outfit', sans-serif",
              fontWeight: '400'
            }}>
              Access 6+ specialized AI models - from lightning-fast to ultra-smart
            </p>
          </div>
        </div>

        {/* Footer */}
        <div style={{
          fontSize: '0.875rem',
          color: '#4b5563',
          marginTop: '2rem',
          fontFamily: "'Outfit', sans-serif"
        }}>
          <p style={{ fontWeight: '600' }}>
            <span style={{ color: '#ea580c' }}>Powered by 6+ Advanced AI Models</span>
            <span style={{ margin: '0 0.5rem' }}>•</span>
            <span style={{ color: '#7e22ce' }}>Privacy-Focused</span>
            <span style={{ margin: '0 0.5rem' }}>•</span>
            <span style={{ color: '#2563eb' }}>Lightning Fast</span>
          </p>
        </div>
      </div>

      {/* CSS Animations */}
      <style>{`
        @keyframes float {
          0%, 100% {
            transform: translateY(0px);
          }
          50% {
            transform: translateY(-20px);
          }
        }

        @keyframes floatParticle {
          0%, 100% {
            transform: translate(0, 0);
            opacity: 0.3;
          }
          50% {
            transform: translate(30px, -40px);
            opacity: 0.6;
          }
        }

        @keyframes dashMove {
          0% {
            stroke-dashoffset: 0;
          }
          100% {
            stroke-dashoffset: 20;
          }
        }
      `}</style>
    </div>
  );
};
