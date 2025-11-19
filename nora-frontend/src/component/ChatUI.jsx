import { useState, useRef, useEffect } from "react";
import {
  Send,
  Bot,
  User,
  Sparkles,
  Menu,
  CornerDownLeft,
  Zap,
  BookOpen,
  Calendar,
  DollarSign,
  Phone,
  Library,
  GraduationCap,
  MessageSquare,
} from "lucide-react";
import { Button } from "../components/ui/button";
import { Avatar, AvatarFallback } from "../components/ui/avatar";
import { Sheet, SheetContent, SheetTrigger } from "../components/ui/sheet";
import { ScrollArea } from "../components/ui/scroll-area";
import { Card, CardContent } from "../components/ui/card";
import { Badge } from "../components/ui/badge";
import {
  Tooltip,
  TooltipContent,
  TooltipProvider,
  TooltipTrigger,
} from "../components/ui/tooltip";
import { sendMessage, getQuickQuestions } from "../services/chatService";

export default function ChatUI() {
  const [messages, setMessages] = useState([
    {
      id: 1,
      text: "Hi! I'm NORA, your University Assistant. I can help you with admissions, courses, fees, events, and more. What would you like to know?",
      sender: "bot",
      timestamp: new Date(),
    },
  ]);
  const [input, setInput] = useState("");
  const [isTyping, setIsTyping] = useState(false);
  const [sidebarOpen, setSidebarOpen] = useState(false);
  const [sessionId, setSessionId] = useState(null);
  const [quickQuestions, setQuickQuestions] = useState([]);
  const messagesEndRef = useRef(null);
  const inputRef = useRef(null);
  const messagesContainerRef = useRef(null);

  const scrollToBottom = () => {
    if (messagesContainerRef.current) {
      messagesContainerRef.current.scrollTop = messagesContainerRef.current.scrollHeight;
    }
  };

  useEffect(() => {
    const timer = setTimeout(() => {
    scrollToBottom();
    }, 100);
    return () => clearTimeout(timer);
  }, [messages, isTyping]);

  useEffect(() => {
    const fetchQuick = async () => {
      try {
        const questions = await getQuickQuestions();
        setQuickQuestions(
          questions.map((q) => ({
            question: q.question,
            icon: getIconForCategory(q.category),
            category: q.category,
          }))
        );
      } catch (error) {
        console.error("Failed to fetch quick questions:", error);
        setQuickQuestions([
          { question: "What are the admission requirements?", category: "admissions", icon: GraduationCap },
          { question: "What courses are available?", category: "academics", icon: BookOpen },
          { question: "What are the tuition fees?", category: "fees", icon: DollarSign },
          { question: "When is the library open?", category: "library", icon: Library },
          { question: "What events are happening?", category: "events", icon: Calendar },
          { question: "How can I contact the university?", category: "contacts", icon: Phone },
        ]);
      }
    };
    fetchQuick();
  }, []);

  const getIconForCategory = (category) => {
    const categoryMap = {
      admissions: GraduationCap,
      academics: BookOpen,
      fees: DollarSign,
      financial: DollarSign,
      library: Library,
      campus: Library,
      events: Calendar,
      contacts: Phone,
      general: Phone,
    };
    return categoryMap[category?.toLowerCase()] || Zap;
  };

  const handleSend = async () => {
    const messageText = input.trim();
    if (!messageText || isTyping) return;

      const userMessage = {
      id: Date.now(),
      text: messageText,
        sender: "user",
        timestamp: new Date(),
      };
    setMessages((prev) => [...prev, userMessage]);
      setInput("");
      setIsTyping(true);

    if (inputRef.current) {
      inputRef.current.style.height = "20px";
    }

      try {
        const response = await sendMessage({
          session_id: sessionId,
        message: messageText,
        user_type: "student",
        });
      setSessionId(response.session_id);
        const botMessage = {
        id: Date.now() + 1,
          text: response.bot_response,
          sender: "bot",
          timestamp: new Date(),
        };
        setMessages((prev) => [...prev, botMessage]);
      } catch (error) {
      console.error("❌ Error sending message:", {
        error: error,
        message: error.message,
        stack: error.stack,
        name: error.name
      });
      
      let errorText = "Sorry, there was an error. Please try again.";
      if (error.message) {
        errorText = error.message;
      } else if (typeof error === 'string') {
        errorText = error;
      }
      
        const errorMessage = {
        id: Date.now() + 1,
        text: errorText,
          sender: "bot",
          timestamp: new Date(),
        };
        setMessages((prev) => [...prev, errorMessage]);
      } finally {
        setIsTyping(false);
      setTimeout(() => inputRef.current?.focus(), 100);
    }
  };

  const handleQuickQuestion = async (question) => {
    if (isTyping) return;
    
    const userMessage = {
      id: Date.now(),
      text: question,
      sender: "user",
      timestamp: new Date(),
    };
    setMessages((prev) => [...prev, userMessage]);
    setIsTyping(true);
    setSidebarOpen(false);

    try {
      const response = await sendMessage({
        session_id: sessionId,
        message: question,
        user_type: "student",
      });
      setSessionId(response.session_id);
      const botMessage = {
        id: Date.now() + 1,
        text: response.bot_response,
        sender: "bot",
        timestamp: new Date(),
      };
      setMessages((prev) => [...prev, botMessage]);
    } catch (error) {
      console.error("❌ Error sending quick question:", {
        error: error,
        message: error.message,
        stack: error.stack,
        question: question
      });
      
      let errorText = "Sorry, there was an error. Please try again.";
      if (error.message) {
        errorText = error.message;
      }
      
      const errorMessage = {
        id: Date.now() + 1,
        text: errorText,
        sender: "bot",
        timestamp: new Date(),
      };
      setMessages((prev) => [...prev, errorMessage]);
    } finally {
      setIsTyping(false);
    }
  };

  const handleKeyPress = (e) => {
    if (e.key === "Enter" && !e.shiftKey) {
      e.preventDefault();
      handleSend();
    }
  };

  return (
    <TooltipProvider>
      <div className="flex h-screen bg-white text-gray-900 antialiased overflow-hidden">
        {/* Mobile Sidebar */}
        <Sheet open={sidebarOpen} onOpenChange={setSidebarOpen}>
          <SheetTrigger asChild>
            <Button
              variant="ghost"
              size="icon"
              className="fixed top-2 left-2 z-50 md:hidden h-8 w-8 rounded-lg bg-white/90 shadow-sm hover:bg-gray-50"
            >
              <Menu className="h-4 w-4" />
            </Button>
          </SheetTrigger>
          <SheetContent side="left" className="w-64 p-0 bg-white">
            <div className="flex flex-col h-full">
              <div className="p-4">
                <div className="flex items-center gap-2 mb-3">
                  <div className="h-8 w-8 rounded-lg bg-gradient-to-br from-blue-500 to-purple-600 flex items-center justify-center">
                    <Sparkles className="h-4 w-4 text-white" />
                  </div>
                  <div>
                    <h2 className="font-semibold text-sm">NORA</h2>
                    <p className="text-[10px] text-gray-500">University Assistant</p>
                  </div>
                </div>
              </div>
              <ScrollArea className="flex-1 px-4 pb-4">
                <div className="space-y-1.5">
                  <h3 className="text-xs font-semibold text-gray-700 mb-1.5 flex items-center gap-1.5">
                    <MessageSquare className="h-3 w-3" />
                    Quick Questions
                  </h3>
                  <div className="space-y-1">
                    {quickQuestions.map((item, idx) => {
                      const Icon = item.icon;
                      return (
                        <Card
                          key={idx}
                          className="cursor-pointer transition-all hover:bg-gray-50 border-0 shadow-sm"
                          onClick={() => handleQuickQuestion(item.question)}
                        >
                          <CardContent className="p-2">
                            <div className="flex items-start gap-1.5">
                              <div className="h-6 w-6 rounded-md bg-blue-50 flex items-center justify-center flex-shrink-0">
                                <Icon className="h-3 w-3 text-blue-600" />
                              </div>
                              <div className="flex-1 min-w-0">
                                <p className="text-[11px] font-medium text-gray-900 leading-tight">
                                  {item.question}
                                </p>
                                <Badge variant="secondary" className="mt-0.5 text-[9px] capitalize bg-gray-100 text-gray-600 px-1 py-0">
                                  {item.category}
                                </Badge>
                              </div>
                            </div>
                          </CardContent>
                        </Card>
                      );
                    })}
                  </div>
                </div>
              </ScrollArea>
            </div>
          </SheetContent>
        </Sheet>

        {/* Desktop Sidebar */}
        <div className="hidden lg:flex lg:w-64 lg:flex-col lg:bg-white">
          <div className="p-4">
            <div className="flex items-center gap-2 mb-3">
              <div className="h-8 w-8 rounded-lg bg-gradient-to-br from-blue-500 to-purple-600 flex items-center justify-center">
                <Sparkles className="h-4 w-4 text-white" />
              </div>
              <div>
                <h2 className="font-semibold text-sm">NORA</h2>
                <p className="text-[10px] text-gray-500">University Assistant</p>
              </div>
            </div>
          </div>
          <ScrollArea className="flex-1 px-4 pb-4">
            <div className="space-y-1.5">
              <h3 className="text-xs font-semibold text-gray-700 mb-1.5 flex items-center gap-1.5">
                <MessageSquare className="h-3 w-3" />
                Quick Questions
              </h3>
              <div className="space-y-1">
          {quickQuestions.map((item, idx) => {
            const Icon = item.icon;
            return (
                    <Card
                key={idx}
                      className="cursor-pointer transition-all hover:bg-gray-50 border-0 shadow-sm"
                onClick={() => handleQuickQuestion(item.question)}
              >
                      <CardContent className="p-2">
                        <div className="flex items-start gap-1.5">
                          <div className="h-6 w-6 rounded-md bg-blue-50 flex items-center justify-center flex-shrink-0">
                            <Icon className="h-3 w-3 text-blue-600" />
                          </div>
                          <div className="flex-1 min-w-0">
                            <p className="text-[11px] font-medium text-gray-900 leading-tight">
                              {item.question}
                            </p>
                            <Badge variant="secondary" className="mt-0.5 text-[9px] capitalize bg-gray-100 text-gray-600 px-1 py-0">
                    {item.category}
                            </Badge>
                  </div>
                </div>
                      </CardContent>
                    </Card>
            );
          })}
        </div>
            </div>
          </ScrollArea>
        </div>

        {/* Main Chat Area */}
        <div className="flex-1 flex flex-col overflow-hidden relative bg-white">
          {/* Header */}
          <div className="px-4 py-2 flex items-center justify-between bg-white">
            <div className="flex items-center gap-2">
              <div className="h-7 w-7 rounded-lg bg-gradient-to-br from-blue-500 to-purple-600 flex items-center justify-center">
                <Bot className="h-3.5 w-3.5 text-white" />
              </div>
              <div>
                <h1 className="font-semibold text-sm">NORA Assistant</h1>
                <div className="flex items-center gap-1.5">
                  <div className="h-1.5 w-1.5 rounded-full bg-green-500"></div>
                  <p className="text-[10px] text-gray-500">
                    {isTyping ? "Typing..." : "Online"}
                  </p>
                </div>
              </div>
            </div>
          </div>

          {/* Messages Container */}
          <div 
            ref={messagesContainerRef}
            className="flex-1 overflow-y-auto px-3 py-3 bg-white"
            style={{ scrollBehavior: 'smooth' }}
          >
            <div className="max-w-3xl mx-auto space-y-3">
              {messages.map((message) => (
                <div
                  key={message.id}
                  className={`flex gap-2.5 items-start ${
                    message.sender === "user" ? "justify-end" : "justify-start"
                  }`}
                >
                  {message.sender === "bot" && (
                    <Avatar className="h-6 w-6 flex-shrink-0">
                      <AvatarFallback className="bg-gradient-to-br from-blue-500 to-purple-600">
                        <Bot className="h-3 w-3 text-white" />
                      </AvatarFallback>
                    </Avatar>
                  )}
                  
                  <div
                    className={`max-w-[80%] ${
                      message.sender === "user" ? "order-2" : ""
                    }`}
                  >
                    <div
                      className={`rounded-2xl px-3 py-2 shadow-sm ${
                        message.sender === "user"
                          ? "bg-blue-500 text-white rounded-br-sm"
                          : "bg-gray-100 text-gray-900 rounded-bl-sm"
                      }`}
                    >
                      <p className="text-xs leading-relaxed whitespace-pre-wrap break-words">
                        {message.text}
                      </p>
                      <p
                        className={`text-[10px] mt-1.5 opacity-70 ${
                          message.sender === "user" ? "text-blue-50" : "text-gray-500"
                        }`}
                      >
                        {message.timestamp.toLocaleTimeString([], {
                          hour: "2-digit",
                          minute: "2-digit",
                        })}
                      </p>
                    </div>
                  </div>

                  {message.sender === "user" && (
                    <Avatar className="h-6 w-6 flex-shrink-0 order-3">
                      <AvatarFallback className="bg-gray-600">
                        <User className="h-3 w-3 text-white" />
                      </AvatarFallback>
                    </Avatar>
                  )}
                </div>
              ))}
              
              {isTyping && (
                <div className="flex gap-2.5 items-start justify-start">
                  <Avatar className="h-6 w-6 flex-shrink-0">
                    <AvatarFallback className="bg-gradient-to-br from-blue-500 to-purple-600">
                      <Bot className="h-3 w-3 text-white" />
                    </AvatarFallback>
                  </Avatar>
                  <div className="bg-gray-100 rounded-2xl rounded-bl-sm px-3 py-2 shadow-sm">
                    <div className="flex gap-1">
                      <div className="h-1.5 w-1.5 bg-gray-400 rounded-full animate-bounce" style={{ animationDelay: "0ms" }}></div>
                      <div className="h-1.5 w-1.5 bg-gray-400 rounded-full animate-bounce" style={{ animationDelay: "150ms" }}></div>
                      <div className="h-1.5 w-1.5 bg-gray-400 rounded-full animate-bounce" style={{ animationDelay: "300ms" }}></div>
                    </div>
                  </div>
                </div>
              )}
              <div ref={messagesEndRef} />
            </div>
          </div>

          {/* Input Area */}
          <div className="p-3 bg-white">
            <div className="max-w-3xl mx-auto">
              <div className="relative flex items-end gap-2 bg-gray-50 rounded-xl p-2 focus-within:ring-2 focus-within:ring-blue-400 transition-all">
                <div className="flex-1 min-w-0">
                  <textarea
                    ref={inputRef}
                    value={input}
                    onChange={(e) => {
                      setInput(e.target.value);
                      e.target.style.height = "auto";
                      e.target.style.height = `${Math.min(e.target.scrollHeight, 100)}px`;
                    }}
                    onKeyDown={handleKeyPress}
                    placeholder="Message NORA..."
                    className="w-full resize-none border-0 focus:ring-0 focus:outline-none bg-transparent text-xs placeholder:text-gray-400 text-gray-900 max-h-24 overflow-y-auto"
                    rows={1}
                    disabled={isTyping}
                    style={{
                      height: "20px",
                      minHeight: "20px",
                    }}
                  />
                </div>
                <Tooltip>
                  <TooltipTrigger asChild>
                    <Button
                      onClick={handleSend}
                      disabled={!input.trim() || isTyping}
                      size="icon"
                      className="h-7 w-7 rounded-lg bg-blue-500 hover:bg-blue-600 disabled:opacity-50 disabled:cursor-not-allowed flex-shrink-0"
                    >
                      <Send className="h-3 w-3" />
                    </Button>
                  </TooltipTrigger>
                  <TooltipContent>
                    <p className="text-xs">Send message</p>
                  </TooltipContent>
                </Tooltip>
              </div>
              <div className="flex items-center justify-center gap-1.5 mt-2 text-[10px] text-gray-400">
                <CornerDownLeft className="h-2.5 w-2.5" />
                <span>Press Enter to send</span>
              </div>
            </div>
          </div>
        </div>
      </div>
    </TooltipProvider>
  );
}
