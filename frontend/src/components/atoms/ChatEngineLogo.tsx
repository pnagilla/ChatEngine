import React from 'react';

interface ChatEngineLogoProps {
  size?: number;
  className?: string;
}

export const ChatEngineLogo: React.FC<ChatEngineLogoProps> = ({ size = 40, className = '' }) => {
  return (
    <svg
      width={size}
      height={size}
      viewBox="0 0 100 100"
      fill="none"
      xmlns="http://www.w3.org/2000/svg"
      className={className}
    >
      <defs>
        {/* Gradient for the chat bubble */}
        <linearGradient id="bubbleGradient" x1="0%" y1="0%" x2="100%" y2="100%">
          <stop offset="0%" stopColor="#14B8A6" />
          <stop offset="100%" stopColor="#0EA5E9" />
        </linearGradient>

        {/* Gradient for the gear */}
        <linearGradient id="gearGradient" x1="0%" y1="0%" x2="100%" y2="100%">
          <stop offset="0%" stopColor="#F59E0B" />
          <stop offset="100%" stopColor="#EF4444" />
        </linearGradient>

        {/* Drop shadow for depth */}
        <filter id="shadow">
          <feDropShadow dx="0" dy="2" stdDeviation="3" floodOpacity="0.3"/>
        </filter>
      </defs>

      {/* Chat bubble main body - rounded rectangle */}
      <rect
        x="15"
        y="20"
        width="55"
        height="45"
        rx="12"
        ry="12"
        fill="url(#bubbleGradient)"
        filter="url(#shadow)"
      />

      {/* Chat bubble tail - triangular pointer */}
      <path
        d="M 28 65 L 22 75 L 35 65 Z"
        fill="url(#bubbleGradient)"
      />

      {/* Three chat dots inside the bubble */}
      <circle cx="32" cy="42" r="3.5" fill="white" opacity="0.9"/>
      <circle cx="42" cy="42" r="3.5" fill="white" opacity="0.9"/>
      <circle cx="52" cy="42" r="3.5" fill="white" opacity="0.9"/>

      {/* Gear icon in the top-right corner */}
      {/* Gear outer circle background */}
      <circle
        cx="68"
        cy="28"
        r="16"
        fill="white"
        opacity="0.95"
        filter="url(#shadow)"
      />

      {/* Gear shape - 6 teeth */}
      <g transform="translate(68, 28)">
        {/* Gear teeth */}
        <path
          d="M 0,-12 L 3,-10 L 3,-6 L 0,-8 L -3,-6 L -3,-10 Z
             M 8,0 L 10,3 L 6,3 L 8,0 L 6,-3 L 10,-3 Z
             M 0,12 L 3,10 L 3,6 L 0,8 L -3,6 L -3,10 Z
             M -8,0 L -10,3 L -6,3 L -8,0 L -6,-3 L -10,-3 Z
             M 6,-6 L 9,-7 L 7,-4 L 6,-6 L 4,-7 L 7,-9 Z
             M 6,6 L 9,7 L 7,4 L 6,6 L 4,7 L 7,9 Z
             M -6,-6 L -9,-7 L -7,-4 L -6,-6 L -4,-7 L -7,-9 Z
             M -6,6 L -9,7 L -7,4 L -6,6 L -4,7 L -7,9 Z"
          fill="url(#gearGradient)"
        />

        {/* Gear center circle */}
        <circle cx="0" cy="0" r="8" fill="url(#gearGradient)"/>

        {/* Gear inner hole */}
        <circle cx="0" cy="0" r="4" fill="white"/>

        {/* Center dot for detail */}
        <circle cx="0" cy="0" r="1.5" fill="url(#gearGradient)"/>
      </g>

      {/* Gear rotation animation indicator (small highlight) */}
      <circle
        cx="68"
        cy="28"
        r="12"
        stroke="#F59E0B"
        strokeWidth="1"
        fill="none"
        opacity="0.3"
        className="animate-ping-slow"
      />
    </svg>
  );
};
