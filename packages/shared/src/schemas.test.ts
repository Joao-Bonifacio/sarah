import { describe, it, expect } from 'vitest';
import {
  MessageSchema,
  ConversationSchema,
  TranscriptionResultSchema,
  ChatRequestSchema,
  ChatResponseSchema,
  SynthesizeRequestSchema,
  SynthesizeResponseSchema,
} from './schemas.js';

describe('MessageSchema', () => {
  it('validates valid message', () => {
    const message = {
      id: '550e8400-e29b-41d4-a716-446655440000',
      role: 'user',
      content: 'Hello',
      timestamp: new Date(),
    };
    expect(() => MessageSchema.parse(message)).not.toThrow();
  });

  it('validates message with audioUrl', () => {
    const message = {
      id: '550e8400-e29b-41d4-a716-446655440000',
      role: 'assistant',
      content: 'Hi there',
      timestamp: new Date(),
      audioUrl: 'https://example.com/audio.mp3',
    };
    expect(() => MessageSchema.parse(message)).not.toThrow();
  });

  it('rejects invalid role', () => {
    const message = {
      id: '550e8400-e29b-41d4-a716-446655440000',
      role: 'invalid',
      content: 'Hello',
      timestamp: new Date(),
    };
    expect(() => MessageSchema.parse(message)).toThrow();
  });

  it('rejects invalid uuid', () => {
    const message = {
      id: 'not-a-uuid',
      role: 'user',
      content: 'Hello',
      timestamp: new Date(),
    };
    expect(() => MessageSchema.parse(message)).toThrow();
  });
});

describe('ConversationSchema', () => {
  it('validates valid conversation', () => {
    const conversation = {
      id: '550e8400-e29b-41d4-a716-446655440000',
      title: 'Test Chat',
      messages: [
        {
          id: '550e8400-e29b-41d4-a716-446655440001',
          role: 'user',
          content: 'Hello',
          timestamp: new Date(),
        },
      ],
      createdAt: new Date(),
      updatedAt: new Date(),
    };
    expect(() => ConversationSchema.parse(conversation)).not.toThrow();
  });

  it('rejects conversation with invalid messages', () => {
    const conversation = {
      id: '550e8400-e29b-41d4-a716-446655440000',
      title: 'Test Chat',
      messages: [
        {
          id: 'not-a-uuid',
          role: 'user',
          content: 'Hello',
          timestamp: new Date(),
        },
      ],
      createdAt: new Date(),
      updatedAt: new Date(),
    };
    expect(() => ConversationSchema.parse(conversation)).toThrow();
  });
});

describe('TranscriptionResultSchema', () => {
  it('validates valid transcription without confidence', () => {
    const result = {
      text: 'Hello world',
      language: 'en',
    };
    expect(() => TranscriptionResultSchema.parse(result)).not.toThrow();
  });

  it('validates valid transcription with confidence', () => {
    const result = {
      text: 'Hello world',
      language: 'en',
      confidence: 0.95,
    };
    expect(() => TranscriptionResultSchema.parse(result)).not.toThrow();
  });

  it('rejects confidence out of range', () => {
    const result = {
      text: 'Hello world',
      language: 'en',
      confidence: 1.5,
    };
    expect(() => TranscriptionResultSchema.parse(result)).toThrow();
  });
});

describe('ChatRequestSchema', () => {
  it('validates valid chat request without conversationId', () => {
    const request = {
      message: 'Hello',
      history: [],
    };
    expect(() => ChatRequestSchema.parse(request)).not.toThrow();
  });

  it('validates valid chat request with conversationId and history', () => {
    const request = {
      message: 'How are you?',
      history: [
        {
          id: '550e8400-e29b-41d4-a716-446655440001',
          role: 'user',
          content: 'Hello',
          timestamp: new Date(),
        },
        {
          id: '550e8400-e29b-41d4-a716-446655440002',
          role: 'assistant',
          content: 'Hi there!',
          timestamp: new Date(),
        },
      ],
      conversationId: '550e8400-e29b-41d4-a716-446655440000',
    };
    expect(() => ChatRequestSchema.parse(request)).not.toThrow();
  });
});

describe('ChatResponseSchema', () => {
  it('validates valid chat response', () => {
    const response = {
      response: 'Hello!',
      conversationId: '550e8400-e29b-41d4-a716-446655440000',
    };
    expect(() => ChatResponseSchema.parse(response)).not.toThrow();
  });

  it('rejects invalid conversationId', () => {
    const response = {
      response: 'Hello!',
      conversationId: 'not-a-uuid',
    };
    expect(() => ChatResponseSchema.parse(response)).toThrow();
  });
});

describe('SynthesizeRequestSchema', () => {
  it('validates valid synthesize request without voice', () => {
    const request = {
      text: 'Hello world',
    };
    expect(() => SynthesizeRequestSchema.parse(request)).not.toThrow();
  });

  it('validates valid synthesize request with voice', () => {
    const request = {
      text: 'Hello world',
      voice: 'default',
    };
    expect(() => SynthesizeRequestSchema.parse(request)).not.toThrow();
  });
});

describe('SynthesizeResponseSchema', () => {
  it('validates valid synthesize response', () => {
    const response = {
      audioUrl: 'https://example.com/audio.mp3',
    };
    expect(() => SynthesizeResponseSchema.parse(response)).not.toThrow();
  });

  it('rejects invalid URL', () => {
    const response = {
      audioUrl: 'not-a-url',
    };
    expect(() => SynthesizeResponseSchema.parse(response)).toThrow();
  });
});
