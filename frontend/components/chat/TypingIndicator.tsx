/**
 * Orion AI Frontend - Typing Indicator Component
 */
'use client';

export default function TypingIndicator() {
  return (
    <div className="flex justify-start">
      <div className="message-bubble-assistant px-4 py-3">
        <div className="flex items-center gap-1.5">
          <div className="w-2 h-2 rounded-full bg-gray-400 typing-dot"></div>
          <div className="w-2 h-2 rounded-full bg-gray-400 typing-dot"></div>
          <div className="w-2 h-2 rounded-full bg-gray-400 typing-dot"></div>
        </div>
      </div>
    </div>
  );
}
