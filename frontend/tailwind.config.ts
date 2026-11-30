import type { Config } from "tailwindcss";

const config: Config = {
  content: [
    "./app/**/*.{js,ts,jsx,tsx,mdx}",
    "./components/**/*.{js,ts,jsx,tsx,mdx}",
  ],
  theme: {
    extend: {
      colors: {
        brand: {
          primary: "#0A2540",
          secondary: "#FF6B35",
          accent: "#00C48C",
        },
      },
    },
  },
  plugins: [],
};

export default config;
