export type UserRole = "student" | "admin" | "super_admin";

export type ApprovalStatus = "pending" | "approved" | "rejected";

export interface TokenResponse {
  access_token: string;
  token_type: string;
  user_id: number;
  role: UserRole;
  full_name: string;
  email?: string | null;
  phone_number?: string | null;
  approval_status?: ApprovalStatus | null;
}

export interface Topic {
  id: number;
  topic_id: string;
  title: string;
  subject: string;
  description?: string | null;
  difficulty: string;
  is_active: boolean;
}

// types/index.ts
export interface TopicProgressItem {
  topic_id: string;
  title: string;
  status: "not_started" | "in_progress" | "completed";
  mastery_score: number;
  questions_attempted: number;
  questions_correct: number;
}

export interface SubjectProgressSummary {
  subject: string;
  total_topics: number;
  completed_topics: number;
  in_progress_topics: number;
  not_started_topics: number;
  percent_complete: number;
  topics: TopicProgressItem[];
}

export interface AssessmentQuestion {
  id: string;
  question: string;
  options: string[];
}

export interface TopicAssessmentStart {
  assessment_id: number;
  topic_id: string;
  questions: AssessmentQuestion[];
}

export interface TopicAssessmentResult {
  assessment_id: number;
  topic_id: string;
  score_percent: number;
  passed: boolean;
  total_questions: number;
  correct_count: number;
}

export interface DailyQuizStart {
  quiz_id: number;
  quiz_date: string;
  questions: AssessmentQuestion[];
}

export interface DailyQuizResult {
  quiz_id: number;
  quiz_date: string;
  score_percent: number;
  total_questions: number;
  correct_count: number;
}

export interface SubtopicRead {
  id: number;
  topic_id: string;
  subtopic_id: string;
  title: string;
  description?: string | null;
  order_index: number;
  is_required: boolean;
  status: "not_started" | "in_progress" | "completed" | string;
}

export interface TopicOutline {
  topic_id: string;
  title: string;
  total_required: number;
  completed_required: number;
  assessment_unlocked: boolean;
  subtopics: SubtopicRead[];
}