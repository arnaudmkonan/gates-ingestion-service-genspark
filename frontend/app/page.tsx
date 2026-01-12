'use client';

import { useState } from 'react';
import UploadDropzone from '@/components/UploadDropzone';
import DocumentList from '@/components/DocumentList';
import { Sparkles, FileText, RefreshCw, Zap, Shield, Search, TrendingUp, ArrowRight } from 'lucide-react';

const DEFAULT_TENANT = 'default';

export default function HomePage() {
  const [refreshTrigger, setRefreshTrigger] = useState(0);
  const [collection, setCollection] = useState('');

  const handleUploadComplete = () => {
    // Trigger document list refresh
    setRefreshTrigger((prev) => prev + 1);
  };

  return (
    <div className="min-h-screen bg-gradient-to-br from-indigo-50 via-white to-blue-50 relative overflow-hidden">
      {/* Animated background elements */}
      <div className="absolute inset-0 overflow-hidden pointer-events-none">
        <div className="absolute top-0 -left-4 w-96 h-96 bg-blue-400/10 rounded-full blur-3xl animate-pulse"></div>
        <div className="absolute top-1/2 -right-4 w-96 h-96 bg-indigo-400/10 rounded-full blur-3xl animate-pulse delay-1000"></div>
        <div className="absolute bottom-0 left-1/3 w-96 h-96 bg-purple-400/10 rounded-full blur-3xl animate-pulse delay-2000"></div>
      </div>

      {/* Header with gradient */}
      <header className="relative bg-white/70 backdrop-blur-xl border-b border-white/20 shadow-lg">
        <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 py-10">
          <div className="flex items-center gap-4 mb-3">
            <div className="relative">
              <div className="absolute inset-0 bg-gradient-to-br from-blue-500 via-indigo-500 to-purple-600 rounded-2xl blur-lg opacity-50"></div>
              <div className="relative p-3 bg-gradient-to-br from-blue-600 via-indigo-600 to-purple-600 rounded-2xl shadow-xl">
                <Sparkles className="h-7 w-7 text-white" />
              </div>
            </div>
            <div>
              <h1 className="text-5xl font-extrabold bg-gradient-to-r from-blue-600 via-indigo-600 to-purple-600 bg-clip-text text-transparent leading-tight">
                G.A.T.E.S.
              </h1>
              <h2 className="text-2xl font-bold text-gray-800 mt-1">Ingestion Hub</h2>
            </div>
          </div>
          <p className="ml-20 text-lg text-gray-600 font-medium">
            Transform customs & trade documents into structured, searchable data with AI
          </p>
        </div>
      </header>

      {/* Main Content */}
      <main className="relative max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 py-12">
        {/* Stats/Features Banner */}
        <div className="grid grid-cols-1 md:grid-cols-3 gap-6 mb-10">
          <div className="bg-gradient-to-br from-blue-500 to-blue-600 rounded-2xl p-6 text-white shadow-xl transform hover:scale-105 transition-transform">
            <div className="flex items-center justify-between mb-2">
              <Zap className="h-8 w-8" />
              <TrendingUp className="h-5 w-5 opacity-80" />
            </div>
            <h3 className="text-2xl font-bold mb-1">AI-Powered</h3>
            <p className="text-blue-100 text-sm">Intelligent extraction & normalization</p>
          </div>
          <div className="bg-gradient-to-br from-indigo-500 to-indigo-600 rounded-2xl p-6 text-white shadow-xl transform hover:scale-105 transition-transform">
            <div className="flex items-center justify-between mb-2">
              <Shield className="h-8 w-8" />
              <TrendingUp className="h-5 w-5 opacity-80" />
            </div>
            <h3 className="text-2xl font-bold mb-1">Secure</h3>
            <p className="text-indigo-100 text-sm">Enterprise-grade security & privacy</p>
          </div>
          <div className="bg-gradient-to-br from-purple-500 to-purple-600 rounded-2xl p-6 text-white shadow-xl transform hover:scale-105 transition-transform">
            <div className="flex items-center justify-between mb-2">
              <Search className="h-8 w-8" />
              <TrendingUp className="h-5 w-5 opacity-80" />
            </div>
            <h3 className="text-2xl font-bold mb-1">Semantic</h3>
            <p className="text-purple-100 text-sm">Natural language search & discovery</p>
          </div>
        </div>

        {/* Upload Section */}
        <section className="mb-10">
          <div className="relative bg-white/80 backdrop-blur-xl rounded-3xl shadow-2xl border border-white/50 p-10 hover:shadow-3xl transition-all duration-500 overflow-hidden">
            {/* Decorative gradient overlay */}
            <div className="absolute top-0 right-0 w-64 h-64 bg-gradient-to-br from-blue-400/20 to-purple-400/20 rounded-full blur-3xl -mr-32 -mt-32"></div>
            
            <div className="relative">
              <div className="flex items-center gap-4 mb-8">
                <div className="p-3 bg-gradient-to-br from-blue-500 to-indigo-600 rounded-xl shadow-lg">
                  <FileText className="h-6 w-6 text-white" />
                </div>
                <div>
                  <h2 className="text-3xl font-bold text-gray-900">
                    Upload Documents
                  </h2>
                  <p className="text-gray-600 mt-1">Get started by uploading your first document</p>
                </div>
              </div>

              {/* Collection Input */}
              <div className="mb-8">
                <label
                  htmlFor="collection"
                  className="block text-sm font-bold text-gray-800 mb-3"
                >
                  Collection <span className="text-gray-400 font-normal text-xs">(Optional)</span>
                </label>
                <div className="relative">
                  <input
                    type="text"
                    id="collection"
                    value={collection}
                    onChange={(e) => setCollection(e.target.value)}
                    placeholder="e.g., client-abc, case-2024-001"
                    className="w-full px-5 py-4 border-2 border-gray-200 rounded-2xl focus:ring-4 focus:ring-blue-500/20 focus:border-blue-500 transition-all bg-white text-gray-900 placeholder-gray-400 text-lg shadow-sm hover:shadow-md"
                  />
                  <div className="absolute right-4 top-1/2 -translate-y-1/2">
                    <ArrowRight className="h-5 w-5 text-gray-400" />
                  </div>
                </div>
                <div className="mt-3 flex items-start gap-2 p-3 bg-blue-50/50 rounded-xl border border-blue-100">
                  <span className="text-xl">💡</span>
                  <p className="text-sm text-gray-700 font-medium">
                    Group documents by client, case, or project for better organization and faster retrieval
                  </p>
                </div>
              </div>

              {/* Dropzone */}
              <UploadDropzone
                tenantId={DEFAULT_TENANT}
                collection={collection || undefined}
                onUploadComplete={handleUploadComplete}
              />
            </div>
          </div>
        </section>

        {/* Documents Section */}
        <section>
          <div className="relative bg-white/80 backdrop-blur-xl rounded-3xl shadow-2xl border border-white/50 p-10 overflow-hidden">
            {/* Decorative gradient overlay */}
            <div className="absolute bottom-0 left-0 w-64 h-64 bg-gradient-to-tr from-indigo-400/20 to-purple-400/20 rounded-full blur-3xl -ml-32 -mb-32"></div>
            
            <div className="relative">
              <div className="flex items-center justify-between mb-8">
                <div className="flex items-center gap-4">
                  <div className="p-3 bg-gradient-to-br from-indigo-500 to-purple-600 rounded-xl shadow-lg">
                    <FileText className="h-6 w-6 text-white" />
                  </div>
                  <div>
                    <h2 className="text-3xl font-bold text-gray-900">
                      Recent Documents
                    </h2>
                    <p className="text-gray-600 mt-1 text-sm">View and manage your processed documents</p>
                  </div>
                </div>
                <button
                  onClick={() => setRefreshTrigger((prev) => prev + 1)}
                  className="flex items-center gap-2 px-5 py-3 text-sm font-bold text-white bg-gradient-to-r from-blue-500 to-indigo-600 hover:from-blue-600 hover:to-indigo-700 rounded-xl transition-all duration-200 shadow-lg hover:shadow-xl transform hover:scale-105"
                >
                  <RefreshCw className="h-4 w-4" />
                  Refresh
                </button>
              </div>

              <DocumentList tenantId={DEFAULT_TENANT} refreshTrigger={refreshTrigger} />
            </div>
          </div>
        </section>
      </main>
    </div>
  );
}
