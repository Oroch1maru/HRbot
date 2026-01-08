import { useState, useRef, useEffect } from 'react';
import { Upload, Trash2, FileText, Users, Activity } from 'lucide-react';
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
  const [isUploading, setIsUploading] = useState(false);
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
      setFiles(data || []);
    } catch (error) {
      console.error('Failed to load files:', error);
      setFiles([]);
    } finally {
      setIsLoadingFiles(false);
    }
  };

  const handleFileUpload = async (uploadedFiles: FileList | null) => {
    if (!uploadedFiles || uploadedFiles.length === 0) return;

    setIsUploading(true);

    try {
      for (const file of Array.from(uploadedFiles)) {
        await apiClient.uploadFile(file);
      }
      await loadFiles();
    } catch (error) {
      console.error('File upload failed:', error);
      alert('File upload failed. Please try again.');
    } finally {
      setIsUploading(false);
    }
  };

  const formatFileSize = (bytes: number): string => {
    if (bytes < 1024) return bytes + ' B';
    if (bytes < 1024 * 1024) return (bytes / 1024).toFixed(1) + ' KB';
    return (bytes / (1024 * 1024)).toFixed(1) + ' MB';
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
        setFiles(prev => prev.filter(f => f.id !== id));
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
              opacity: isUploading ? 0.6 : 1,
              pointerEvents: isUploading ? 'none' : 'auto'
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
                {isUploading ? t('admin.files.uploading') : t('admin.files.dragDrop')}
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
                disabled={isUploading}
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