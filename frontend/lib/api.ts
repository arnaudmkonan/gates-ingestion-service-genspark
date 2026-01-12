/**
 * API client for G.A.T.E.S. Ingestion Service
 */
import axios from 'axios';

const API_URL = process.env.NEXT_PUBLIC_API_URL || 'http://localhost:8001';
const API_V1 = `${API_URL}/api/v1`;

const api = axios.create({
  baseURL: API_V1,
  headers: {
    'Content-Type': 'application/json',
  },
});

export interface Document {
  id: string;
  tenant_id: string;
  collection?: string;
  original_filename: string;
  storage_path: string;
  mime_type?: string;
  extension?: string;
  file_size_bytes?: number;
  declared_doc_type?: string;
  inferred_doc_type?: string;
  status: 'uploaded' | 'queued' | 'processing' | 'completed' | 'error';
  created_at: string;
  updated_at?: string;
}

export interface Job {
  id: string;
  tenant_id: string;
  document_id: string;
  stage: 'upload' | 'extract' | 'normalize' | 'vectorize';
  status: 'queued' | 'running' | 'completed' | 'failed';
  error_message?: string;
  metadata?: any;
  created_at: string;
  updated_at?: string;
}

export interface SearchResult {
  document_id: string;
  chunk_id: string;
  chunk_text: string;
  similarity_score: number;
  metadata?: any;
  document_filename: string;
  document_type?: string;
}

// Documents API
export const documentsApi = {
  upload: async (
    file: File,
    tenantId: string,
    collection?: string,
    declaredDocType?: string
  ): Promise<Document> => {
    const formData = new FormData();
    formData.append('file', file);
    formData.append('tenant_id', tenantId);
    if (collection) formData.append('collection', collection);
    if (declaredDocType) formData.append('declared_doc_type', declaredDocType);

    const response = await api.post('/documents/upload', formData, {
      headers: {
        'Content-Type': 'multipart/form-data',
      },
    });
    return response.data;
  },

  list: async (params?: {
    tenant_id?: string;
    status?: string;
    doc_type?: string;
    collection?: string;
    page?: number;
    page_size?: number;
  }): Promise<{ documents: Document[]; total: number; page: number; page_size: number }> => {
    const response = await api.get('/documents', { params });
    return response.data;
  },

  get: async (documentId: string): Promise<Document> => {
    const response = await api.get(`/documents/${documentId}`);
    return response.data;
  },

  getRaw: async (documentId: string): Promise<any[]> => {
    const response = await api.get(`/documents/${documentId}/raw`);
    return response.data;
  },

  getNormalized: async (documentId: string): Promise<any> => {
    const response = await api.get(`/documents/${documentId}/normalized`);
    return response.data;
  },

  delete: async (documentId: string): Promise<void> => {
    await api.delete(`/documents/${documentId}`);
  },
};

// Jobs API
export const jobsApi = {
  list: async (params?: {
    tenant_id?: string;
    document_id?: string;
    status?: string;
    stage?: string;
    page?: number;
    page_size?: number;
  }): Promise<{ jobs: Job[]; total: number; page: number; page_size: number }> => {
    const response = await api.get('/jobs', { params });
    return response.data;
  },

  get: async (jobId: string): Promise<Job> => {
    const response = await api.get(`/jobs/${jobId}`);
    return response.data;
  },

  reprocess: async (jobId: string): Promise<Job> => {
    const response = await api.post(`/jobs/${jobId}/reprocess`);
    return response.data;
  },
};

// Search API
export const searchApi = {
  semantic: async (
    query: string,
    tenantId: string,
    limit: number = 10,
    filters?: { doc_type?: string; collection?: string }
  ): Promise<{ results: SearchResult[]; query: string; total_results: number }> => {
    const response = await api.post('/search/semantic', {
      query,
      tenant_id: tenantId,
      limit,
      ...filters,
    });
    return response.data;
  },
};

export default api;
