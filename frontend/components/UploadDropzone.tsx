'use client';

import { useCallback, useState } from 'react';
import { useDropzone } from 'react-dropzone';
import { Upload, File, CheckCircle, AlertCircle } from 'lucide-react';
import { documentsApi } from '@/lib/api';

interface UploadDropzoneProps {
  tenantId: string;
  collection?: string;
  onUploadComplete?: () => void;
}

export default function UploadDropzone({
  tenantId,
  collection,
  onUploadComplete,
}: UploadDropzoneProps) {
  const [uploading, setUploading] = useState(false);
  const [uploadStatus, setUploadStatus] = useState<{
    success?: string;
    error?: string;
  }>({});

  const onDrop = useCallback(
    async (acceptedFiles: File[]) => {
      setUploading(true);
      setUploadStatus({});

      try {
        for (const file of acceptedFiles) {
          await documentsApi.upload(file, tenantId, collection);
        }

        setUploadStatus({
          success: `✅ Successfully uploaded ${acceptedFiles.length} file(s)`,
        });

        if (onUploadComplete) {
          onUploadComplete();
        }
      } catch (error: any) {
        setUploadStatus({
          error: `❌ Upload failed: ${error.response?.data?.detail || error.message}`,
        });
      } finally {
        setUploading(false);
      }
    },
    [tenantId, collection, onUploadComplete]
  );

  const { getRootProps, getInputProps, isDragActive } = useDropzone({
    onDrop,
    multiple: true,
  });

  return (
    <div className="w-full">
      <div
        {...getRootProps()}
        className={`
          relative border-3 border-dashed rounded-3xl p-20 text-center cursor-pointer
          transition-all duration-500 overflow-hidden group
          ${isDragActive 
            ? 'border-blue-500 bg-gradient-to-br from-blue-100 via-indigo-50 to-purple-50 shadow-2xl scale-[1.02] ring-4 ring-blue-500/20' 
            : 'border-gray-300 hover:border-blue-400 hover:bg-gradient-to-br hover:from-gray-50 hover:via-blue-50/50 hover:to-indigo-50/50 hover:shadow-xl'
          }
          ${uploading ? 'opacity-60 cursor-not-allowed' : ''}
        `}
      >
        {/* Animated background gradients */}
        <div className={`absolute inset-0 transition-opacity duration-500 ${
          isDragActive ? 'opacity-100' : 'opacity-0 group-hover:opacity-50'
        }`}>
          <div className="absolute top-0 left-0 w-full h-full bg-gradient-to-r from-blue-400/20 via-indigo-400/20 to-purple-400/20 animate-pulse"></div>
          <div className="absolute top-1/2 left-1/2 -translate-x-1/2 -translate-y-1/2 w-96 h-96 bg-blue-400/10 rounded-full blur-3xl"></div>
        </div>
        
        <input {...getInputProps()} disabled={uploading} />
        
        <div className="relative z-10">
          <div className={`inline-flex items-center justify-center w-24 h-24 rounded-2xl mb-8 transition-all duration-500 shadow-xl ${
            isDragActive 
              ? 'bg-gradient-to-br from-blue-500 to-indigo-600 text-white scale-110 rotate-6' 
              : 'bg-gradient-to-br from-blue-100 via-indigo-100 to-purple-100 text-blue-600 group-hover:scale-105 group-hover:rotate-3'
          }`}>
            <Upload className={`h-12 w-12 transition-all duration-500 ${isDragActive ? 'scale-110 animate-bounce' : 'group-hover:scale-110'}`} />
          </div>
          
          {isDragActive ? (
            <div className="space-y-3">
              <p className="text-2xl font-bold bg-gradient-to-r from-blue-600 to-indigo-600 bg-clip-text text-transparent animate-pulse">
                Drop files here...
              </p>
              <p className="text-base text-gray-600 font-medium">
                Release to upload your documents
              </p>
              <div className="flex items-center justify-center gap-2 mt-4">
                <div className="w-2 h-2 bg-blue-500 rounded-full animate-bounce"></div>
                <div className="w-2 h-2 bg-indigo-500 rounded-full animate-bounce delay-75"></div>
                <div className="w-2 h-2 bg-purple-500 rounded-full animate-bounce delay-150"></div>
              </div>
            </div>
          ) : (
            <div className="space-y-3">
              <p className="text-2xl font-bold text-gray-900 mb-2">
                Drop files here or click to upload
              </p>
              <p className="text-base text-gray-600 font-medium">
                Supports PDF, Office documents, CSV, Excel, and more
              </p>
              <div className="flex items-center justify-center gap-4 mt-6">
                <div className="px-4 py-2 bg-white/80 rounded-xl shadow-sm border border-gray-200">
                  <span className="text-2xl">📄</span>
                </div>
                <div className="px-4 py-2 bg-white/80 rounded-xl shadow-sm border border-gray-200">
                  <span className="text-2xl">📊</span>
                </div>
                <div className="px-4 py-2 bg-white/80 rounded-xl shadow-sm border border-gray-200">
                  <span className="text-2xl">📋</span>
                </div>
                <div className="px-4 py-2 bg-white/80 rounded-xl shadow-sm border border-gray-200">
                  <span className="text-2xl">📑</span>
                </div>
              </div>
            </div>
          )}
        </div>
      </div>

      {/* Status Messages */}
      {uploadStatus.success && (
        <div className="mt-6 p-4 bg-gradient-to-r from-green-50 to-emerald-50 border-2 border-green-200 rounded-xl flex items-center gap-3 shadow-md animate-in slide-in-from-top-2 duration-300">
          <div className="p-1 bg-green-500 rounded-full">
            <CheckCircle className="h-5 w-5 text-white" />
          </div>
          <p className="text-green-800 font-medium">{uploadStatus.success}</p>
        </div>
      )}

      {uploadStatus.error && (
        <div className="mt-6 p-4 bg-gradient-to-r from-red-50 to-rose-50 border-2 border-red-200 rounded-xl flex items-center gap-3 shadow-md animate-in slide-in-from-top-2 duration-300">
          <div className="p-1 bg-red-500 rounded-full">
            <AlertCircle className="h-5 w-5 text-white" />
          </div>
          <p className="text-red-800 font-medium">{uploadStatus.error}</p>
        </div>
      )}

      {uploading && (
        <div className="mt-6 text-center">
          <div className="inline-flex flex-col items-center gap-3">
            <div className="relative">
              <div className="animate-spin rounded-full h-12 w-12 border-4 border-blue-200 border-t-blue-600"></div>
              <div className="absolute inset-0 flex items-center justify-center">
                <Upload className="h-5 w-5 text-blue-600 animate-pulse" />
              </div>
            </div>
            <p className="text-sm font-medium text-gray-700">Uploading your documents...</p>
            <p className="text-xs text-gray-500">Please wait while we process your files</p>
          </div>
        </div>
      )}
    </div>
  );
}
