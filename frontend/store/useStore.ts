/**
 * Orion AI Frontend - Zustand Store
 */
import { create } from 'zustand';
import { persist } from 'zustand/middleware';
import type { Message, Conversation } from '@/types';

interface ChatStore {
  // State
  messages: Message[];
  conversationId: string | null;
  isLoading: boolean;
  isOpen: boolean;
  currentIntent: string | null;

  // Actions
  addMessage: (message: Message) => void;
  setMessages: (messages: Message[]) => void;
  setConversationId: (id: string | null) => void;
  setLoading: (loading: boolean) => void;
  setOpen: (open: boolean) => void;
  setCurrentIntent: (intent: string | null) => void;
  clearChat: () => void;
  updateLastAssistantMessage: (updates: Partial<Message>) => void;
}

export const useChatStore = create<ChatStore>()(
  persist(
    (set, get) => ({
      // Initial state
      messages: [],
      conversationId: null,
      isLoading: false,
      isOpen: false,
      currentIntent: null,

      // Actions
      addMessage: (message: Message) =>
        set((state) => ({
          messages: [...state.messages, message],
        })),

      setMessages: (messages: Message[]) => set({ messages }),

      setConversationId: (id: string | null) => set({ conversationId: id }),

      setLoading: (loading: boolean) => set({ isLoading: loading }),

      setOpen: (open: boolean) => set({ isOpen: open }),

      setCurrentIntent: (intent: string | null) => set({ currentIntent: intent }),

      clearChat: () =>
        set({
          messages: [],
          conversationId: null,
          currentIntent: null,
        }),

      updateLastAssistantMessage: (updates: Partial<Message>) =>
        set((state) => {
          const messages = [...state.messages];
          const lastIdx = messages.findLastIndex((m) => m.role === 'assistant');
          if (lastIdx !== -1) {
            messages[lastIdx] = { ...messages[lastIdx], ...updates };
          }
          return { messages };
        }),
    }),
    {
      name: 'orion-chat-store',
      partialize: (state) => ({
        messages: state.messages,
        conversationId: state.conversationId,
      }),
    }
  )
);

// UI Store for admin panel and global state
interface UIStore {
  sidebarOpen: boolean;
  theme: 'dark' | 'light';
  activeTab: string;

  toggleSidebar: () => void;
  setTheme: (theme: 'dark' | 'light') => void;
  setActiveTab: (tab: string) => void;
}

export const useUIStore = create<UIStore>((set) => ({
  sidebarOpen: true,
  theme: 'dark',
  activeTab: 'dashboard',

  toggleSidebar: () => set((state) => ({ sidebarOpen: !state.sidebarOpen })),
  setTheme: (theme) => set({ theme }),
  setActiveTab: (tab) => set({ activeTab: tab }),
}));
