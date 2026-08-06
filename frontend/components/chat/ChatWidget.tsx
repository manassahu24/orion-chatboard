/**
 * Orion AI Frontend - Chat Widget (Main Component)
 */
'use client';

import { useState, useRef, useEffect } from 'react';
import { motion, AnimatePresence } from 'framer-motion';
import { MessageCircle, X, Minus, RotateCcw } from 'lucide-react';
import { useChatStore } from '@/store/useStore';
import { chatApi, feedbackApi } from '@/lib/api';
import ChatMessages from './ChatMessages';
import ChatInput from './ChatInput';
import QuickActions from './QuickActions';
import TypingIndicator from './TypingIndicator';
import type { Message } from '@/types';

export default function ChatWidget() {
  const {
    messages,
    conversationId,
    isLoading,
    isOpen,
    addMessage,
    setConversationId,
    setLoading,
    setOpen,
    clearChat,
  } = useChatStore();

  const [showFeedback, setShowFeedback] = useState(false);
  const messagesEndRef = useRef<HTMLDivElement>(null);

  // Scroll to bottom when messages change
  useEffect(() => {
    messagesEndRef.current?.scrollIntoView({ behavior: 'smooth' });
  }, [messages]);

  // Send greeting on first open
  useEffect(() => {
    if (isOpen && messages.length === 0) {
      const greeting: Message = {
        id: 'greeting',
        role: 'assistant',
        content: "Hi! 👋 I'm the Orion AI Assistant. I can help you with product information, technical specifications, catalogue downloads, or connect you with our sales team. How can I help you today?",
        follow_up_questions: [
          "Browse wire rope products",
          "Get a quote",
          "Download catalogue",
          "Technical support",
        ],
        created_at: new Date().toISOString(),
      };
      addMessage(greeting);
    }
  }, [isOpen]);

  const handleSendMessage = async (text: string) => {
    if (!text.trim() || isLoading) return;

    // Add user message
    const userMessage: Message = {
      id: `user-${Date.now()}`,
      role: 'user',
      content: text,
      created_at: new Date().toISOString(),
    };
    addMessage(userMessage);
    setLoading(true);

    try {
      const response = await chatApi.sendMessage(text, conversationId || undefined);

      // Update conversation ID
      if (response.conversation_id) {
        setConversationId(response.conversation_id);
      }

      // Add assistant message
      const assistantMessage: Message = {
        id: `assistant-${Date.now()}`,
        role: 'assistant',
        content: response.answer,
        sources: response.sources,
        products: response.products,
        intent: response.intent,
        confidence: response.confidence,
        requires_human: response.requires_human,
        follow_up_questions: response.follow_up_questions,
        download_urls: response.download_urls,
        created_at: new Date().toISOString(),
      };
      addMessage(assistantMessage);
    } catch (error) {
      console.error('Chat error:', error);
      const errorMessage: Message = {
        id: `error-${Date.now()}`,
        role: 'assistant',
        content: "I apologize, I'm having trouble connecting right now. Please try again in a moment, or leave your contact details and our team will reach out to you.",
        created_at: new Date().toISOString(),
      };
      addMessage(errorMessage);
    } finally {
      setLoading(false);
    }
  };

  const handleClearChat = () => {
    clearChat();
  };

  return (
    <>
      {/* Chat Toggle Button */}
      <AnimatePresence>
        {!isOpen && (
          <motion.button
            initial={{ scale: 0, opacity: 0 }}
            animate={{ scale: 1, opacity: 1 }}
            exit={{ scale: 0, opacity: 0 }}
            whileHover={{ scale: 1.1 }}
            whileTap={{ scale: 0.9 }}
            onClick={() => setOpen(true)}
            className="fixed bottom-6 right-6 z-50 w-16 h-16 rounded-full bg-gradient-to-r from-blue-500 to-purple-600 text-white shadow-2xl flex items-center justify-center animate-glow"
          >
            <MessageCircle size={28} />
          </motion.button>
        )}
      </AnimatePresence>

      {/* Chat Window */}
      <AnimatePresence>
        {isOpen && (
          <motion.div
            initial={{ opacity: 0, y: 20, scale: 0.95 }}
            animate={{ opacity: 1, y: 0, scale: 1 }}
            exit={{ opacity: 0, y: 20, scale: 0.95 }}
            transition={{ type: 'spring', damping: 25, stiffness: 300 }}
            className="fixed bottom-6 right-6 z-50 w-[420px] h-[700px] max-h-[85vh] rounded-2xl overflow-hidden shadow-2xl flex flex-col glassmorphism"
          >
            {/* Header */}
            <div className="flex items-center justify-between px-5 py-4 bg-gradient-to-r from-blue-600/20 to-purple-600/20 border-b border-white/10">
              <div className="flex items-center gap-3">
                <div className="w-10 h-10 rounded-full bg-gradient-to-r from-blue-500 to-purple-600 flex items-center justify-center">
                  <span className="text-lg font-bold">O</span>
                </div>
                <div>
                  <h3 className="font-semibold text-white">Orion AI</h3>
                  <div className="flex items-center gap-1.5">
                    <span className="w-2 h-2 rounded-full bg-green-400 animate-pulse"></span>
                    <span className="text-xs text-gray-400">Online</span>
                  </div>
                </div>
              </div>
              <div className="flex items-center gap-2">
                <button
                  onClick={handleClearChat}
                  className="p-2 rounded-lg hover:bg-white/10 transition-colors"
                  title="New conversation"
                >
                  <RotateCcw size={16} className="text-gray-400" />
                </button>
                <button
                  onClick={() => setOpen(false)}
                  className="p-2 rounded-lg hover:bg-white/10 transition-colors"
                >
                  <Minus size={16} className="text-gray-400" />
                </button>
                <button
                  onClick={() => setOpen(false)}
                  className="p-2 rounded-lg hover:bg-white/10 transition-colors"
                >
                  <X size={16} className="text-gray-400" />
                </button>
              </div>
            </div>

            {/* Messages Area */}
            <div className="flex-1 overflow-y-auto scrollbar-thin p-4 space-y-4">
              <ChatMessages messages={messages} />
              {isLoading && <TypingIndicator />}
              <div ref={messagesEndRef} />
            </div>

            {/* Quick Actions (shown when few messages) */}
            {messages.length <= 2 && (
              <QuickActions onAction={handleSendMessage} />
            )}

            {/* Input Area */}
            <ChatInput onSend={handleSendMessage} isLoading={isLoading} />
          </motion.div>
        )}
      </AnimatePresence>
    </>
  );
}
