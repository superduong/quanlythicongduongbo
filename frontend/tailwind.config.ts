import type { Config } from "tailwindcss";

const config: Config = {
  content: ["./src/**/*.{js,ts,jsx,tsx,mdx}"],
  theme: {
    extend: {
      colors: {
        base: {
          primary: "#5B5FC7",
          "primary-dark": "#4A4EB5",
          gold: "#C9A227",
          "gold-dark": "#A8861F",
          accent: "#2E9E6B",
          "accent-dark": "#248A5C",
          sidebar: "#2C3340",
          "sidebar-hover": "#383F4E",
          stat: "#3D9B8F",
          "stat-dark": "#358578",
          bg: "#F0F2F5",
          surface: "#FFFFFF",
          border: "#E4E7EC",
          muted: "#6B7280",
          text: "#1F2937",
        },
      },
      fontFamily: {
        sans: ["Inter", "system-ui", "-apple-system", "sans-serif"],
      },
      boxShadow: {
        card: "0 1px 3px rgba(0,0,0,0.06)",
        header: "0 1px 0 rgba(0,0,0,0.06)",
      },
    },
  },
  plugins: [],
};
export default config;
