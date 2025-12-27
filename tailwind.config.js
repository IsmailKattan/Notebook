/** @type {import('tailwindcss').Config} */
module.exports = {
  content: [
    "./app/templates/**/*.html",
    "./app  /static/**/*.js"
  ],
  theme: {
    extend: {
      colors: {
        "company-logo": "#51a8b1",
        "header-bg" : "#f8fafc",
        "item-hover" : "#cfeaed"
      },
      width: {
        "search-bar" : "30rem"
      }
    },
  },
  plugins: [],
}