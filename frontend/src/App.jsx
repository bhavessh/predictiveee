import L from "leaflet";
import "leaflet.heat";
import "leaflet/dist/leaflet.css";
import { useEffect, useMemo, useState } from "react";
import { MapContainer, TileLayer, useMap } from "react-leaflet";
import { fetchZones } from "./api";

const CITIES = ["NCR", "Jaipur", "Pune", "Hyderabad"];
const DEFAULT_CENTER = [28.6139, 77.209];
const DEFAULT_ZOOM = 10;

function HeatLayer({ points }) {
  const map = useMap();

  useEffect(() => {
    if (!map || points.length === 0 || !L.heatLayer) return undefined;
    const layer = L.heatLayer(points, { radius: 60, blur: 30, maxZoom: 12 });
    layer.addTo(map);
    return () => {
      map.removeLayer(layer);
    };
  }, [map, points]);

  return null;
}

export default function App() {
  const [city, setCity] = useState(CITIES[0]);
  const [zones, setZones] = useState([]);
  const [error, setError] = useState("");

  useEffect(() => {
    let cancelled = false;
    setError("");
    fetchZones(city)
      .then((data) => {
        if (!cancelled) setZones(data);
      })
      .catch((err) => {
        if (!cancelled) setError(err.message || "Failed to load");
      });
    return () => {
      cancelled = true;
    };
  }, [city]);

  const heatPoints = useMemo(() => {
    if (!zones.length) return [];
    const maxScore = Math.max(...zones.map((z) => z.score)) || 1;
    return zones.map((z) => [z.geo.lat, z.geo.lng, z.score / maxScore]);
  }, [zones]);

  const mapCenter = useMemo(() => {
    if (!zones.length) return DEFAULT_CENTER;
    const sum = zones.reduce(
      (acc, z) => {
        acc.lat += z.geo.lat;
        acc.lng += z.geo.lng;
        return acc;
      },
      { lat: 0, lng: 0 }
    );
    return [sum.lat / zones.length, sum.lng / zones.length];
  }, [zones]);

  return (
    <div className="page">
      <header className="hero">
        <h1>Growth Velocity Score</h1>
        <p>Predictive signals for high-growth zones</p>
      </header>

      <section className="panel">
        <label>
          City
          <select value={city} onChange={(e) => setCity(e.target.value)}>
            {CITIES.map((c) => (
              <option key={c} value={c}>
                {c}
              </option>
            ))}
          </select>
        </label>

        {error && <div className="error">{error}</div>}

        <div className="map">
          <MapContainer center={mapCenter} zoom={DEFAULT_ZOOM} scrollWheelZoom>
            <TileLayer
              attribution='&copy; <a href="https://www.openstreetmap.org/copyright">OpenStreetMap</a> contributors &copy; <a href="https://carto.com/attributions">CARTO</a>'
              url="https://{s}.basemaps.cartocdn.com/light_all/{z}/{x}/{y}{r}.png"
            />
            <HeatLayer points={heatPoints} />
          </MapContainer>
        </div>

        <div className="grid">
          {zones.map((z) => (
            <div key={`${z.city}-${z.name}`} className="card">
              <div className="title">{z.name}</div>
              <div className="score">Score: {z.score.toFixed(2)}</div>
              <div className="meta">
                Municipal: {z.metrics.municipal_declarations.toFixed(1)}
              </div>
              <div className="meta">
                Listing: {z.metrics.listing_density.toFixed(1)}
              </div>
              <div className="meta">
                Pricing: {z.metrics.pricing_velocity.toFixed(1)}
              </div>
              <div className="meta">
                Rental: {z.metrics.rental_absorption.toFixed(1)}
              </div>
            </div>
          ))}
        </div>
      </section>
    </div>
  );
}
