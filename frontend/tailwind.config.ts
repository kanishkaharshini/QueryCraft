import type { Config } from 'tailwindcss';

const config: Config = {
  content: ['./index.html', './src/**/*.{js,ts,jsx,tsx}'],
  theme: {
    extend: {
      colors: {
        'qc-bg': '#111113',
        'qc-sidebar': '#17171B',
        'qc-card': '#1D1D23',
        'qc-elevated': '#24242B',
        'qc-orange': '#E58A35',
        'qc-purple': '#7454A5',
        'qc-text': '#F4F1EC',
        'qc-muted': '#A3A0A8',
        'qc-border': '#34343B',
        'qc-success': '#4A7C59',
        'qc-warning': '#8B6914',
        'qc-error': '#8B2635',
      },
      fontFamily: {
        sans: ['Inter', 'system-ui', 'sans-serif'],
        mono: ['JetBrains Mono', 'Fira Code', 'Consolas', 'monospace'],
      },
      boxShadow: {
        'orange-glow': '0 0 20px rgba(229, 138, 53, 0.25)',
        'orange-glow-sm': '0 0 10px rgba(229, 138, 53, 0.15)',
      },
      animation: {
        'scan': 'scan 2s ease-in-out infinite',
        'pulse-orange': 'pulse-orange 2s ease-in-out infinite',
        'float': 'float 3s ease-in-out infinite',
      },
      keyframes: {
        scan: {
          '0%, 100%': { transform: 'translateY(0)', opacity: '0.6' },
          '50%': { transform: 'translateY(100%)', opacity: '1' },
        },
        'pulse-orange': {
          '0%, 100%': { boxShadow: '0 0 10px rgba(229, 138, 53, 0.1)' },
          '50%': { boxShadow: '0 0 20px rgba(229, 138, 53, 0.4)' },
        },
        float: {
          '0%, 100%': { transform: 'translateY(0px)' },
          '50%': { transform: 'translateY(-6px)' },
        },
      },
    },
  },
  plugins: [],
};

export default config;
