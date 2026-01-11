import { useState, useRef, useEffect } from 'react';
import { Upload, Trash2, FileText, Users, Activity } from 'lucide-react';
import { toast } from 'sonner';
import { useLanguage } from '../hooks/useLanguage';
import { apiClient } from '../api/client';

interface KnowledgeFile {
  id: string;
  name: string;
  uploadedAt: Date;
  size: string;
}

interface AdminStats {
  total_users: number;
  total_documents: number;
  total_queries: number;
  active_sessions: number;
  total_users_all_time: number;
}

export function AdminPanel() {
  const { t } = useLanguage();
  const [files, setFiles] = useState<KnowledgeFile[]>([]);
  const [stats, setStats] = useState<AdminStats>({
    total_users: 0,
    total_documents: 0,
    total_queries: 0,
    active_sessions: 0,
    total_users_all_time: 0
  });
  const [deleteConfirm, setDeleteConfirm] = useState<string | null>(null);
  const [isDragging, setIsDragging] = useState(false);
  const [uploadingFiles, setUploadingFiles] = useState<Set<string>>(new Set());
  const [uploadQueue, setUploadQueue] = useState<File[]>([]);
  const [isProcessingQueue, setIsProcessingQueue] = useState(false);
  const [isLoadingStats, setIsLoadingStats] = useState(true);
  const [isLoadingFiles, setIsLoadingFiles] = useState(true);
  const [isMobile, setIsMobile] = useState(window.innerWidth < 640);
  const fileInputRef = useRef<HTMLInputElement>(null);

  useEffect(() => {
    loadStats();
    loadFiles();

    const handleResize = () => {
      setIsMobile(window.innerWidth < 640);
    };

    window.addEventListener('resize', handleResize);
    return () => window.removeEventListener('resize', handleResize);
  }, []);

  // Process upload queue sequentially
  useEffect(() => {
    const processQueue = async () => {
      if (isProcessingQueue || uploadQueue.length === 0) return;
      
      setIsProcessingQueue(true);
      const file = uploadQueue[0];

      await processFileUpload(file);

      setUploadQueue(prev => prev.slice(1));
      setIsProcessingQueue(false);
    };

    processQueue();
  }, [uploadQueue, isProcessingQueue]);

  const loadStats = async () => {
    try {
      setIsLoadingStats(true);
      const data = await apiClient.getAdminStats();
      setStats(data);
    } catch (error) {
      console.error('Failed to load stats:', error);
    } finally {
      setIsLoadingStats(false);
    }
  };

  const loadFiles = async () => {
    try {
      setIsLoadingFiles(true);
      const data = await apiClient.getFiles();

      // Transform backend data to frontend format
      const transformedFiles = (data || []).map((doc: any) => ({
        id: String(doc.id),
        name: doc.name,
        uploadedAt: doc.created_at ? new Date(doc.created_at) : new Date(),
        size: formatFileSize(doc.file_size || 0)
      }));

      setFiles(transformedFiles);
    } catch (error) {
      console.error('Failed to load files:', error);
      setFiles([]);
    } finally {
      setIsLoadingFiles(false);
    }
  };

  const formatFileSize = (bytes: number): string => {
    if (bytes < 1024) return bytes + ' B';
    if (bytes < 1024 * 1024) return (bytes / 1024).toFixed(1) + ' KB';
    return (bytes / (1024 * 1024)).toFixed(1) + ' MB';
  };

  const handleFileUpload = async (uploadedFiles: FileList | null) => {
    if (!uploadedFiles || uploadedFiles.length === 0) return;

    const filesToUpload = Array.from(uploadedFiles);

    // Limit to 5 files at once
    if (filesToUpload.length > 5) {
      toast.error('Maximum 5 files at once', {
        description: `You selected ${filesToUpload.length} files. Please select up to 5 files.`,
      });
      return;
    }

    // Check for duplicate names in current queue
    const currentNames = new Set(uploadQueue.map(f => f.name));
    const newFiles = filesToUpload.filter(f => !currentNames.has(f.name));
    
    if (newFiles.length > 0) {
      setUploadQueue(prev => [...prev, ...newFiles]);
    }
  };

  const processFileUpload = async (file: File) => {
    const fileName = file.name;
    let toastId: string | number | undefined;
    
    try {
      setUploadingFiles(prev => new Set(prev).add(fileName));
      
      // Show loading toast that stays until we update it
      toastId = toast.loading(`Uploading ${fileName}...`, {
        duration: Infinity
      });
      
      // Call backend and get job_id
      const response = await apiClient.uploadFile(file);
      const jobId = response.job_id;

      // Poll for job status
      const result = await pollJobStatus(jobId, fileName);

      if (result.status === 'completed') {
        // Update the same toast to success
        toast.success(`${fileName} uploaded successfully`, {
          id: toastId
        });
        // Reload both files list and stats
        await Promise.all([loadFiles(), loadStats()]);
      } else {
        throw new Error(result.error || 'Upload failed');
      }

    } catch (error) {
      console.error('File upload failed:', error);
      // Update the same toast to error
      toast.error(`Failed to upload ${fileName}`, {
        id: toastId,
        description: error instanceof Error ? error.message : 'Unknown error'
      });
    } finally {
      setUploadingFiles(prev => {
        const newSet = new Set(prev);
        newSet.delete(fileName);
        return newSet;
      });
    }
  };

  const pollJobStatus = async (jobId: string, fileName: string): Promise<any> => {
    const maxAttempts = 150; // 5 minutes (150 * 2 seconds)
    const pollInterval = 2000; // 2 seconds
    let consecutiveErrors = 0;
    const maxConsecutiveErrors = 5;

    for (let attempt = 0; attempt < maxAttempts; attempt++) {
      try {
        const jobStatus = await apiClient.getUploadStatus(jobId);

        // Reset error counter on successful poll
        consecutiveErrors = 0;

        if (jobStatus.status === 'completed' || jobStatus.status === 'failed') {
          return jobStatus;
        }

        // Wait before next poll
        await new Promise(resolve => setTimeout(resolve, pollInterval));

      } catch (error) {
        consecutiveErrors++;
        console.error(`Poll error (${consecutiveErrors}/${maxConsecutiveErrors}):`, error);
        
        // Only fail if we have too many consecutive errors
        if (consecutiveErrors >= maxConsecutiveErrors) {
          throw new Error('Failed to check upload status - too many errors');
        }
        
        // Wait before retry
        await new Promise(resolve => setTimeout(resolve, pollInterval));
      }
    }

    throw new Error('Upload timeout - processing took too long');
  };

  const handleDragOver = (e: React.DragEvent) => {
    e.preventDefault();
    setIsDragging(true);
  };

  const handleDragLeave = (e: React.DragEvent) => {
    e.preventDefault();
    setIsDragging(false);
  };

  const handleDrop = (e: React.DragEvent) => {
    e.preventDefault();
    setIsDragging(false);
    handleFileUpload(e.dataTransfer.files);
  };

  const handleFileInputChange = (e: React.ChangeEvent<HTMLInputElement>) => {
    handleFileUpload(e.target.files);
    if (fileInputRef.current) {
      fileInputRef.current.value = '';
    }
  };

  const handleDelete = async (id: string) => {
    if (deleteConfirm === id) {
      try {
        await apiClient.deleteFile(id);
        // Reload both files list and stats
        await Promise.all([loadFiles(), loadStats()]);
        setDeleteConfirm(null);
      } catch (error) {
        console.error('Failed to delete file:', error);
        alert('Failed to delete file. Please try again.');
      }
    } else {
      setDeleteConfirm(id);
      setTimeout(() => setDeleteConfirm(null), 3000);
    }
  };

  return (
    <div className="flex-1 overflow-y-auto px-6 py-6">
      <div className="max-w-5xl mx-auto">
        {/* Statistics Section */}
        <div className="mb-8">
          <h2 className="mb-4 text-base" style={{ color: '#1A1A1A' }}>{t('admin.stats.title')}</h2>
          <div 
            style={{ 
              display: 'grid',
              gridTemplateColumns: isMobile ? '1fr' : 'repeat(2, 1fr)',
              gap: '1rem'
            }}
          >
            <div 
              className="rounded p-4"
              style={{ 
                backgroundColor: '#FFFFFF',
                border: '1px solid #E0E0E0'
              }}
            >
              <div className="flex items-center gap-3 mb-2">
                <Activity size={18} style={{ color: '#5F5F5F' }} />
                <span className="text-sm" style={{ color: '#5F5F5F' }}>{t('admin.stats.activeUsers')}</span>
              </div>
              <p className="text-2xl" style={{ color: '#1A1A1A' }}>
                {isLoadingStats ? '...' : stats.active_sessions}
              </p>
            </div>

            <div 
              className="rounded p-4"
              style={{ 
                backgroundColor: '#FFFFFF',
                border: '1px solid #E0E0E0'
              }}
            >
              <div className="flex items-center gap-3 mb-2">
                <Users size={18} style={{ color: '#5F5F5F' }} />
                <span className="text-sm" style={{ color: '#5F5F5F' }}>{t('admin.stats.monthlyUsers')}</span>
              </div>
              <p className="text-2xl" style={{ color: '#1A1A1A' }}>
                {isLoadingStats ? '...' : stats.total_users}
              </p>
            </div>

            <div 
              className="rounded p-4"
              style={{ 
                backgroundColor: '#FFFFFF',
                border: '1px solid #E0E0E0'
              }}
            >
              <div className="flex items-center gap-3 mb-2">
                <Users size={18} style={{ color: '#5F5F5F' }} />
                <span className="text-sm" style={{ color: '#5F5F5F' }}>{t('admin.stats.totalUsersAllTime')}</span>
              </div>
              <p className="text-2xl" style={{ color: '#1A1A1A' }}>
                {isLoadingStats ? '...' : stats.total_users_all_time}
              </p>
            </div>

            <div 
              className="rounded p-4"
              style={{ 
                backgroundColor: '#FFFFFF',
                border: '1px solid #E0E0E0'
              }}
            >
              <div className="flex items-center gap-3 mb-2">
                <FileText size={18} style={{ color: '#5F5F5F' }} />
                <span className="text-sm" style={{ color: '#5F5F5F' }}>{t('admin.stats.knowledgeFiles')}</span>
              </div>
              <p className="text-2xl" style={{ color: '#1A1A1A' }}>
                {isLoadingFiles ? '...' : files.length}
              </p>
            </div>
          </div>
        </div>

        {/* File Management Section */}
        <div>
          <div className="flex items-center justify-between mb-4">
            <h2 className="text-base" style={{ color: '#1A1A1A' }}>{t('admin.files.title')}</h2>
          </div>

          <div
            onDragOver={handleDragOver}
            onDragLeave={handleDragLeave}
            onDrop={handleDrop}
            className="rounded mb-4 transition-all cursor-pointer"
            style={{
              backgroundColor: isDragging ? '#F3F3F3' : '#FFFFFF',
              border: isDragging ? '2px dashed #E22E2F' : '2px dashed #E0E0E0',
              opacity: uploadQueue.length > 0 ? 0.6 : 1,
              pointerEvents: uploadQueue.length > 0 ? 'none' : 'auto'
            }}
            onClick={() => fileInputRef.current?.click()}
          >
            <div className="px-6 py-8 text-center">
              <Upload 
                size={32} 
                className="mx-auto mb-3" 
                style={{ color: isDragging ? '#E22E2F' : '#9E9E9E' }} 
              />
              <p className="mb-1" style={{ color: '#1A1A1A' }}>
                {uploadQueue.length > 0 ? t('admin.files.uploading') : t('admin.files.dragDrop')}
              </p>
              <p className="text-sm mb-3" style={{ color: '#9E9E9E' }}>
                {t('admin.files.or')}
              </p>
              <button
                onClick={(e) => {
                  e.stopPropagation();
                  fileInputRef.current?.click();
                }}
                className="px-4 py-2 rounded text-sm transition-opacity hover:opacity-90 inline-flex items-center gap-2"
                style={{
                  backgroundColor: '#E22E2F',
                  color: '#FFFFFF'
                }}
                disabled={uploadQueue.length > 0}
              >
                <Upload size={16} />
                <span>{t('admin.files.choose')}</span>
              </button>
            </div>
          </div>

          <input
            ref={fileInputRef}
            type="file"
            multiple
            onChange={handleFileInputChange}
            style={{ display: 'none' }}
            accept=".pdf,.doc,.docx,.txt"
          />

          <div 
            className="rounded overflow-hidden"
            style={{ 
              backgroundColor: '#FFFFFF',
              border: '1px solid #E0E0E0'
            }}
          >
            {files.length === 0 ? (
              <div className="px-6 py-12 text-center">
                <FileText size={48} className="mx-auto mb-3" style={{ color: '#E0E0E0' }} />
                <p style={{ color: '#9E9E9E' }}>{t('admin.files.empty')}</p>
              </div>
            ) : (
              <div className="divide-y" style={{ borderColor: '#E0E0E0' }}>
                {files.map(file => (
                  <div 
                    key={file.id}
                    className="px-6 py-4 flex items-center justify-between gap-4 hover:bg-gray-50 transition-colors"
                  >
                    <div className="flex items-center gap-3 flex-1 min-w-0">
                      <FileText size={20} style={{ color: '#5F5F5F' }} className="shrink-0" />
                      <div className="min-w-0 flex-1">
                        <p className="truncate" style={{ color: '#1A1A1A' }}>{file.name}</p>
                        <p className="text-sm" style={{ color: '#9E9E9E' }}>
                          {file.size} • {file.uploadedAt.toLocaleDateString()}
                        </p>
                      </div>
                    </div>
                    <button
                      onClick={() => handleDelete(file.id)}
                      className="shrink-0 px-3 py-2 rounded text-sm transition-colors"
                      style={{
                        backgroundColor: deleteConfirm === file.id ? '#E22E2F' : 'transparent',
                        color: deleteConfirm === file.id ? '#FFFFFF' : '#E22E2F',
                        border: `1px solid ${deleteConfirm === file.id ? '#E22E2F' : '#E0E0E0'}`
                      }}
                    >
                      <div className="flex items-center gap-2">
                        <Trash2 size={16} />
                        <span>{deleteConfirm === file.id ? t('admin.files.confirm') : t('admin.files.delete')}</span>
                      </div>
                    </button>
                  </div>
                ))}
              </div>
            )}
          </div>

          <p className="mt-3 text-sm" style={{ color: '#9E9E9E' }}>
            {t('admin.files.note')}
          </p>
        </div>
      </div>
    </div>
  );
}