import * as React from "react";

type Props = React.SVGProps<SVGSVGElement> & { size?: number };

export function GeminiSparkSVG({ size = 32, ...props }: Props) {
  return (
    <svg
      width={size}
      height={size}
      viewBox="0 0 64 64"
      fill="none"
      xmlns="http://www.w3.org/2000/svg"
      aria-hidden
      {...props}
    >
      <defs>
        <linearGradient id="tataBlue" x1="0%" y1="0%" x2="100%" y2="100%">
          <stop offset="0%" stopColor="#1F4E8C" />
          <stop offset="100%" stopColor="#0D2C54" />
        </linearGradient>
      </defs>
      
      {/* Background circle */}
      <circle cx="32" cy="32" r="30" fill="url(#tataBlue)" />
      
      {/* TATA text */}
      <text
        x="32"
        y="38"
        fontFamily="Arial, sans-serif"
        fontSize="18"
        fontWeight="bold"
        fill="white"
        textAnchor="middle"
        letterSpacing="1"
      >
        TATA
      </text>
      
      {/* Decorative line above */}
      <line
        x1="12"
        y1="22"
        x2="52"
        y2="22"
        stroke="white"
        strokeWidth="2"
      />
      
      {/* Decorative line below */}
      <line
        x1="12"
        y1="44"
        x2="52"
        y2="44"
        stroke="white"
        strokeWidth="2"
      />
    </svg>
  );
}

export default GeminiSparkSVG;