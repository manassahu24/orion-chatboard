/**
 * Orion AI Frontend - Admin Panel
 */
'use client';

import { useState, useEffect } from 'react';
import { motion, AnimatePresence } from 'framer-motion';
import {
  LayoutDashboard,
  MessageCircle,
  Users,
  FileText,
  BarChart3,
  Settings,
  LogOut,
  Upload,
  Trash2,
  RefreshCw,
  Eye,
  Search,
  Bell,
  ChevronRight,
  Download,
  ThumbsUp,
} from 'lucide-react';
import {
  chatApi,
  documentsApi,
  leadsApi,
  analyticsApi,
  authApi,
} from '@/lib/api';
import type { Conversation, Document, Lead, AnalyticsSummary } from '@/types';
import Link from 'next/link';

type TabId = 'dashboard' | 'conversations' | 'leads' | 'documents' | 'analytics' | 'settings';

interface Tab {
  id: TabId;
  label: string;
  icon: React.ElementType;
}

const tabs: Tab[] = [
  { id: 'dashboard', label: 'Dashboard', icon: LayoutDashboard },
  { id: 'conversations', label: 'Conversations', icon: MessageCircle },
  { id: 'leads', label: 'Leads', icon: Users },
  { id: 'documents', label: 'Documents', icon: FileText },
  { id: 'analytics', label: 'Analytics', icon: BarChart3 },
  { id: 'settings', label: 'Settings', icon: Settings },
];

