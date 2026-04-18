import L from "leaflet";
import React from "react";
import { createRoot } from "react-dom/client";
import App from "./App.jsx";
import "./styles.css";

const root = createRoot(document.getElementById("root"));

const loadHeatPlugin = () =>
  new Promise((resolve, reject) => {
    if (typeof window !== "undefined" && window.L && window.L.heatLayer) {
      console.info("leaflet.heat already available");
      resolve();
      return;
    }

    const script = document.createElement("script");
    script.src = "https://unpkg.com/leaflet.heat/dist/leaflet-heat.js";
    script.async = true;
    script.onload = () => {
      console.info("leaflet.heat loaded", !!window.L?.heatLayer);
      resolve();
    };
    script.onerror = () => {
      console.error("leaflet.heat failed to load");
      reject(new Error("Failed to load leaflet.heat"));
    };
    document.head.appendChild(script);
  });

const boot = async () => {
  if (typeof window !== "undefined") {
    window.L = L;
  }
  await loadHeatPlugin();
  root.render(
    <React.StrictMode>
      <App />
    </React.StrictMode>
  );
};

boot();
