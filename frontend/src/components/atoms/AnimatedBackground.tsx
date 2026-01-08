import React from 'react';

export const AnimatedBackground: React.FC = () => {
  return (
    <div className="absolute inset-0 overflow-hidden pointer-events-none">
      {/* Animated SVG Background showing model evaluation flow */}
      <svg className="absolute inset-0 w-full h-full" xmlns="http://www.w3.org/2000/svg">
        <defs>
          {/* Gradient definitions */}
          <linearGradient id="orangeGradient" x1="0%" y1="0%" x2="100%" y2="0%">
            <stop offset="0%" stopColor="#ff6b35" />
            <stop offset="100%" stopColor="#f7931e" />
          </linearGradient>
          <linearGradient id="purpleGradient" x1="0%" y1="0%" x2="100%" y2="0%">
            <stop offset="0%" stopColor="#9333ea" />
            <stop offset="100%" stopColor="#c026d3" />
          </linearGradient>
          <linearGradient id="blueGradient" x1="0%" y1="0%" x2="100%" y2="0%">
            <stop offset="0%" stopColor="#3b82f6" />
            <stop offset="100%" stopColor="#06b6d4" />
          </linearGradient>

          {/* Glowing effect filter */}
          <filter id="glow">
            <feGaussianBlur stdDeviation="3" result="coloredBlur"/>
            <feMerge>
              <feMergeNode in="coloredBlur"/>
              <feMergeNode in="SourceGraphic"/>
            </feMerge>
          </filter>
        </defs>

        {/* Left branch - Model 1 */}
        <g className="model-branch">
          <circle cx="15%" cy="30%" r="20" fill="url(#orangeGradient)" opacity="0.2">
            <animate attributeName="opacity" values="0.2;0.8;0.2" dur="4s" repeatCount="indefinite" begin="0s"/>
          </circle>
          <path
            d="M 15% 30% Q 40% 35%, 50% 50%"
            stroke="url(#orangeGradient)"
            strokeWidth="3"
            fill="none"
            opacity="0.3"
            filter="url(#glow)"
          >
            <animate attributeName="stroke-dasharray" values="0,500;500,0" dur="4s" repeatCount="indefinite" begin="0s"/>
            <animate attributeName="opacity" values="0.3;1;0.3" dur="4s" repeatCount="indefinite" begin="0s"/>
          </path>
        </g>

        {/* Top branch - Model 2 */}
        <g className="model-branch">
          <circle cx="35%" cy="15%" r="20" fill="url(#purpleGradient)" opacity="0.2">
            <animate attributeName="opacity" values="0.2;0.8;0.2" dur="4s" repeatCount="indefinite" begin="1s"/>
          </circle>
          <path
            d="M 35% 15% Q 42% 30%, 50% 50%"
            stroke="url(#purpleGradient)"
            strokeWidth="3"
            fill="none"
            opacity="0.3"
            filter="url(#glow)"
          >
            <animate attributeName="stroke-dasharray" values="0,500;500,0" dur="4s" repeatCount="indefinite" begin="1s"/>
            <animate attributeName="opacity" values="0.3;1;0.3" dur="4s" repeatCount="indefinite" begin="1s"/>
          </path>
        </g>

        {/* Right branch - Model 3 */}
        <g className="model-branch">
          <circle cx="85%" cy="30%" r="20" fill="url(#blueGradient)" opacity="0.2">
            <animate attributeName="opacity" values="0.2;0.8;0.2" dur="4s" repeatCount="indefinite" begin="2s"/>
          </circle>
          <path
            d="M 85% 30% Q 60% 35%, 50% 50%"
            stroke="url(#blueGradient)"
            strokeWidth="3"
            fill="none"
            opacity="0.3"
            filter="url(#glow)"
          >
            <animate attributeName="stroke-dasharray" values="0,500;500,0" dur="4s" repeatCount="indefinite" begin="2s"/>
            <animate attributeName="opacity" values="0.3;1;0.3" dur="4s" repeatCount="indefinite" begin="2s"/>
          </path>
        </g>

        {/* Bottom branch - Model 4 */}
        <g className="model-branch">
          <circle cx="65%" cy="15%" r="20" fill="url(#orangeGradient)" opacity="0.2">
            <animate attributeName="opacity" values="0.2;0.8;0.2" dur="4s" repeatCount="indefinite" begin="1.5s"/>
          </circle>
          <path
            d="M 65% 15% Q 58% 30%, 50% 50%"
            stroke="url(#orangeGradient)"
            strokeWidth="3"
            fill="none"
            opacity="0.3"
            filter="url(#glow)"
          >
            <animate attributeName="stroke-dasharray" values="0,500;500,0" dur="4s" repeatCount="indefinite" begin="1.5s"/>
            <animate attributeName="opacity" values="0.3;1;0.3" dur="4s" repeatCount="indefinite" begin="1.5s"/>
          </path>
        </g>

        {/* Central merged answer box */}
        <g className="answer-box">
          <rect
            x="47%"
            y="47%"
            width="6%"
            height="6%"
            rx="8"
            fill="url(#orangeGradient)"
            opacity="0.4"
            filter="url(#glow)"
          >
            <animate attributeName="opacity" values="0.4;1;0.4" dur="2s" repeatCount="indefinite" begin="3s"/>
            <animate attributeName="fill" values="url(#orangeGradient);url(#purpleGradient);url(#blueGradient);url(#orangeGradient)" dur="6s" repeatCount="indefinite"/>
          </rect>
        </g>

        {/* Floating particles */}
        <circle cx="20%" cy="70%" r="4" fill="#ff6b35" opacity="0.4">
          <animate attributeName="cy" values="70%;20%;70%" dur="8s" repeatCount="indefinite"/>
          <animate attributeName="opacity" values="0.4;0.8;0.4" dur="8s" repeatCount="indefinite"/>
        </circle>
        <circle cx="80%" cy="75%" r="3" fill="#9333ea" opacity="0.4">
          <animate attributeName="cy" values="75%;25%;75%" dur="10s" repeatCount="indefinite"/>
          <animate attributeName="opacity" values="0.4;0.8;0.4" dur="10s" repeatCount="indefinite"/>
        </circle>
        <circle cx="40%" cy="80%" r="5" fill="#3b82f6" opacity="0.4">
          <animate attributeName="cy" values="80%;30%;80%" dur="12s" repeatCount="indefinite"/>
          <animate attributeName="opacity" values="0.4;0.8;0.4" dur="12s" repeatCount="indefinite"/>
        </circle>
        <circle cx="60%" cy="85%" r="4" fill="#f7931e" opacity="0.4">
          <animate attributeName="cy" values="85%;35%;85%" dur="9s" repeatCount="indefinite"/>
          <animate attributeName="opacity" values="0.4;0.8;0.4" dur="9s" repeatCount="indefinite"/>
        </circle>
      </svg>

      {/* Gradient overlay for depth */}
      <div className="absolute inset-0 bg-gradient-to-br from-orange-50/50 via-purple-50/30 to-blue-50/50 dark:from-orange-950/20 dark:via-purple-950/10 dark:to-blue-950/20"></div>
    </div>
  );
};
