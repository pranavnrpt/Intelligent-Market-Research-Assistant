import express from "express";
import cors from "cors";
import { GoogleGenAI } from "@google/genai";
import dotenv from "dotenv";

dotenv.config();

const app = express();
const PORT = process.env.PORT || 3001;

// Allow requests from the HTML pages served locally
app.use(cors({ origin: "*" }));
app.use(express.json());

// Serve the market-research HTML files as static files
app.use(express.static("."));

// Initialise Gemini client
const ai = new GoogleGenAI({ apiKey: process.env.GEMINI_API_KEY });

/**
 * POST /api/research
 * Body: { prompt: string }
 * Returns: { answer: string, model: string }
 */
app.post("/api/research", async (req, res) => {
  const { prompt } = req.body;

  if (!prompt || typeof prompt !== "string" || !prompt.trim()) {
    return res.status(400).json({ error: "prompt is required" });
  }

  try {
    const systemInstruction =
      "You are InsightIQ, an intelligent market research assistant. " +
      "Provide concise, well-structured market intelligence with key facts, " +
      "trends, and actionable insights. Use bullet points where helpful. " +
      "Always cite confidence levels (High/Medium/Low) for key claims.";

    const response = await ai.models.generateContent({
      model: "gemini-2.0-flash-lite",
      config: { systemInstruction },
      contents: prompt.trim(),
    });

    const answer = response.text ?? "(No response generated)";
    return res.json({ answer, model: "gemini-2.0-flash-lite" });
  } catch (err) {
    console.error("Gemini API error:", err);
    return res
      .status(500)
      .json({ error: err.message ?? "Failed to contact Gemini API" });
  }
});

app.listen(PORT, () => {
  console.log(`\n✅  InsightIQ backend running at http://localhost:${PORT}`);
  console.log(`   Open: http://localhost:${PORT}/index.html\n`);
});
