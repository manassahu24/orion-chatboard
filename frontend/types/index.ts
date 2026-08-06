/**
 * Orion AI Frontend - Type Definitions
 */

export interface Message {
  id: string;
  role: 'user' | 'assistant' | 'system';
  content: string;
  sources?: SourceReference[];
  products?: ProductRecommendation[];
  intent?: string;
  confidence?: number;
  requires_human?: boolean;
  follow_up_questions?: string[];
  download_urls?: string[];
  created_at?: string;
  is_typing?: boolean;
}

export interface SourceReference {
  document_name: string;
  page_number?: number;
  chunk_text?: string;
  relevance_score?: number;
}

export interface ProductRecommendation {
  name: string;
  construction?: string;
  diameter?: string;
  applications?: string[];
  breaking_strength?: string;
  advantages?: string[];
  datasheet_url?: string;
}

export interface Conversation {
  id: string;
  session_id: string;
  channel: string;
  title?: string;
  is_active: boolean;
  escalated: boolean;
  message_count?: number;
  created_at: string;
  updated_at: string;
  messages?: Message[];
}

export interface Lead {
  id?: string;
  name?: string;
  email?: string;
  phone?: string;
  company?: string;
  industry?: string;
  country?: string;
  application?: string;
  requirement?: string;
  quantity?: string;
  timeline?: string;
  budget?: string;
  conversation_id?: string;
  status?: string;
  score?: number;
  created_at?: string;
}

export interface ChatResponse {
  answer: string;
  conversation_id: string;
  sources: SourceReference[];
  products: ProductRecommendation[];
  intent?: string;
  confidence?: number;
  requires_human: boolean;
  follow_up_questions: string[];
  download_urls: string[];
}

export interface Document {
  id: string;
  filename: string;
  original_filename: string;
  document_type: string;
  file_size?: number;
  mime_type?: string;
  description?: string;
  download_url?: string;
  chunk_count: number;
  is_indexed: boolean;
  indexed_at?: string;
  created_at: string;
  updated_at: string;
}

export interface AnalyticsSummary {
  total_conversations: number;
  total_messages: number;
  total_leads: number;
  leads_this_week: number;
  avg_response_time?: number;
  top_questions: { question: string; count: number }[];
  top_products: { product: string; count: number }[];
  conversations_by_day: { date: string; count: number }[];
  satisfaction_score?: number;
  escalation_rate?: number;
}

export interface Feedback {
  conversation_id: string;
  message_id?: string;
  rating: number;
  comment?: string;
}

export interface QuickAction {
  id: string;
  label: string;
  icon: string;
  message: string;
}
