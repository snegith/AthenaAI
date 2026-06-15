"use client";

import Link from "next/link";
import { FormEvent, useState } from "react";
import {
  createSession,
  readyForQuiz,
  submitAnswers,
  type MasteryPlanStep,
  type Session,
  type StudySource,
} from "@/lib/api";

type Difficulty = "beginner" | "medium" | "advanced";

const difficulties: Array<{ value: Difficulty; label: string; description: string }> = [
  { value: "beginner", label: "Beginner", description: "Start from fundamentals." },
  { value: "medium", label: "Medium", description: "Practice with guided depth." },
  { value: "advanced", label: "Advanced", description: "Move faster with harder checks." },
];

function nextActionBadge(action: string) {
  if (!action) return null;
  const cls =
    action === "revise_topic"
      ? "badge badge-revise"
      : action === "next_topic"
        ? "badge badge-next"
        : action === "harder_difficulty"
          ? "badge badge-harder"
          : "badge badge-waiting";
  const label =
    action === "revise_topic"
      ? "Revise topic"
      : action === "next_topic"
        ? "Next topic"
        : action === "harder_difficulty"
          ? "Harder difficulty"
          : action;
  return <span className={cls}>{label}</span>;
}

function MasteryPlan({ steps }: { steps: MasteryPlanStep[] }) {
  if (!steps.length) return <p className="empty">The agent is preparing a mastery plan.</p>;
  return (
    <div className="plan-list">
      {steps.map((step, index) => (
        <article key={`${step.title}-${index}`} className="plan-step">
          <div className="plan-step-header">
            <span className="badge badge-waiting">Step {index + 1}</span>
            <span className="empty">{step.estimated_time}</span>
          </div>
          <h3>{step.title}</h3>
          <p>{step.objective}</p>
          {step.milestones.length > 0 && (
            <ul>
              {step.milestones.map((milestone, milestoneIndex) => (
                <li key={milestoneIndex}>{milestone}</li>
              ))}
            </ul>
          )}
        </article>
      ))}
    </div>
  );
}

function StudySources({ sources }: { sources: StudySource[] }) {
  if (!sources.length) return <p className="empty">No external sources available yet.</p>;
  return (
    <div className="source-grid">
      {sources.map((source, index) => (
        <article key={`${source.title}-${index}`} className="source-card">
          <div className="source-type">{source.source_type.replace("_", " ")}</div>
          <h3>{source.title}</h3>
          <p>{source.snippet}</p>
          {source.url ? (
            <a href={source.url} target="_blank" rel="noreferrer">
              Open source
            </a>
          ) : (
            <span className="empty">Search suggestion only</span>
          )}
        </article>
      ))}
    </div>
  );
}

