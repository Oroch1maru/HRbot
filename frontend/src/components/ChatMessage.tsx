import { AlertCircle } from 'lucide-react';
import { motion } from 'motion/react';
import { COLORS } from '../constants';

interface Message {
  id: string;
  type: 'user' | 'bot' | 'error';
  content: string;
  timestamp: Date;
}

interface ChatMessageProps {
  message: Message;
}

export function ChatMessage({ message }: ChatMessageProps) {
  if (message.type === 'error') {
    return (
      <div className="flex justify-center my-4">
        <div 
          className="flex items-center gap-2 px-4 py-3 rounded max-w-2xl border"
          style={{ 
            backgroundColor: '#FFF9F5',
            borderColor: '#FFE4D6',
            color: COLORS.text.secondary
          }}
        >
          <AlertCircle size={16} style={{ color: COLORS.brand }} />
          <span className="text-sm">{message.content}</span>
        </div>
      </div>
    );
  }

  if (message.type === 'user') {
    return (
      <div className="flex justify-end">
        <div 
          className="rounded px-4 py-3 max-w-2xl"
          style={{ 
            backgroundColor: COLORS.input,
            color: COLORS.text.primary,
            wordBreak: 'break-word',
            overflowWrap: 'break-word',
          }}
        >
          <p className="text-[15px] whitespace-pre-wrap">{message.content}</p>
        </div>
      </div>
    );
  }

  // Bot message with typing animation
  return (
    <div className="flex justify-start">
      <motion.div 
        initial={{ opacity: 0, y: 10 }}
        animate={{ opacity: 1, y: 0 }}
        transition={{ duration: 0.3 }}
        className="rounded px-4 py-3 max-w-2xl border"
        style={{ 
          backgroundColor: COLORS.white,
          borderColor: COLORS.border,
          color: COLORS.text.primary,
          wordBreak: 'break-word',
          overflowWrap: 'break-word',
        }}
      >
        <motion.p 
          className="text-[15px] whitespace-pre-wrap"
          initial={{ opacity: 0 }}
          animate={{ opacity: 1 }}
          transition={{ duration: 0.5 }}
        >
          {message.content}
        </motion.p>
      </motion.div>
    </div>
  );
}