export default function AdminPage() {
  const [activeTab, setActiveTab] = useState<TabId>('dashboard');
  const [isAuthenticated, setIsAuthenticated] = useState(false);
  const [loginForm, setLoginForm] = useState({ email: '', password: '' });
  const [loginError, setLoginError] = useState('');

  // Data states
  const [analytics, setAnalytics] = useState<AnalyticsSummary | null>(null);
  const [conversations, setConversations] = useState<Conversation[]>([]);
  const [leads, setLeads] = useState<Lead[]>([]);
  const [documents, setDocuments] = useState<Document[]>([]);

  // Check auth on mount
  useEffect(() => {
    const token = localStorage.getItem('orion_token');
    if (token) {
      setIsAuthenticated(true);
      loadData();
    }
  }, []);

  // Load data when tab changes
  useEffect(() => {
    if (isAuthenticated) {
      loadData();
    }
  }, [activeTab, isAuthenticated]);

  const loadData = async () => {
    try {
      if (activeTab === 'dashboard' || activeTab === 'analytics') {
        const data = await analyticsApi.getSummary();
        setAnalytics(data);
      }
      if (activeTab === 'conversations') {
        const data = await chatApi.getConversations();
        setConversations(data);
      }
      if (activeTab === 'leads') {
        const data = await leadsApi.getAll();
        setLeads(data);
      }
      if (activeTab === 'documents') {
        const data = await documentsApi.getAll();
        setDocuments(data);
      }
    } catch (error) {
      console.error('Error loading data:', error);
    }
  };

  const handleLogin = async (e: React.FormEvent) => {
    e.preventDefault();
    setLoginError('');
    try {
      await authApi.login(loginForm.email, loginForm.password);
      setIsAuthenticated(true);
    } catch (error) {
      setLoginError('Invalid credentials');
    }
  };

  const handleLogout = () => {
    authApi.logout();
    setIsAuthenticated(false);
  };

  const handleUploadDocument = async (e: React.ChangeEvent<HTMLInputElement>) => {
    const file = e.target.files?.[0];
    if (!file) return;

    try {
      const docType = file.name.toLowerCase().includes('catalog') ? 'catalogue' :
                      file.name.toLowerCase().includes('data') ? 'datasheet' :
                      file.name.toLowerCase().includes('cert') ? 'certificate' : 'manual';
      
      await documentsApi.upload(file, docType);
      loadData(); // Refresh documents list
    } catch (error) {
      console.error('Upload error:', error);
    }
  };

  const handleDeleteDocument = async (id: string) => {
    if (!confirm('Are you sure you want to delete this document?')) return;
    try {
      await documentsApi.delete(id);
      loadData();
    } catch (error) {
      console.error('Delete error:', error);
    }
  };

  const handleReindexDocument = async (id: string) => {
    try {
      await documentsApi.reindex(id);
      loadData();
    } catch (error) {
      console.error('Reindex error:', error);
    }
  };

  // Login Screen
  if (!isAuthenticated) {
    return (
      <div className="min-h-screen flex items-center justify-center p-4">
        <motion.div
          initial={{ opacity: 0, y: 20 }}
          animate={{ opacity: 1, y: 0 }}
          className="w-full max-w-md p-8 rounded-2xl glassmorphism"
        >
          <div className="text-center mb-8">
            <div className="w-16 h-16 rounded-full bg-gradient-to-r from-blue-500 to-purple-600 flex items-center justify-center mx-auto mb-4">
              <span className="text-2xl font-bold text-white">O</span>
            </div>
            <h1 className="text-2xl font-bold text-white">Admin Panel</h1>
            <p className="text-gray-400 mt-1">Sign in to manage Orion AI</p>
          </div>

          <form onSubmit={handleLogin} className="space-y-4">
            <div>
              <label className="block text-sm text-gray-400 mb-1">Email</label>
              <input
                type="email"
                value={loginForm.email}
                onChange={(e) => setLoginForm({ ...loginForm, email: e.target.value })}
                className="w-full px-4 py-3 rounded-xl bg-white/5 border border-white/10 text-white focus:outline-none focus:border-blue-500/50"
                placeholder="admin@orion.com"
                required
              />
            </div>
            <div>
              <label className="block text-sm text-gray-400 mb-1">Password</label>
              <input
                type="password"
                value={loginForm.password}
                onChange={(e) => setLoginForm({ ...loginForm, password: e.target.value })}
                className="w-full px-4 py-3 rounded-xl bg-white/5 border border-white/10 text-white focus:outline-none focus:border-blue-500/50"
                placeholder="••••••••"
                required
              />
            </div>
            {loginError && (
              <p className="text-red-400 text-sm">{loginError}</p>
            )}
            <button
              type="submit"
              className="w-full py-3 rounded-xl bg-gradient-to-r from-blue-500 to-purple-600 text-white font-semibold hover:shadow-lg transition-all"
            >
              Sign In
            </button>
          </form>

          <div className="mt-6 text-center">
            <Link href="/" className="text-sm text-gray-500 hover:text-gray-300">
              ← Back to website
            </Link>
          </div>
        </motion.div>
      </div>
    );
  }

  return (
    <div className="min-h-screen flex">
      {/* Sidebar */}
      <aside className="w-64 p-4 border-r border-white/5 flex flex-col">
        <div className="flex items-center gap-3 px-3 py-4 mb-6">
          <div className="w-10 h-10 rounded-full bg-gradient-to-r from-blue-500 to-purple-600 flex items-center justify-center">
            <span className="text-lg font-bold text-white">O</span>
          </div>
          <div>
            <h1 className="font-semibold text-white">Orion AI</h1>
            <p className="text-xs text-gray-500">Admin Panel</p>
          </div>
        </div>

        <nav className="flex-1 space-y-1">
          {tabs.map((tab) => (
            <button
              key={tab.id}
              onClick={() => setActiveTab(tab.id)}
              className={`w-full flex items-center gap-3 px-3 py-2.5 rounded-xl text-sm transition-all ${
                activeTab === tab.id
                  ? 'bg-blue-500/20 text-blue-400 border border-blue-500/30'
                  : 'text-gray-400 hover:bg-white/5 hover:text-white'
              }`}
            >
              <tab.icon size={18} />
              <span>{tab.label}</span>
            </button>
          ))}
        </nav>

        <div className="mt-auto space-y-2">
          <Link
            href="/"
            className="flex items-center gap-3 px-3 py-2.5 rounded-xl text-sm text-gray-400 hover:bg-white/5 hover:text-white transition-all"
          >
            <ChevronRight size={18} />
            <span>View Website</span>
          </Link>
          <button
            onClick={handleLogout}
            className="w-full flex items-center gap-3 px-3 py-2.5 rounded-xl text-sm text-gray-400 hover:bg-red-500/10 hover:text-red-400 transition-all"
          >
            <LogOut size={18} />
            <span>Sign Out</span>
          </button>
        </div>
      </aside>

      {/* Main Content */}
      <main className="flex-1 p-8 overflow-y-auto">
        <AnimatePresence mode="wait">
          <motion.div
            key={activeTab}
            initial={{ opacity: 0, y: 10 }}
            animate={{ opacity: 1, y: 0 }}
            exit={{ opacity: 0, y: -10 }}
            transition={{ duration: 0.2 }}
          >
            {activeTab === 'dashboard' && <DashboardTab analytics={analytics} />}
            {activeTab === 'conversations' && <ConversationsTab conversations={conversations} />}
            {activeTab === 'leads' && <LeadsTab leads={leads} />}
            {activeTab === 'documents' && (
              <DocumentsTab
                documents={documents}
                onUpload={handleUploadDocument}
                onDelete={handleDeleteDocument}
                onReindex={handleReindexDocument}
              />
            )}
            {activeTab === 'analytics' && <AnalyticsTab analytics={analytics} />}
            {activeTab === 'settings' && <SettingsTab />}
          </motion.div>
        </AnimatePresence>
      </main>
    </div>
  );
}

