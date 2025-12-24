// frontend/tailwind.config.js - CRITICAL FIX
/** @type {import('tailwindcss').Config} */
module.exports = {
  content: ["./index.html", "./src/**/*.{vue,js,ts,jsx,tsx}"],
  theme: {
    extend: {
      colors: {
        spotify: {
          green: '#1db954',
          black: '#000000',
          gray: {
            900: '#181818',
            800: '#282828',
            700: '#40444b',
            400: '#b3b3b3',
            300: '#696969',
            200: '#a0a0a0',
            100: '#b3b3b3'
          }
        }
      }
    },
  },
  plugins: [],
}
