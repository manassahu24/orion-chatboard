/**
 * Orion AI Frontend - Message Bubble Component
 */
'use client';

import { useState } from 'react';
import { ThumbsUp, ThumbsDown, Download, FileText, ChevronDown, ChevronUp } from 'lucide-react';
import { feedbackApi } from '@/lib/api';
import { useChatStore } from '@/store/useStore';
import type { Message, SourceReference, ProductRecommendation } from '@/types';

interface MessageBubbleProps {
  message: Message;
}

export default function MessageBubble({ message }: MessageBubbleProps) {
  const [showSources, setShowSources] = useState(false);
  const [feedback, setFeedback] = useState<'up' | 'down' | null>(null);
  const { conversationId } = useChatStore();

  const isUser = message.role === 'user';

  const handleFeedback = async (rating: 'up' | 'down') => {
    if (feedback) return;
    setFeedback(rating);

    try {
      await feedbackApi.submit({
        conversation_id: conversationId || '',
        message_id: message.id,
        rating: rating === 'up' ? 5 : 1,
      });
    } catch (error) {
      console.error('Feedback error:', error);
    }
  };

  // Format message content (basic markdown support)
  const formatContent = (content: string) => {
    return content
      .replace(/\*\*(.*?)\*\*/g, '<strong>$1</strong>')
      .replace(/\*(.*?)\*/g, '<em>$1</em>')
      .replace(/\n/g, '<br />');
  };

  return (
    <div className={`flex ${isUser ? 'justify-end' : 'justify-start'}`}>
      <div className={`max-w-[85%] ${isUser ? 'order-2' : 'order-1'}`}>
        {/* Message Bubble */}
        <div
          className={`px-4 py-3 ${
            isUser
              ? 'message-bubble-user text-white'
              : 'message-bubble-assistant text-gray-100'
          }`}
        >
          <div
            className="text-sm leading-relaxed whitespace-pre-wrap"
            dangerouslySetInnerHTML={{ __html: formatContent(message.content) }}
          />
        </div>

        {/* Product Recommendations */}
        {message.products && message.products.length > 0 && (
          <div className="mt-2 space-y-2">
            {message.products.map((product, idx) => (
              <ProductCard key={idx} product={product} />
            ))}
          </div>
        )}

        {/* Follow-up Questions */}
        {message.follow_up_questions && message.follow_up_questions.length > 0 && (
          <div className="mt-2 flex flex-wrap gap-2">
            {message.follow_up_questions.map((q, idx) => (
              <button
                key={idx}
                className="text-xs px-3 py-1.5 rounded-full bg-white/5 border border-white/10 text-gray-300 hover:bg-white/10 hover:text-white transition-colors"
              >
                {q}
              </button>
            ))}
          </div>
        )}

        {/* Download URLs */}
        {message.download_urls && message.download_urls.length > 0 && (
          <div className="mt-2 space-y-1">
            {message.download_urls.map((url, idx) => (
              <a
                key={idx}
                href={url}
                target="_blank"
                rel="noopener noreferrer"
                className="flex items-center gap-2 text-xs text-blue-400 hover:text-blue-300 transition-colors"
              >
                <Download size={12} />
                <span>Download</span>
              </a>
            ))}
          </div>
        )}

        {/* Human Handoff Notice */}
        {message.requires_human && (
          <div className="mt-2 px-3 py-2 rounded-lg bg-amber-500/10 border border-amber-500/20">
            <p className="text-xs text-amber-300">
              🔔 Our sales team has been notified and will reach out to you shortly.
            </p>
          </div>
        )}

        {/* Message Footer (assistant only) */}
        {!isUser && (
          <div className="flex items-center justify-between mt-2 px-1">
            {/* Sources toggle */}
            {message.sources && message.sources.length > 0 && (
              <button
                onClick={() => setShowSources(!showSources)}
                className="flex items-center gap-1 text-xs text-gray-500 hover:text-gray-300 transition-colors"
              >
                <FileText size={12} />
                <span>{message.sources.length} sources</span>
                {showSources ? <ChevronUp size={12} /> : <ChevronDown size={12} />}
              </button>
            )}

            {/* Feedback buttons */}
            <div className="flex items-center gap-1 ml-auto">
              <button
                onClick={() => handleFeedback('up')}
                className={`p-1 rounded transition-colors ${
                  feedback === 'up'
                    ? 'text-green-400'
                    : 'text-gray-600 hover:text-gray-400'
                }`}
              >
                <ThumbsUp size={12} />
              </button>
              <button
                onClick={() => handleFeedback('down')}
                className={`p-1 rounded transition-colors ${
                  feedback === 'down'
                    ? 'text-red-400'
                    : 'text-gray-600 hover:text-gray-400'
                }`}
              >
                <ThumbsDown size={12} />
              </button>
            </div>
          </div>
        )}

        {/* Sources Panel */}
        {showSources && message.sources && message.sources.length > 0 && (
          <div className="mt-2 p-3 rounded-lg bg-white/5 border border-white/10 space-y-2">
            <p className="text-xs font-medium text-gray-400">Sources:</p>
            {message.sources.map((source, idx) => (
              <div key={idx} className="text-xs text-gray-400">
                <span className="text-gray-300">{source.document_name}</span>
                {source.page_number && (
                  <span className="text-gray-500"> — Page {source.page_number}</span>
                )}
                {source.relevance_score && (
                  <span className="text-gray-500"> ({(source.relevance_score * 100).toFixed(0)}% match)</span>
                )}
              </div>
            ))}
          </div>
        )}
      </div>
    </div>
  );
}