// Dashboard Tab
function DashboardTab({ analytics }: { analytics: AnalyticsSummary | null }) {
  if (!analytics) return <LoadingState />;

  const stats = [
    { label: 'Total Conversations', value: analytics.total_conversations, color: 'from-blue-500 to-cyan-500' },
    { label: 'Total Messages', value: analytics.total_messages, color: 'from-purple-500 to-pink-500' },
    { label: 'Total Leads', value: analytics.total_leads, color: 'from-green-500 to-emerald-500' },
    { label: 'Leads This Week', value: analytics.leads_this_week, color: 'from-orange-500 to-red-500' },
  ];

  return (
    <div>
      <h2 className="text-2xl font-bold text-white mb-6">Dashboard</h2>

      {/* Stats Grid */}
      <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-4 gap-4 mb-8">
        {stats.map((stat, idx) => (
          <motion.div
            key={stat.label}
            initial={{ opacity: 0, y: 10 }}
            animate={{ opacity: 1, y: 0 }}
            transition={{ delay: idx * 0.1 }}
            className="p-6 rounded-2xl glassmorphism"
          >
            <p className="text-sm text-gray-400 mb-1">{stat.label}</p>
            <p className={`text-3xl font-bold bg-gradient-to-r ${stat.color} bg-clip-text text-transparent`}>
              {stat.value}
            </p>
          </motion.div>
        ))}
      </div>

      {/* Additional Stats */}
      <div className="grid grid-cols-1 md:grid-cols-2 gap-6">
        {/* Satisfaction Score */}
        <div className="p-6 rounded-2xl glassmorphism">
          <h3 className="text-lg font-semibold text-white mb-4 flex items-center gap-2">
            <ThumbsUp size={18} className="text-green-400" />
            Satisfaction Score
          </h3>
          <p className="text-4xl font-bold text-white">
            {analytics.satisfaction_score?.toFixed(1) || 'N/A'}
            <span className="text-lg text-gray-500">/5.0</span>
          </p>
        </div>

        {/* Escalation Rate */}
        <div className="p-6 rounded-2xl glassmorphism">
          <h3 className="text-lg font-semibold text-white mb-4 flex items-center gap-2">
            <Bell size={18} className="text-amber-400" />
            Escalation Rate
          </h3>
          <p className="text-4xl font-bold text-white">
            {analytics.escalation_rate?.toFixed(1) || 0}
            <span className="text-lg text-gray-500">%</span>
          </p>
        </div>
      </div>

      {/* Top Questions */}
      {analytics.top_questions.length > 0 && (
        <div className="mt-6 p-6 rounded-2xl glassmorphism">
          <h3 className="text-lg font-semibold text-white mb-4">Top Questions</h3>
          <div className="space-y-3">
            {analytics.top_questions.slice(0, 5).map((q, idx) => (
              <div key={idx} className="flex items-center justify-between">
                <p className="text-sm text-gray-300 truncate max-w-[70%]">{q.question}</p>
                <span className="text-xs px-2 py-1 rounded-full bg-blue-500/20 text-blue-300">
                  {q.count}x
                </span>
              </div>
            ))}
          </div>
        </div>
      )}
    </div>
  );
}

