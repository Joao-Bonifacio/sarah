import { z } from 'zod';

export const MessageSchema = z.object({
  id: z.string().uuid(),
  role: z.enum(['user', 'assistant']),
  content: z.string(),
  timestamp: z.coerce.date(),
  audioUrl: z.string().url().optional(),
});

export type Message = z.infer<typeof MessageSchema>;

export const ConversationSchema = z.object({
  id: z.string().uuid(),
  title: z.string(),
  messages: z.array(MessageSchema),
  createdAt: z.coerce.date(),
  updatedAt: z.coerce.date(),
});

export type Conversation = z.infer<typeof ConversationSchema>;

export const TranscriptionResultSchema = z.object({
  text: z.string(),
  language: z.string(),
  confidence: z.number().min(0).max(1).optional(),
});

export type TranscriptionResult = z.infer<typeof TranscriptionResultSchema>;

export const ChatRequestSchema = z.object({
  message: z.string(),
  history: z.array(MessageSchema),
  conversationId: z.string().uuid().optional(),
});

export type ChatRequest = z.infer<typeof ChatRequestSchema>;

export const ChatResponseSchema = z.object({
  response: z.string(),
  conversationId: z.string().uuid(),
});

export type ChatResponse = z.infer<typeof ChatResponseSchema>;

export const SynthesizeRequestSchema = z.object({
  text: z.string(),
  voice: z.string().optional(),
});

export type SynthesizeRequest = z.infer<typeof SynthesizeRequestSchema>;

export const SynthesizeResponseSchema = z.object({
  audioUrl: z.string().url(),
});

export type SynthesizeResponse = z.infer<typeof SynthesizeResponseSchema>;
