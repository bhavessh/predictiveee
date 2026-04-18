const mongoose = require("mongoose");

let isConnected = false;

async function connectMongo() {
  if (isConnected) return;
  const url = process.env.MONGO_URL;
  if (!url) {
    throw new Error("MONGO_URL is required");
  }
  await mongoose.connect(url);
  isConnected = true;
}

module.exports = { connectMongo };
