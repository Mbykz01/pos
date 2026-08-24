/** @type {import('tailwindcss').Config} */
module.exports = {
  content: [
    './templates/**/*.html',
    './*/templates/**/*.html',
  ],
  theme: {
    extend: {
      colors: {
        ledger: {
          DEFAULT: '#0F4C3A',
          dark: '#0A3528',
          light: '#1B6B52',
        },
        naira: {
          DEFAULT: '#C8932F',
          light: '#E0B463',
          dark: '#9C7222',
        },
        paper: {
          DEFAULT: '#FAF6EC',
          card: '#FFFFFF',
        },
        ink: {
          DEFAULT: '#241F18',
          soft: '#5B5448',
        },
        alert: {
          DEFAULT: '#B5482F',
        },
      },
      fontFamily: {
        display: ['Fraunces', 'Georgia', 'serif'],
        sans: ['"Inter"', 'system-ui', 'sans-serif'],
        mono: ['"IBM Plex Mono"', 'ui-monospace', 'monospace'],
      },
      boxShadow: {
        card: '0 1px 2px rgba(36, 31, 24, 0.06), 0 4px 14px rgba(36, 31, 24, 0.06)',
      },
    },
  },
  plugins: [],
}
