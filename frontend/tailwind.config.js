/** @type {import('tailwindcss').Config} */
export default {
  content: [
    "./index.html",
    "./src/**/*.{js,ts,jsx,tsx}",
  ],
  darkMode: 'class',
  theme: {
    extend: {
      colors: {
        navy: {
          900: '#060E1E',
          800: '#0B1B3D',
          700: '#112B5E',
          600: '#1B3B7E',
        },
        brand: {
          50: '#EBF5FF',
          100: '#E1EFFE',
          200: '#C3DDFD',
          300: '#A4CAFE',
          400: '#76A9FA',
          500: '#3F83F8',
          600: '#1C64F2',
          700: '#1A56DB',
          800: '#1E429F',
          900: '#233876',
        },
        shadowRed: '#EF4444',
        moderateYellow: '#F59E0B',
        goodGreen: '#10B981',
      }
    },
  },
  plugins: [],
}
