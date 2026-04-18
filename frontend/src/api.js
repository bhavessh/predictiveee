const API_BASE =
  import.meta.env.VITE_API_BASE_URL ||
  (import.meta.env.PROD
    ? "https://predictiveee.onrender.com"
    : "http://localhost:4000");
export async function fetchZones(city) {
  const url = new URL("/api/zones", API_BASE);
  if (city) url.searchParams.set("city", city);
  const res = await fetch(url.toString());
  if (!res.ok) throw new Error("Failed to load zones");
  return res.json();
}
