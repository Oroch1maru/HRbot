export interface User {
  user_id: string;
  email: string;
  name: string;
  roles: string[];
}

export interface Message {
  id: string;
  sender: 'user' | 'bot';
  text: string;
  timestamp: Date;
}

export interface KnowledgeFile {
  id: string;
  name: string;
  size: string;
  uploadedAt: string;
  status: 'uploaded' | 'processing' | 'ready';
}