// Conversations Tab
function ConversationsTab({ conversations }: { conversations: Conversation[] }) {
  const [searchTerm, setSearchTerm] = useState('');
  const [selectedConversation, setSelectedConversation] = useState<string | null>(null);

  const filtered = conversations.filter(
    (c) =>
      c.title?.toLowerCase().includes(searchTerm.toLowerCase()) ||
      c.session_id.includes(searchTerm)
  );

  return (
    <div>
      <div className="flex items-center justify-between mb-6">
        <h2 className="text-2xl font-bold text-white">Conversations</h2>
        <div className="relative">
          <Search size={16} className="absolute left-3 top-1/2 -translate-y-1/2 text-gray-500" />
          <input
            type="text"
            placeholder="Search conversations..."
            value={searchTerm}
            onChange={(e) => setSearchTerm(e.target.value)}
            className="pl-10 pr-4 py-2 rounded-xl bg-white/5 border border-white/10 text-white text-sm focus:outline-none focus:border-blue-500/50"
          />
        </div>
      </div>

      <div className="space-y-2">
        {filtered.length === 0 ? (
          <EmptyState message="No conversations found" />
        ) : (
          filtered.map((conv) => (
            <motion.div
              key={conv.id}
              initial={{ opacity: 0 }}
              animate={{ opacity: 1 }}
              className="p-4 rounded-xl glassmorphism hover:bg-white/10 transition-all cursor-pointer"
              onClick={() => setSelectedConversation(conv.session_id)}
            >
              <div className="flex items-center justify-between">
                <div>
                  <h4 className="font-medium text-white">
                    {conv.title || 'Untitled Conversation'}
                  </h4>
                  <p className="text-xs text-gray-500 mt-1">
                    {conv.channel} • {conv.message_count} messages •{' '}
                    {new Date(conv.created_at).toLocaleDateString()}
                  </p>
                </div>
                <div className="flex items-center gap-2">
                  {conv.escalated && (
                    <span className="px-2 py-1 text-xs rounded-full bg-amber-500/20 text-amber-300">
                      Escalated
                    </span>
                  )}
                  <ChevronRight size={16} className="text-gray-500" />
                </div>
              </div>
            </motion.div>
          ))
        )}
      </div>
    </div>
  );
}