export default function TutorPage() {
  const [learnerId, setLearnerId] = useState("learner-1");
  const [learnerName, setLearnerName] = useState("Alex");
  const [subject, setSubject] = useState("Python programming");
  const [difficulty, setDifficulty] = useState<Difficulty>("beginner");
  const [session, setSession] = useState<Session | null>(null);
  const [selectedAnswers, setSelectedAnswers] = useState<number[]>([]);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState("");

  async function handleStart(e: FormEvent) {
    e.preventDefault();
    setLoading(true);
    setError("");
    try {
      const s = await createSession({ learner_id: learnerId, learner_name: learnerName, subject, difficulty });
      setSession(s);
      setSelectedAnswers([]);
    } catch (err) {
      setError(err instanceof Error ? err.message : "Failed to start session");
    } finally {
      setLoading(false);
    }
  }

  async function handleReadyForQuiz() {
    if (!session) return;
    setLoading(true);
    setError("");
    try {
      const s = await readyForQuiz(session.session_id);
      setSession(s);
      setSelectedAnswers(new Array(s.quiz_questions.length).fill(-1));
    } catch (err) {
      setError(err instanceof Error ? err.message : "Failed to generate quiz");
    } finally {
      setLoading(false);
    }
  }

  async function handleSubmitQuiz(e: FormEvent) {
    e.preventDefault();
    if (!session) return;
    if (selectedAnswers.some((a) => a < 0)) {
      setError("Please answer all questions.");
      return;
    }
    setLoading(true);
    setError("");
    try {
      const s = await submitAnswers(session.session_id, selectedAnswers);
      setSession(s);
      setSelectedAnswers([]);
    } catch (err) {
      setError(err instanceof Error ? err.message : "Failed to submit answers");
    } finally {
      setLoading(false);
    }
  }

  function selectAnswer(qIdx: number, optIdx: number) {
    setSelectedAnswers((prev) => {
      const next = [...prev];
      next[qIdx] = optIdx;
      return next;
    });
  }

  const canStudy = session?.status === "waiting_for_study";
  const canQuiz = session?.status === "waiting_for_answers";

  return (
    <div className="container">
      <header>
        <h1>Study Session Agent</h1>
        <nav>
          <Link href="/progress">Progress &amp; Memory</Link>
        </nav>
      </header>

      <div className="grid grid-2">
        <main>
          {!session ? (
            <div className="card">
              <h2>Start a session</h2>
              <form onSubmit={handleStart}>
                <label htmlFor="learnerId">Learner ID</label>
                <input id="learnerId" value={learnerId} onChange={(e) => setLearnerId(e.target.value)} required />
                <label htmlFor="learnerName">Name</label>
                <input id="learnerName" value={learnerName} onChange={(e) => setLearnerName(e.target.value)} required />
                <label htmlFor="subject">Topic or subject</label>
                <input id="subject" value={subject} onChange={(e) => setSubject(e.target.value)} required />

                <label>Difficulty</label>
                <div className="difficulty-grid">
                  {difficulties.map((item) => (
                    <button
                      key={item.value}
                      type="button"
                      className={`difficulty-card ${difficulty === item.value ? "selected" : ""}`}
                      onClick={() => setDifficulty(item.value)}
                    >
                      <strong>{item.label}</strong>
                      <span>{item.description}</span>
                    </button>
                  ))}
                </div>

                <button type="submit" disabled={loading}>
                  {loading ? "Building plan..." : "Build mastery plan"}
                </button>
              </form>
              {error && <p className="error">{error}</p>}
            </div>
          ) : (
            <>
              <div className="card">
                <div className="session-heading">
                  <div>
                    <h2>{session.current_topic}</h2>
                    {session.knowledge_assessment && <p className="empty">{session.knowledge_assessment}</p>}
                  </div>
                  <span className="badge badge-waiting">{session.difficulty}</span>
                </div>
              </div>

              <div className="card">
                <h2>Mastery plan</h2>
                <MasteryPlan steps={session.mastery_plan} />
              </div>

              <div className="card">
                <h2>Study sources</h2>
                <p className="empty" style={{ marginBottom: "0.75rem" }}>
                  Use these resources to study the current topic in detail. When ready, generate the quiz.
                </p>
                <StudySources sources={session.study_sources} />
                {canStudy && (
                  <button style={{ marginTop: "1rem" }} onClick={handleReadyForQuiz} disabled={loading}>
                    {loading ? "Generating quiz..." : "Ready for quiz"}
                  </button>
                )}
                {error && <p className="error">{error}</p>}
              </div>

              {session.score !== null && session.score > 0 && (
                <div className="card">
                  <h3>Last quiz score: {session.score.toFixed(0)}%</h3>
                  {session.reflection && (
                    <div style={{ fontSize: "0.9rem", color: "var(--muted)" }}>
                      <p><strong>Worked:</strong> {session.reflection.what_worked}</p>
                      <p><strong>Improve:</strong> {session.reflection.what_to_improve}</p>
                    </div>
                  )}
                  {session.next_action && <div style={{ marginTop: "0.75rem" }}>Next step: {nextActionBadge(session.next_action)}</div>}
                </div>
              )}

              {canQuiz && session.quiz_questions.length > 0 && (
                <div className="card">
                  <h2>Quiz</h2>
                  <form onSubmit={handleSubmitQuiz}>
                    {session.quiz_questions.map((q, qi) => (
                      <div key={qi} style={{ marginBottom: "1.25rem" }}>
                        <p style={{ fontWeight: 500, marginBottom: "0.5rem" }}>{qi + 1}. {q.question}</p>
                        {q.options.map((opt, oi) => (
                          <label key={oi} className={`quiz-option ${selectedAnswers[qi] === oi ? "selected" : ""}`}>
                            <input
                              type="radio"
                              name={`q-${qi}`}
                              checked={selectedAnswers[qi] === oi}
                              onChange={() => selectAnswer(qi, oi)}
                            />
                            {opt}
                          </label>
                        ))}
                      </div>
                    ))}
                    <button type="submit" disabled={loading}>
                      {loading ? "Grading & planning next step..." : "Submit answers"}
                    </button>
                  </form>
                  {error && <p className="error">{error}</p>}
                </div>
              )}

              <button
                className="secondary"
                style={{ marginTop: "0.5rem" }}
                onClick={() => {
                  setSession(null);
                  setSelectedAnswers([]);
                  setError("");
                }}
              >
                New session
              </button>
            </>
          )}
        </main>

        <aside>
          <div className="card">
            <h3>Session status</h3>
            {session ? (
              <>
                <p style={{ fontSize: "0.85rem", color: "var(--muted)" }}>ID: {session.session_id.slice(0, 8)}...</p>
                <p>Status: <strong>{session.status.replaceAll("_", " ")}</strong></p>
                {session.next_action && <p style={{ marginTop: "0.5rem" }}>Routing: {nextActionBadge(session.next_action)}</p>}
              </>
            ) : (
              <p className="empty">No active session</p>
            )}
          </div>

          <div className="card">
            <h3>Weak topics</h3>
            {session?.weak_topics && session.weak_topics.length > 0 ? (
              session.weak_topics.map((t) => (
                <div key={t.topic} className="weak-topic">
                  <span>{t.topic}</span>
                  <span style={{ color: "var(--warn)" }}>{t.mastery_score.toFixed(0)}%</span>
                </div>
              ))
            ) : (
              <p className="empty">Complete a quiz to track weak areas</p>
            )}
            <Link href="/progress" style={{ display: "block", marginTop: "0.75rem", fontSize: "0.85rem" }}>
              View full progress →
            </Link>
          </div>
        </aside>
      </div>
    </div>
  );
}