// Product Card Sub-component
function ProductCard({ product }: { product: ProductRecommendation }) {
  return (
    <div className="p-3 rounded-xl bg-gradient-to-br from-blue-500/10 to-purple-500/10 border border-blue-500/20">
      <div className="flex items-center justify-between mb-2">
        <h4 className="font-semibold text-sm text-white">{product.name}</h4>
        {product.datasheet_url && (
          <a
            href={product.datasheet_url}
            target="_blank"
            rel="noopener noreferrer"
            className="text-xs text-blue-400 hover:text-blue-300 flex items-center gap-1"
          >
            <Download size={12} />
            Datasheet
          </a>
        )}
      </div>

      <div className="grid grid-cols-2 gap-2 text-xs">
        {product.construction && (
          <div>
            <span className="text-gray-500">Construction:</span>
            <span className="text-gray-300 ml-1">{product.construction}</span>
          </div>
        )}
        {product.diameter && (
          <div>
            <span className="text-gray-500">Diameter:</span>
            <span className="text-gray-300 ml-1">{product.diameter}</span>
          </div>
        )}
        {product.breaking_strength && (
          <div>
            <span className="text-gray-500">Breaking Strength:</span>
            <span className="text-gray-300 ml-1">{product.breaking_strength}</span>
          </div>
        )}
      </div>

      {product.applications && product.applications.length > 0 && (
        <div className="mt-2">
          <span className="text-xs text-gray-500">Applications:</span>
          <div className="flex flex-wrap gap-1 mt-1">
            {product.applications.map((app, idx) => (
              <span
                key={idx}
                className="px-2 py-0.5 text-xs rounded-full bg-blue-500/20 text-blue-300"
              >
                {app}
              </span>
            ))}
          </div>
        </div>
      )}

      {product.advantages && product.advantages.length > 0 && (
        <div className="mt-2">
          <span className="text-xs text-gray-500">Advantages:</span>
          <ul className="mt-1 space-y-0.5">
            {product.advantages.map((adv, idx) => (
              <li key={idx} className="text-xs text-gray-300 flex items-start gap-1">
                <span className="text-green-400">•</span>
                {adv}
              </li>
            ))}
          </ul>
        </div>
      )}
    </div>
  );
}
