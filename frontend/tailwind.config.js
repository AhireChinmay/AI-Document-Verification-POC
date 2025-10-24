/** @type {import('tailwindcss').Config} */
export default {
  content: ["./index.html", "./src/**/*.{js,jsx,ts,tsx}"],
  theme: {
    extend: {
      colors: {
        success: "#16a34a",
        fail: "#dc2626",
        card: "#0b1020",
        ink: "#0f172a"
      }
    }
  },
  plugins: []
}
