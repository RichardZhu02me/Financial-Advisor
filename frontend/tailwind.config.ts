import type { Config } from "tailwindcss";

const config: Config = {
  content: ["./src/**/*.{ts,tsx}"],
  theme: {
    extend: {
      colors: {
        buy: { DEFAULT: "#22c55e", light: "#bbf7d0" },
        sell: { DEFAULT: "#ef4444", light: "#fecaca" },
        hold: { DEFAULT: "#f59e0b", light: "#fde68a" },
        strongBuy: { DEFAULT: "#16a34a", light: "#86efac" },
        strongSell: { DEFAULT: "#dc2626", light: "#fca5a5" },
      },
    },
  },
  plugins: [],
};

export default config;
