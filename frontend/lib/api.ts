const API_BASE = process.env.NEXT_PUBLIC_API_URL || "http://localhost:8000";

export interface QuizQuestion {
  question: string;
  options: string[];
}

export interface Reflection {
  what_worked?: string;
  what_to_improve?: string;
  teaching_style_adjustment?: string;
  learner_engagement?: string;
}

export interface MasteryPlanStep {
  title: string;
  objective: string;
  milestones: string[];
  estimated_time: string;
}

export interface StudySource {
  title: string;
  url: string;
  snippet: string;
  source_type: string;
}

export interface Session {
  session_id: string;
  learner_id: string;
  status: string;
  current_topic: string;
  difficulty: string;
  teaching_content: string;
  quiz_questions: QuizQuestion[];
  score: number | null;
  next_action: string;
  weak_topics: Array<{
    topic: string;
    mastery_score: number;
    attempts: number;
    difficulty: string;
  }>;
  reflection: Reflection | null;
  knowledge_assessment: string;
  learning_plan: string[];
  mastery_plan: MasteryPlanStep[];
  study_sources: StudySource[];
  step_brief: string;
  session_summary: string;
}

export interface LearnerProfile {
  learner_id: string;
  exists: boolean;
  name: string | null;
  subject_goal: string | null;
  teaching_style: string;
  weak_topics: Array<{
    topic: string;
    mastery_score: number;
    attempts: number;
    difficulty: string;
    last_attempted?: string;
  }>;
  score_history: Array<{
    topic: string;
    score: number;
    session_id: string;
    created_at: string;
  }>;
  recent_summaries: Array<{
    summary: string;
    metadata: Record<string, unknown>;
  }>;
}

export interface CreateSessionPayload {
  learner_id: string;
  learner_name: string;
  subject: string;
  difficulty: "beginner" | "medium" | "advanced";
}

async function request<T>(path: string, options?: RequestInit): Promise<T> {
  let res: Response;
  try {
    res = await fetch(`${API_BASE}${path}`, {
      headers: { "Content-Type": "application/json", ...options?.headers },
      ...options,
    });
  } catch {
    throw new Error(
      "Cannot reach the backend at " +
        API_BASE +
        ". Make sure it is running on port 8000. Quiz submit can take 30–60 seconds with Groq."
    );
  }
  if (!res.ok) {
    const err = await res.json().catch(() => ({ detail: res.statusText }));
    const detail = err.detail;
    const message =
      typeof detail === "string"
        ? detail
        : Array.isArray(detail)
          ? detail.map((d: { msg?: string }) => d.msg).join(", ")
          : "Request failed";
    throw new Error(message);
  }
  return res.json();
}

export function createSession(payload: CreateSessionPayload): Promise<Session> {
  return request<Session>("/sessions", {
    method: "POST",
    body: JSON.stringify(payload),
  });
}

export function readyForQuiz(sessionId: string): Promise<Session> {
  return request<Session>(`/sessions/${sessionId}/ready`, {
    method: "POST",
  });
}

export function submitAnswers(sessionId: string, answers: number[]): Promise<Session> {
  return request<Session>(`/sessions/${sessionId}/answer`, {
    method: "POST",
    body: JSON.stringify({ answers }),
  });
}

export function getSession(sessionId: string): Promise<Session> {
  return request<Session>(`/sessions/${sessionId}`);
}

export function getLearnerProfile(learnerId: string): Promise<LearnerProfile> {
  return request<LearnerProfile>(`/learners/${learnerId}/profile`);
}
