/**
 * Orion AI Frontend - Chat Messages Component
 */
'use client';

import { motion } from 'framer-motion';
import MessageBubble from './MessageBubble';
import type { Message } from '@/types';

interface ChatMessagesProps {
  messages: Message[];
}

export default function ChatMessages({ messages }: ChatMessagesProps) {
  return (
    <div className="space-y-4">
      {messages.map((message, index) => (
        <motion.div
          key={message.id || index}
          initial={{ opacity: 0, y: 10 }}
          animate={{ opacity: 1, y: 0 }}
          transition={{ delay: index * 0.05 }}
        >
          <MessageBubble message={message} />
        </motion.div>
      ))}
    </div>
  );
}
