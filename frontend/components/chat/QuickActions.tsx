/**
 * Orion AI Frontend - Quick Actions Component
 */
'use client';

import { motion } from 'framer-motion';
import {
  FileText,
  ShoppingBag,
  Wrench,
  Download,
  UserPlus,
  Phone,
} from 'lucide-react';
import type { QuickAction } from '@/types';

interface QuickActionsProps {
  onAction: (message: string) => void;
}

const quickActions: QuickAction[] = [
  {
    id: 'quote',
    label: 'Request Quote',
    icon: 'ShoppingBag',
    message: 'I would like to request a quote for wire ropes.',
  },
  {
    id: 'products',
    label: 'Browse Products',
    icon: 'FileText',
    message: 'Show me your wire rope product range.',
  },
  {
    id: 'support',
    label: 'Technical Support',
    icon: 'Wrench',
    message: 'I need technical support for wire rope selection.',
  },
  {
    id: 'catalogue',
    label: 'Download Catalogue',
    icon: 'Download',
    message: 'I would like to download the product catalogue.',
  },
  {
    id: 'dealer',
    label: 'Dealer Registration',
    icon: 'UserPlus',
    message: 'I am interested in becoming a dealer for Orion Ropes.',
  },
  {
    id: 'sales',
    label: 'Speak to Sales',
    icon: 'Phone',
    message: 'I would like to speak with a sales representative.',
  },
];

const iconMap: Record<string, React.ElementType> = {
  ShoppingBag,
  FileText,
  Wrench,
  Download,
  UserPlus,
  Phone,
};

export default function QuickActions({ onAction }: QuickActionsProps) {
  return (
    <div className="px-4 py-3 border-t border-white/5">
      <p className="text-xs text-gray-500 mb-2">Quick Actions</p>
      <div className="flex flex-wrap gap-2">
        {quickActions.map((action, index) => {
          const Icon = iconMap[action.icon] || FileText;
          return (
            <motion.button
              key={action.id}
              initial={{ opacity: 0, scale: 0.9 }}
              animate={{ opacity: 1, scale: 1 }}
              transition={{ delay: index * 0.05 }}
              onClick={() => onAction(action.message)}
              className="flex items-center gap-1.5 px-3 py-1.5 rounded-full bg-white/5 border border-white/10 text-xs text-gray-300 hover:bg-white/10 hover:text-white hover:border-blue-500/30 transition-all"
            >
              <Icon size={12} />
              <span>{action.label}</span>
            </motion.button>
          );
        })}
      </div>
    </div>
  );
}
