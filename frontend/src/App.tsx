import { useState, useRef, useEffect } from 'react';
import { Send, Upload, FileText, Settings, Bot, User, Loader2, Sparkles } from 'lucide-react';
import { motion, AnimatePresence } from 'framer-motion';
import { cn } from './lib/utils';

// Types
interface Message {
  role: 'user' | 'assistant';
  content: string;
}

function App() {
  const [messages, setMessages] = useState<Message[]>([]);
  const [input, setInput] = useState('');
  const [systemPrompt, setSystemPrompt] = useState('');
  const [isLoading, setIsLoading] = useState(false);
  const [isUploading, setIsUploading] = useState(false);
  const [uploadStatus, setUploadStatus] = useState<'idle' | 'success' | 'error'>('idle');
  const [fileName, setFileName] = useState('');

  const messagesEndRef = useRef<HTMLDivElement>(null);
  const fileInputRef = useRef<HTMLInputElement>(null);

  const scrollToBottom = () => {
    messagesEndRef.current?.scrollIntoView({ behavior: 'smooth' });
  };

  useEffect(() => {
    scrollToBottom();
  }, [messages]);

  const handleFileUpload = async (e: React.ChangeEvent<HTMLInputElement>) => {
    const file = e.target.files?.[0];
    if (!file) return;

    setIsUploading(true);
    setUploadStatus('idle');

    const formData = new FormData();
    formData.append('file', file);

    try {
      const response = await fetch('http://localhost:8000/upload', {
        method: 'POST',
        body: formData,
      });

      if (!response.ok) throw new Error('Upload failed');

      const data = await response.json();
      setFileName(file.name);
      setUploadStatus('success');
      // Add a system welcome message
      setMessages(prev => [...prev, { role: 'assistant', content: `Using **${file.name}** as context. Ask me anything!` }]);
    } catch (error) {
      console.error(error);
      setUploadStatus('error');
    } finally {
      setIsUploading(false);
    }
  };

  const handleSendMessage = async () => {
    if (!input.trim() || isLoading) return;

    const userMessage = input.trim();
    setInput('');
    setMessages(prev => [...prev, { role: 'user', content: userMessage }]);
    setIsLoading(true);

    try {
      const response = await fetch('http://localhost:8000/chat', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({
          message: userMessage,
          history: messages, // Send history if needed, but for now we rely on stateless or session
          system_prompt: systemPrompt
        }),
      });

      if (!response.ok) throw new Error('Chat failed');

      const data = await response.json();
      setMessages(prev => [...prev, { role: 'assistant', content: data.content }]);
    } catch (error) {
      console.error(error);
      setMessages(prev => [...prev, { role: 'assistant', content: "Sorry, I encountered an error. Please try again." }]);
    } finally {
      setIsLoading(false);
    }
  };

  const handleKeyDown = (e: React.KeyboardEvent) => {
    if (e.key === 'Enter' && !e.shiftKey) {
      e.preventDefault();
      handleSendMessage();
    }
  };

  return (
    <div className="flex h-screen bg-background text-gray-100 font-sans overflow-hidden">
      {/* Sidebar - Configuration */}
      <div className="w-80 bg-surface border-r border-secondary/20 p-6 flex flex-col gap-8 hidden md:flex">
        <div className="flex items-center gap-3 text-accent mb-4">
          <Sparkles className="w-6 h-6" />
          <h1 className="text-xl font-bold bg-clip-text text-transparent bg-gradient-to-r from-accent to-blue-500">
            Gemini RAG
          </h1>
        </div>

        {/* Upload Section */}
        <div className="space-y-4">
          <h2 className="text-sm uppercase tracking-wider text-secondary font-semibold flex items-center gap-2">
            <Upload className="w-4 h-4" /> Document Context
          </h2>

          <div
            onClick={() => fileInputRef.current?.click()}
            className={cn(
              "border-2 border-dashed border-secondary/40 rounded-xl p-6 text-center cursor-pointer transition-all hover:border-accent hover:bg-accent/5",
              isUploading && "opacity-50 cursor-wait",
              uploadStatus === 'success' && "border-green-500/50 bg-green-500/5"
            )}
          >
            <input
              type="file"
              accept=".pdf"
              className="hidden"
              ref={fileInputRef}
              onChange={handleFileUpload}
              title="Upload PDF document"
            />

            {uploadStatus === 'success' ? (
              <div className="flex flex-col items-center gap-2 text-green-400">
                <FileText className="w-8 h-8" />
                <span className="text-sm font-medium truncate max-w-full">{fileName}</span>
              </div>
            ) : isUploading ? (
              <div className="flex flex-col items-center gap-2 text-accent">
                <Loader2 className="w-8 h-8 animate-spin" />
                <span className="text-sm">Processing PDF...</span>
              </div>
            ) : (
              <div className="flex flex-col items-center gap-2 text-secondary hover:text-white transition-colors">
                <Upload className="w-8 h-8" />
                <span className="text-sm">Click to Upload PDF</span>
              </div>
            )}
          </div>
        </div>

        {/* System Prompt Section */}
        <div className="space-y-4 flex-1 flex flex-col">
          <h2 className="text-sm uppercase tracking-wider text-secondary font-semibold flex items-center gap-2">
            <Settings className="w-4 h-4" /> System Prompt
          </h2>
          <textarea
            className="w-full bg-background/50 border border-secondary/30 rounded-lg p-3 text-sm text-gray-300 focus:outline-none focus:border-accent focus:ring-1 focus:ring-accent resize-none flex-1"
            placeholder="E.g., You are a strict tutor. Only answer based on the document."
            value={systemPrompt}
            onChange={(e) => setSystemPrompt(e.target.value)}
          />
        </div>
      </div>

      {/* Main Chat Area */}
      <div className="flex-1 flex flex-col relative bg-gradient-to-br from-background to-surface/50">

        {/* Header Mobile */}
        <div className="md:hidden p-4 border-b border-secondary/20 flex items-center justify-between bg-surface">
          <h1 className="font-bold text-lg">Gemini RAG</h1>
          {/* Mobile config button could go here */}
        </div>

        {/* Messages List */}
        <div className="flex-1 overflow-y-auto p-4 md:p-8 space-y-6">
          {messages.length === 0 && (
            <div className="h-full flex flex-col items-center justify-center text-secondary opacity-50 select-none">
              <Bot className="w-16 h-16 mb-4" />
              <p className="text-lg">Upload a document to get started</p>
            </div>
          )}

          <AnimatePresence>
            {messages.map((msg, idx) => (
              <motion.div
                key={idx}
                initial={{ opacity: 0, y: 10 }}
                animate={{ opacity: 1, y: 0 }}
                exit={{ opacity: 0 }}
                className={cn(
                  "flex gap-4 max-w-3xl mx-auto",
                  msg.role === 'user' ? "justify-end" : "justify-start"
                )}
              >
                <div className={cn(
                  "flex gap-3 max-w-[80%]",
                  msg.role === 'user' ? "flex-row-reverse" : "flex-row"
                )}>
                  <div className={cn(
                    "w-8 h-8 rounded-full flex items-center justify-center shrink-0",
                    msg.role === 'user' ? "bg-accent text-white" : "bg-primary/20 text-primary"
                  )}>
                    {msg.role === 'user' ? <User className="w-5 h-5" /> : <Bot className="w-5 h-5" />}
                  </div>

                  <div className={cn(
                    "p-4 rounded-2xl text-sm leading-relaxed whitespace-pre-wrap shadow-lg",
                    msg.role === 'user'
                      ? "bg-accent text-white rounded-tr-sm"
                      : "bg-surface border border-secondary/20 text-gray-200 rounded-tl-sm"
                  )}>
                    {msg.content}
                  </div>
                </div>
              </motion.div>
            ))}
          </AnimatePresence>

          {isLoading && (
            <motion.div
              initial={{ opacity: 0 }}
              animate={{ opacity: 1 }}
              className="flex gap-4 max-w-3xl mx-auto items-center"
            >
              <div className="w-8 h-8 rounded-full bg-primary/20 text-primary flex items-center justify-center">
                <Bot className="w-5 h-5" />
              </div>
              <div className="flex gap-1">
                <span className="w-2 h-2 rounded-full bg-secondary animate-bounce" style={{ animationDelay: '0ms' }}></span>
                <span className="w-2 h-2 rounded-full bg-secondary animate-bounce" style={{ animationDelay: '150ms' }}></span>
                <span className="w-2 h-2 rounded-full bg-secondary animate-bounce" style={{ animationDelay: '300ms' }}></span>
              </div>
            </motion.div>
          )}

          <div ref={messagesEndRef} />
        </div>

        {/* Input Area */}
        <div className="p-4 md:p-6 bg-surface/80 backdrop-blur-md border-t border-secondary/20">
          <div className="max-w-3xl mx-auto relative flex items-center gap-2 bg-background/50 border border-secondary/40 rounded-full px-2 py-2 focus-within:ring-2 focus-within:ring-accent/50 focus-within:border-accent transition-all shadow-xl">
            <input
              type="text"
              value={input}
              onChange={(e) => setInput(e.target.value)}
              onKeyDown={handleKeyDown}
              placeholder="Ask something about your document..."
              disabled={isLoading}
              className="flex-1 bg-transparent border-none focus:ring-0 text-white px-4 py-2 placeholder-secondary/50"
            />
            <button
              type="button"
              onClick={handleSendMessage}
              disabled={isLoading || !input.trim()}
              className="p-2 bg-accent hover:bg-accent/80 disabled:opacity-50 disabled:cursor-not-allowed rounded-full text-white transition-colors"
              title="Send message"
            >
              <Send className="w-5 h-5" />
            </button>
          </div>
          <p className="text-center text-xs text-secondary mt-3">
            Gemini may display inaccurate info, including about people, so double-check its responses.
          </p>
        </div>
      </div>
    </div>
  );
}

export default App;