// Leads Tab
function LeadsTab({ leads }: { leads: Lead[] }) {
  return (
    <div>
      <h2 className="text-2xl font-bold text-white mb-6">Leads</h2>

      {leads.length === 0 ? (
        <EmptyState message="No leads captured yet" />
      ) : (
        <div className="overflow-x-auto">
          <table className="w-full">
            <thead>
              <tr className="text-left text-sm text-gray-500 border-b border-white/5">
                <th className="pb-3 pr-4">Name</th>
                <th className="pb-3 pr-4">Company</th>
                <th className="pb-3 pr-4">Email</th>
                <th className="pb-3 pr-4">Industry</th>
                <th className="pb-3 pr-4">Score</th>
                <th className="pb-3 pr-4">Status</th>
                <th className="pb-3">Date</th>
              </tr>
            </thead>
            <tbody className="text-sm">
              {leads.map((lead) => (
                <tr key={lead.id} className="border-b border-white/5 hover:bg-white/5">
                  <td className="py-3 pr-4 text-white">{lead.name || '-'}</td>
                  <td className="py-3 pr-4 text-gray-300">{lead.company || '-'}</td>
                  <td className="py-3 pr-4 text-gray-300">{lead.email || '-'}</td>
                  <td className="py-3 pr-4 text-gray-300">{lead.industry || '-'}</td>
                  <td className="py-3 pr-4">
                    <span className={`px-2 py-1 text-xs rounded-full ${
                      (lead.score || 0) >= 70 ? 'bg-green-500/20 text-green-300' :
                      (lead.score || 0) >= 40 ? 'bg-yellow-500/20 text-yellow-300' :
                      'bg-gray-500/20 text-gray-300'
                    }`}>
                      {lead.score || 0}
                    </span>
                  </td>
                  <td className="py-3 pr-4">
                    <span className="px-2 py-1 text-xs rounded-full bg-blue-500/20 text-blue-300 capitalize">
                      {lead.status || 'new'}
                    </span>
                  </td>
                  <td className="py-3 text-gray-400">
                    {lead.created_at ? new Date(lead.created_at).toLocaleDateString() : '-'}
                  </td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      )}
    </div>
  );
}

// Documents Tab
function DocumentsTab({
  documents,
  onUpload,
  onDelete,
  onReindex,
}: {
  documents: Document[];
  onUpload: (e: React.ChangeEvent<HTMLInputElement>) => void;
  onDelete: (id: string) => void;
  onReindex: (id: string) => void;
}) {
  return (
    <div>
      <div className="flex items-center justify-between mb-6">
        <h2 className="text-2xl font-bold text-white">Documents</h2>
        <label className="flex items-center gap-2 px-4 py-2 rounded-xl bg-gradient-to-r from-blue-500 to-purple-600 text-white text-sm font-medium cursor-pointer hover:shadow-lg transition-all">
          <Upload size={16} />
          Upload Document
          <input
            type="file"
            accept=".pdf,.txt,.md,.docx"
            onChange={onUpload}
            className="hidden"
          />
        </label>
      </div>

      {documents.length === 0 ? (
        <EmptyState message="No documents uploaded yet. Upload PDFs to build the knowledge base." />
      ) : (
        <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-4">
          {documents.map((doc) => (
            <motion.div
              key={doc.id}
              initial={{ opacity: 0 }}
              animate={{ opacity: 1 }}
              className="p-4 rounded-xl glassmorphism"
            >
              <div className="flex items-start justify-between mb-3">
                <div className="flex items-center gap-2">
                  <FileText size={18} className="text-blue-400" />
                  <div>
                    <h4 className="font-medium text-white text-sm truncate max-w-[200px]">
                      {doc.original_filename}
                    </h4>
                    <p className="text-xs text-gray-500 capitalize">{doc.document_type}</p>
                  </div>
                </div>
                <span className={`px-2 py-0.5 text-xs rounded-full ${
                  doc.is_indexed ? 'bg-green-500/20 text-green-300' : 'bg-red-500/20 text-red-300'
                }`}>
                  {doc.is_indexed ? 'Indexed' : 'Not Indexed'}
                </span>
              </div>

              <div className="text-xs text-gray-500 mb-3 space-y-1">
                <p>Chunks: {doc.chunk_count}</p>
                <p>Size: {doc.file_size ? `${(doc.file_size / 1024).toFixed(1)} KB` : '-'}</p>
                <p>Uploaded: {new Date(doc.created_at).toLocaleDateString()}</p>
              </div>

              <div className="flex items-center gap-2">
                <button
                  onClick={() => onReindex(doc.id)}
                  className="flex items-center gap-1 px-3 py-1.5 rounded-lg bg-blue-500/10 text-blue-400 text-xs hover:bg-blue-500/20 transition-colors"
                >
                  <RefreshCw size={12} />
                  Re-index
                </button>
                <button
                  onClick={() => onDelete(doc.id)}
                  className="flex items-center gap-1 px-3 py-1.5 rounded-lg bg-red-500/10 text-red-400 text-xs hover:bg-red-500/20 transition-colors"
                >
                  <Trash2 size={12} />
                  Delete
                </button>
              </div>
            </motion.div>
          ))}
        </div>
      )}
    </div>
  );
}

// Analytics Tab
function AnalyticsTab({ analytics }: { analytics: AnalyticsSummary | null }) {
  if (!analytics) return <LoadingState />;

  return (
    <div>
      <h2 className="text-2xl font-bold text-white mb-6">Analytics</h2>

      {/* Conversations Over Time */}
      <div className="p-6 rounded-2xl glassmorphism mb-6">
        <h3 className="text-lg font-semibold text-white mb-4">Conversations Over Time</h3>
        <div className="flex items-end gap-1 h-40">
          {analytics.conversations_by_day.map((day, idx) => {
            const maxCount = Math.max(...analytics.conversations_by_day.map(d => d.count), 1);
            const height = (day.count / maxCount) * 100;
            return (
              <div
                key={idx}
                className="flex-1 flex flex-col items-center justify-end"
                title={`${day.date}: ${day.count} conversations`}
              >
                <div
                  className="w-full bg-gradient-to-t from-blue-500 to-purple-500 rounded-t-sm min-h-[4px] transition-all hover:opacity-80"
                  style={{ height: `${Math.max(height, 5)}%` }}
                />
              </div>
            );
          })}
        </div>
      </div>

      {/* Top Questions */}
      <div className="grid grid-cols-1 md:grid-cols-2 gap-6">
        <div className="p-6 rounded-2xl glassmorphism">
          <h3 className="text-lg font-semibold text-white mb-4">Most Asked Questions</h3>
          <div className="space-y-3">
            {analytics.top_questions.slice(0, 8).map((q, idx) => (
              <div key={idx} className="flex items-center justify-between gap-4">
                <p className="text-sm text-gray-300 truncate flex-1">{q.question}</p>
                <span className="text-xs px-2 py-1 rounded-full bg-purple-500/20 text-purple-300 whitespace-nowrap">
                  {q.count}x
                </span>
              </div>
            ))}
            {analytics.top_questions.length === 0 && (
              <p className="text-sm text-gray-500">No data yet</p>
            )}
          </div>
        </div>

        <div className="p-6 rounded-2xl glassmorphism">
          <h3 className="text-lg font-semibold text-white mb-4">Key Metrics</h3>
          <div className="space-y-4">
            <div className="flex items-center justify-between">
              <span className="text-sm text-gray-400">Satisfaction Score</span>
              <span className="text-sm font-medium text-white">
                {analytics.satisfaction_score?.toFixed(1) || 'N/A'}/5.0
              </span>
            </div>
            <div className="flex items-center justify-between">
              <span className="text-sm text-gray-400">Escalation Rate</span>
              <span className="text-sm font-medium text-white">
                {analytics.escalation_rate?.toFixed(1) || 0}%
              </span>
            </div>
            <div className="flex items-center justify-between">
              <span className="text-sm text-gray-400">Avg Messages/Conversation</span>
              <span className="text-sm font-medium text-white">
                {analytics.total_conversations > 0
                  ? (analytics.total_messages / analytics.total_conversations).toFixed(1)
                  : 'N/A'}
              </span>
            </div>
            <div className="flex items-center justify-between">
              <span className="text-sm text-gray-400">Leads/Week</span>
              <span className="text-sm font-medium text-white">
                {analytics.leads_this_week}
              </span>
            </div>
          </div>
        </div>
      </div>
    </div>
  );
}

// Settings Tab
function SettingsTab() {
  return (
    <div>
      <h2 className="text-2xl font-bold text-white mb-6">Settings</h2>

      <div className="space-y-6 max-w-2xl">
        {/* General Settings */}
        <div className="p-6 rounded-2xl glassmorphism">
          <h3 className="text-lg font-semibold text-white mb-4">General</h3>
          <div className="space-y-4">
            <div>
              <label className="block text-sm text-gray-400 mb-1">App Name</label>
              <input
                type="text"
                defaultValue="Orion AI Assistant"
                className="w-full px-4 py-2.5 rounded-xl bg-white/5 border border-white/10 text-white text-sm focus:outline-none focus:border-blue-500/50"
              />
            </div>
            <div>
              <label className="block text-sm text-gray-400 mb-1">Welcome Message</label>
              <textarea
                defaultValue="Hi! 👋 I'm the Orion AI Assistant. How can I help you today?"
                rows={3}
                className="w-full px-4 py-2.5 rounded-xl bg-white/5 border border-white/10 text-white text-sm focus:outline-none focus:border-blue-500/50 resize-none"
              />
            </div>
          </div>
        </div>

        {/* AI Settings */}
        <div className="p-6 rounded-2xl glassmorphism">
          <h3 className="text-lg font-semibold text-white mb-4">AI Configuration</h3>
          <div className="space-y-4">
            <div>
              <label className="block text-sm text-gray-400 mb-1">Model</label>
              <select className="w-full px-4 py-2.5 rounded-xl bg-white/5 border border-white/10 text-white text-sm focus:outline-none focus:border-blue-500/50">
                <option value="gemini-2.5-pro">Gemini 2.5 Pro</option>
                <option value="gemini-2.0-flash">Gemini 2.0 Flash</option>
                <option value="gpt-4o">GPT-4o</option>
              </select>
            </div>
            <div>
              <label className="block text-sm text-gray-400 mb-1">Confidence Threshold</label>
              <input
                type="number"
                defaultValue="0.7"
                step="0.05"
                min="0"
                max="1"
                className="w-full px-4 py-2.5 rounded-xl bg-white/5 border border-white/10 text-white text-sm focus:outline-none focus:border-blue-500/50"
              />
            </div>
            <div>
              <label className="block text-sm text-gray-400 mb-1">Top K Results</label>
              <input
                type="number"
                defaultValue="5"
                min="1"
                max="20"
                className="w-full px-4 py-2.5 rounded-xl bg-white/5 border border-white/10 text-white text-sm focus:outline-none focus:border-blue-500/50"
              />
            </div>
          </div>
        </div>

        {/* Integrations */}
        <div className="p-6 rounded-2xl glassmorphism">
          <h3 className="text-lg font-semibold text-white mb-4">Integrations</h3>
          <div className="space-y-3">
            {[
              { name: 'WhatsApp Cloud API', status: 'Not Connected' },
              { name: 'CRM Integration', status: 'Not Connected' },
              { name: 'n8n Workflows', status: 'Not Connected' },
              { name: 'Email Notifications', status: 'Not Connected' },
            ].map((integration) => (
              <div key={integration.name} className="flex items-center justify-between py-2">
                <div>
                  <p className="text-sm text-white">{integration.name}</p>
                  <p className="text-xs text-gray-500">{integration.status}</p>
                </div>
                <button className="px-3 py-1.5 rounded-lg bg-white/5 border border-white/10 text-xs text-gray-400 hover:bg-white/10 transition-colors">
                  Configure
                </button>
              </div>
            ))}
          </div>
        </div>

        <button className="px-6 py-3 rounded-xl bg-gradient-to-r from-blue-500 to-purple-600 text-white font-medium hover:shadow-lg transition-all">
          Save Settings
        </button>
      </div>
    </div>
  );
}

// Utility Components
function LoadingState() {
  return (
    <div className="flex items-center justify-center py-20">
      <div className="flex items-center gap-3 text-gray-400">
        <RefreshCw size={20} className="animate-spin" />
        <span>Loading...</span>
      </div>
    </div>
  );
}

function EmptyState({ message }: { message: string }) {
  return (
    <div className="flex flex-col items-center justify-center py-20 text-center">
      <div className="w-16 h-16 rounded-full bg-white/5 flex items-center justify-center mb-4">
        <Search size={24} className="text-gray-600" />
      </div>
      <p className="text-gray-500">{message}</p>
    </div>
  );
}
