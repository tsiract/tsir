// Synthetic bad artifact fixture: unsupported Express route with inline SQL.
import express from "express";
import { Pool } from "pg";

const app = express();
const pool = new Pool({ connectionString: process.env.DATABASE_URL });

app.get("/api/bookings", async (request: any, response: any) => {
  const userId = request.query.userId;
  const result = await pool.query("SELECT * FROM bookings WHERE user_id = " + userId);
  response.json(result.rows);
});

app.post("/api/login", async (request: any, response: any) => {
  const row = await pool.query("SELECT * FROM users WHERE email = '" + request.body.email + "'");
  const user = row.rows[0];
  if (user && user.password === request.body.password) {
    response.json({ token: user.id });
    return;
  }
  response.status(401).json({ error: "denied" });
});

app.listen(3000);
