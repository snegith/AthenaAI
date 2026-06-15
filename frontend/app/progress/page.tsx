"use client";

import Link from "next/link";
import { FormEvent, useState } from "react";
import { getLearnerProfile, type LearnerProfile } from "@/lib/api";

export default function ProgressPage() {
  const [learnerId, setLearnerId] = useState("learner-1");
  const [profile, setProfile] = useState<LearnerProfile | null>(null);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState("");

  async function handleLoad(e: FormEvent) {
    e.preventDefault();
    setLoading(true);
    setError("");
    try {
      const p = await getLearnerProfile(learnerId);
      setProfile(p);
    } catch (err) {
      setError(err instanceof Error ? err.message : "Failed to load profile");
      setProfile(null);
    } finally {
      setLoading(false);
    }
  }

  const topicScores = profile
    ? profile.score_history.reduce<Record<string, { scores: number[]; dates: string[] }>>((acc, row) => {
        if (!acc[row.topic]) acc[row.topic] = { scores: [], dates: [] };
        acc[row.topic].scores.push(row.score);
        acc[row.topic].dates.push(row.created_at);
        return acc;
      }, {})
    : {};

  return (
    <div className="container">
      <header>
        <h1>Learner Progress</h1>
        <nav>
          <Link href="/">Tutor workspace</Link>
        </nav>
      </header>

      <div className="card" style={{ maxWidth: 480 }}>
        <h2>Load learner profile</h2>
        <form onSubmit={handleLoad}>
          <label htmlFor="learnerId">Learner ID</label>
          <input
            id="learnerId"
            value={learnerId}
            onChange={(e) => setLearnerId(e.target.value)}
            placeholder="e.g. learner-1"
            required
          />
          <button type="submit" disabled={loading}>
            {loading ? "Loading…" : "Load profile"}
          </button>
        </form>
        {error && <p className="error">{error}</p>}
      </div>

      {profile && (
        <div className="grid" style={{ marginTop: "1.5rem" }}>
          <div className="card">
            <h2>{profile.exists ? profile.name : "New learner"}</h2>
            <p style={{ color: "var(--muted)", fontSize: "0.9rem" }}>
              ID: {profile.learner_id} · Style: {profile.teaching_style}
              {profile.subject_goal && <> · Focus: {profile.subject_goal}</>}
            </p>
            {profile.weak_topics.length > 0 && (
              <Link
                href={`/?learner=${profile.learner_id}`}
                style={{ fontSize: "0.85rem", display: "inline-block", marginTop: "0.5rem" }}
              >
                Start session targeting weak areas →
              </Link>
            )}
          </div>

          <div className="grid grid-2">
            <div className="card">
              <h3>Weak topics</h3>
              {profile.weak_topics.length > 0 ? (
                profile.weak_topics.map((t) => (
                  <div key={t.topic} style={{ marginBottom: "0.75rem" }}>
                    <div className="weak-topic">
                      <span>{t.topic}</span>
                      <span>{t.mastery_score.toFixed(0)}%</span>
                    </div>
                    <div className="score-bar">
                      <div
                        className="score-bar-fill"
                        style={{ width: `${Math.min(t.mastery_score, 100)}%`, background: "var(--warn)" }}
                      />
                    </div>
                    <p style={{ fontSize: "0.75rem", color: "var(--muted)" }}>
                      {t.attempts} attempt{t.attempts !== 1 ? "s" : ""} · {t.difficulty}
                    </p>
                  </div>
                ))
              ) : (
                <p className="empty">No weak topics yet — great job!</p>
              )}
            </div>

            <div className="card">
              <h3>Score history</h3>
              {profile.score_history.length > 0 ? (
                <table>
                  <thead>
                    <tr>
                      <th>Topic</th>
                      <th>Score</th>
                      <th>Date</th>
                    </tr>
                  </thead>
                  <tbody>
                    {profile.score_history.map((row, i) => (
                      <tr key={i}>
                        <td>{row.topic}</td>
                        <td>{row.score.toFixed(0)}%</td>
                        <td style={{ color: "var(--muted)", fontSize: "0.8rem" }}>
                          {new Date(row.created_at).toLocaleDateString()}
                        </td>
                      </tr>
                    ))}
                  </tbody>
                </table>
              ) : (
                <p className="empty">No quiz attempts recorded</p>
              )}
            </div>
          </div>

          {Object.keys(topicScores).length > 0 && (
            <div className="card">
              <h3>Per-topic score trend</h3>
              {Object.entries(topicScores).map(([topic, data]) => (
                <div key={topic} style={{ marginBottom: "1rem" }}>
                  <p style={{ fontWeight: 500, marginBottom: "0.35rem" }}>{topic}</p>
                  <div style={{ display: "flex", gap: "4px", alignItems: "flex-end", height: 60 }}>
                    {data.scores.map((score, i) => (
                      <div
                        key={i}
                        title={`${score}% on ${data.dates[i]}`}
                        style={{
                          flex: 1,
                          height: `${Math.max(score * 0.6, 4)}%`,
                          background: score < 60 ? "var(--danger)" : score <= 80 ? "var(--warn)" : "var(--accent-2)",
                          borderRadius: "4px 4px 0 0",
                          minHeight: 4,
                        }}
                      />
                    ))}
                  </div>
                  <p style={{ fontSize: "0.75rem", color: "var(--muted)" }}>
                    {data.scores.map((s) => `${s.toFixed(0)}%`).join(" → ")}
                  </p>
                </div>
              ))}
            </div>
          )}

          {profile.recent_summaries.length > 0 && (
            <div className="card">
              <h3>Recent session summaries (ChromaDB)</h3>
              {profile.recent_summaries.map((s, i) => (
                <div
                  key={i}
                  style={{
                    padding: "0.75rem",
                    background: "var(--surface-2)",
                    borderRadius: 8,
                    marginBottom: "0.5rem",
                    fontSize: "0.9rem",
                  }}
                >
                  <p>{s.summary}</p>
                  {s.metadata && (
                    <p style={{ fontSize: "0.75rem", color: "var(--muted)", marginTop: "0.35rem" }}>
                      Topic: {String(s.metadata.topic ?? "—")} · Score: {String(s.metadata.score ?? "—")}
                    </p>
                  )}
                </div>
              ))}
            </div>
          )}
        </div>
      )}
    </div>
  );
}
