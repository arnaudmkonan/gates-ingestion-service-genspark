'use client';

import { useEffect, useState } from 'react';
import { documentsApi, Document } from '@/lib/api';
import { FileText, CheckCircle, AlertCircle, Loader } from 'lucide-react';
import Link from 'next/link';

interface DocumentListProps {
  tenantId: string;
  refreshTrigger?: number;
}

const statusIcons = {
  uploaded: Loader,
  queued: Loader,
  processing: Loader,
  completed: CheckCircle,
  error: AlertCircle,
};

const statusColors = {
  uploaded: 'text-blue-500',
  queued: 'text-yellow-500',
  processing: 'text-blue-500 animate-spin',
  completed: 'text-green-500',
  error: 'text-red-500',
};

export default function DocumentList({ tenantId, refreshTrigger }: DocumentListProps) {
  const [documents, setDocuments] = useState<Document[]>([]);
  const [loading, setLoading] = useState(true);

  const fetchDocuments = async () => {
    try {
      const response = await documentsApi.list({
        tenant_id: tenantId,
        page: 1,
        page_size: 50,
      });
      setDocuments(response.documents);
    } catch (error) {
      console.error('Error fetching documents:', error);
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    fetchDocuments();
  }, [tenantId, refreshTrigger]);

  if (loading) {
    return (
      <div className="flex flex-col items-center justify-center py-16">
        <div className="relative">
          <div className="animate-spin rounded-full h-12 w-12 border-4 border-blue-200 border-t-blue-600"></div>
          <div className="absolute inset-0 flex items-center justify-center">
            <FileText className="h-5 w-5 text-blue-600 animate-pulse" />
          </div>
        </div>
        <p className="mt-4 text-sm font-medium text-gray-600">Loading documents...</p>
      </div>
    );
  }

  if (documents.length === 0) {
    return (
      <div className="text-center py-20 relative">
        <div className="inline-flex items-center justify-center w-24 h-24 rounded-3xl bg-gradient-to-br from-blue-100 via-indigo-100 to-purple-100 mb-8 shadow-lg">
          <FileText className="h-12 w-12 text-gray-400" />
        </div>
        <h3 className="text-2xl font-bold text-gray-800 mb-3">
          No documents yet
        </h3>
        <p className="text-gray-600 max-w-lg mx-auto text-lg mb-8">
          Upload your first document above to get started. We support PDFs, Office documents, CSV files, and more.
        </p>
        <div className="flex items-center justify-center gap-6 text-sm">
          <div className="flex items-center gap-2 px-4 py-2 bg-gradient-to-r from-blue-50 to-indigo-50 rounded-xl border border-blue-100">
            <span className="text-lg">✨</span>
            <span className="font-semibold text-gray-700">AI-powered extraction</span>
          </div>
          <div className="flex items-center gap-2 px-4 py-2 bg-gradient-to-r from-indigo-50 to-purple-50 rounded-xl border border-indigo-100">
            <span className="text-lg">📊</span>
            <span className="font-semibold text-gray-700">Smart normalization</span>
          </div>
          <div className="flex items-center gap-2 px-4 py-2 bg-gradient-to-r from-purple-50 to-pink-50 rounded-xl border border-purple-100">
            <span className="text-lg">🔍</span>
            <span className="font-semibold text-gray-700">Semantic search</span>
          </div>
        </div>
      </div>
    );
  }

  return (
    <div className="space-y-3">
      {documents.map((doc) => {
        const StatusIcon = statusIcons[doc.status];
        const statusColor = statusColors[doc.status];

        return (
          <Link
            key={doc.id}
            href={`/documents/${doc.id}`}
            className="group block p-5 bg-gradient-to-r from-white to-gray-50/50 border-2 border-gray-200 rounded-xl hover:border-blue-300 hover:shadow-lg hover:shadow-blue-100/50 transition-all duration-300 hover:-translate-y-0.5"
          >
            <div className="flex items-start justify-between">
              <div className="flex items-start gap-4 flex-1 min-w-0">
                <div className="flex-shrink-0 p-2 bg-gradient-to-br from-blue-50 to-indigo-50 rounded-lg group-hover:from-blue-100 group-hover:to-indigo-100 transition-colors">
                  <FileText className="h-5 w-5 text-blue-600" />
                </div>
                <div className="flex-1 min-w-0">
                  <h3 className="font-semibold text-gray-900 truncate group-hover:text-blue-600 transition-colors">
                    {doc.original_filename}
                  </h3>
                  <div className="mt-2 flex flex-wrap items-center gap-3 text-sm text-gray-600">
                    <span className="inline-flex items-center gap-1 px-2 py-1 bg-gray-100 rounded-md">
                      <span className="text-xs">📄</span>
                      {doc.inferred_doc_type || 'Processing...'}
                    </span>
                    {doc.collection && (
                      <span className="inline-flex items-center gap-1 px-2 py-1 bg-indigo-100 text-indigo-700 rounded-md">
                        <span className="text-xs">📁</span>
                        {doc.collection}
                      </span>
                    )}
                    {doc.file_size_bytes && (
                      <span className="text-gray-500">
                        {(doc.file_size_bytes / 1024).toFixed(1)} KB
                      </span>
                    )}
                  </div>
                </div>
              </div>

              <div className="flex items-center gap-3 ml-4 flex-shrink-0">
                <div className={`flex items-center gap-2 px-3 py-1.5 rounded-lg bg-white border-2 ${
                  doc.status === 'completed' ? 'border-green-200 bg-green-50' :
                  doc.status === 'error' ? 'border-red-200 bg-red-50' :
                  doc.status === 'processing' ? 'border-blue-200 bg-blue-50' :
                  'border-gray-200 bg-gray-50'
                }`}>
                  <StatusIcon className={`h-4 w-4 ${statusColor}`} />
                  <span className="text-xs font-semibold text-gray-700 capitalize">
                    {doc.status}
                  </span>
                </div>
              </div>
            </div>
          </Link>
        );
      })}
    </div>
  );
}
