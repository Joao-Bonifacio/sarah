import { z } from 'zod';

// Message schema
export const MessageSchema = z.object({
  id: z.string().uuid(),
  role: z.enum(['user', 'assistant']),
  content: z.string(),
  timestamp: z.coerce.date(),
  audioUrl: z.string().url().optional(),
});

export type Message = z.infer<typeof MessageSchema>;

// Conversation schema
export const ConversationSchema = z.object({
  id: z.string().uuid(),
  title: z.string(),
  messages: z.array(MessageSchema),
  createdAt: z.coerce.date(),
  updatedAt: z.coerce.date(),
});

export type Conversation = z.infer<typeof ConversationSchema>;

// Transcription result schema
export const TranscriptionResultSchema = z.object({
  text: z.string(),
  language: z.string(),
  confidence: z.number().min(0).max(1).optional(),
});

export type TranscriptionResult = z.infer<typeof TranscriptionResultSchema>;

// Chat request schema
export const ChatRequestSchema = z.object({
  message: z.string(),
  history: z.array(MessageSchema),
  conversationId: z.string().uuid().optional(),
});

export type ChatRequest = z.infer<typeof ChatRequestSchema>;

// Chat response schema
export const ChatResponseSchema = z.object({
  response: z.string(),
  conversationId: z.string().uuid(),
});

export type ChatResponse = z.infer<typeof ChatResponseSchema>;

// Synthesize request schema
export const SynthesizeRequestSchema = z.object({
  text: z.string(),
  voice: z.string().optional(),
});

export type SynthesizeRequest = z.infer<typeof SynthesizeRequestSchema>;

// Synthesize response schema
export const SynthesizeResponseSchema = z.object({
  audioUrl: z.string().url(),
});

export type SynthesizeResponse = z.infer<typeof SynthesizeResponseSchema>;
