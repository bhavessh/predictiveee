const mongoose = require("mongoose");

const metricsSchema = new mongoose.Schema(
  {
    municipal_declarations: { type: Number, required: true },
    listing_density: { type: Number, required: true },
    pricing_velocity: { type: Number, required: true },
    rental_absorption: { type: Number, required: true }
  },
  { _id: false }
);

const zoneSchema = new mongoose.Schema(
  {
    city: { type: String, required: true, index: true },
    name: { type: String, required: true },
    geo: {
      lat: { type: Number, required: true },
      lng: { type: Number, required: true }
    },
    metrics: { type: metricsSchema, required: true },
    score: { type: Number, required: true },
    sourceTimestamp: { type: String, required: true }
  },
  { timestamps: true }
);

zoneSchema.index({ city: 1, name: 1 }, { unique: true });

module.exports = mongoose.model("Zone", zoneSchema);
