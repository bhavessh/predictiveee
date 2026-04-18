import { useEffect, useState } from "react";
import { fetchZones } from "./api";

const CITIES = ["NCR", "Jaipur", "Pune", "Hyderabad"];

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
