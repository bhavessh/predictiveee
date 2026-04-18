const express = require("express");
const Zone = require("../models/Zone");

const router = express.Router();

router.get("/zones", async (req, res) => {
  try {
    const { city } = req.query;
    const filter = city ? { city: new RegExp(`^${city}$`, "i") } : {};
    const zones = await Zone.find(filter).sort({ score: -1 });
    res.json(zones);
  } catch (err) {
    res.status(500).json({ error: "Failed to fetch zones" });
  }
});

router.get("/zones/:id", async (req, res) => {
  try {
    const zone = await Zone.findById(req.params.id);
    if (!zone) return res.status(404).json({ error: "Not found" });
    res.json(zone);
  } catch (err) {
    res.status(500).json({ error: "Failed to fetch zone" });
  }
});

router.post("/ingest", async (req, res) => {
  try {
    const payload = req.body;
    if (!payload || !Array.isArray(payload.zones)) {
      return res.status(400).json({ error: "zones array required" });
    }

    const ops = payload.zones.map((z) => ({
      updateOne: {
        filter: { city: z.city, name: z.name },
        update: {
          $set: {
            city: z.city,
            name: z.name,
            geo: z.geo,
            metrics: z.metrics,
            score: z.score,
            sourceTimestamp: z.sourceTimestamp
          }
        },
        upsert: true
      }
    }));

    if (ops.length === 0) {
      return res.json({ ok: true, upserted: 0 });
    }

    const result = await Zone.bulkWrite(ops, { ordered: false });
    res.json({ ok: true, upserted: result.upsertedCount || 0 });
  } catch (err) {
    res.status(500).json({ error: "Ingest failed" });
  }
});

module.exports = router;
