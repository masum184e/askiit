"use client";
import { useState, useRef, useEffect } from "react";
import ReactMarkdown from "react-markdown";
import remarkGfm from "remark-gfm";
import styles from "./markdown.module.css";

const STORAGE_KEY = "chatHistory";
const THREAD_ID = "thread_id";
const EXPIRY_KEY = "chatExpiry";
const EXPIRY_TIME = 24 * 60 * 60 * 1000; // 24 hours in ms

const clearStorage = () => {
  localStorage.removeItem(STORAGE_KEY);
  localStorage.removeItem(THREAD_ID);
  localStorage.removeItem(EXPIRY_KEY);
};

const iconClass = "w-4 h-4";

// Class names are written in full so Tailwind can detect them.
const suggestions = [
  {
    title: "Find Question Papers",
    subtitle: "Show me Data Structures papers from 2022-2023",
    box: "bg-blue-100 group-hover:bg-blue-200 text-blue-600",
    path: "M9.663 17h4.673M12 3v1m6.364 1.636l-.707.707M21 12h-1M4 12H3m3.343-5.657l-.707-.707m2.828 9.9a5 5 0 117.072 0l-.548.547A3.374 3.374 0 0014 18.469V19a2 2 0 11-4 0v-.531c0-.895-.356-1.754-.988-2.386l-.548-.547z",
  },
  {
    title: "Browse Student Projects",
    subtitle: "Find web development projects by Batch 2022",
    box: "bg-green-100 group-hover:bg-green-200 text-green-600",
    path: "M10 20l4-16m4 4l4 4-4 4M6 16l-4-4 4-4",
  },
  {
    title: "Connect with Students",
    subtitle: "Help me find alumni working in software companies",
    box: "bg-purple-100 group-hover:bg-purple-200 text-purple-600",
    path: "M17 20h5v-2a4 4 0 00-3-3.87M9 20H4v-2a4 4 0 013-3.87M16 7a4 4 0 11-8 0 4 4 0 018 0zm6 13v-2a4 4 0 00-3-3.87M4 20v-2a4 4 0 013-3.87",
  },
  {
    title: "Get Academic Help",
    subtitle: "Explain database normalization with examples",
    box: "bg-orange-100 group-hover:bg-orange-200 text-orange-600",
    path: "M12 6.253v13m0-13C10.832 5.477 9.246 5 7.5 5S4.168 5.477 3 6.253v13C4.168 18.477 5.754 18 7.5 18s3.332.477 4.5 1.253m0-13C13.168 5.477 14.754 5 16.5 5c1.746 0 3.332.477 4.5 1.253v13C19.832 18.477 18.246 18 16.5 18c-1.746 0-3.332.477-4.5 1.253",
  },
];

const Page = () => {
  const endOfMessagesRef = useRef<HTMLDivElement | null>(null);
  const [loading, setLoading] = useState(false);
  const [input, setInput] = useState("");
  const [chat, setChat] = useState<{ role: "user" | "ai"; content: string }[]>(
    [],
  );

  /** Ctrl/Cmd + Shift + Backspace clears the chat */
  useEffect(() => {
    const handleShortcut = (e: KeyboardEvent) => {
      if ((e.ctrlKey || e.metaKey) && e.shiftKey && e.key === "Backspace") {
        e.preventDefault();
        if (loading) return;
        setChat([]);
        setInput("");
        clearStorage();
      }
    };

    window.addEventListener("keydown", handleShortcut);
    return () => window.removeEventListener("keydown", handleShortcut);
  }, [loading]);

  /** Load chat from localStorage if still valid */
  useEffect(() => {
    const expiry = localStorage.getItem(EXPIRY_KEY);
    if (expiry && Date.now() - parseInt(expiry) > EXPIRY_TIME) {
      clearStorage();
      return;
    }

    const storedChat = localStorage.getItem(STORAGE_KEY);
    if (storedChat) setChat(JSON.parse(storedChat));
  }, []);

  /** Save chat to localStorage whenever it changes */
  useEffect(() => {
    if (chat.length > 0) {
      localStorage.setItem(STORAGE_KEY, JSON.stringify(chat));
      if (!localStorage.getItem(EXPIRY_KEY)) {
        localStorage.setItem(EXPIRY_KEY, Date.now().toString());
      }
    }
  }, [chat]);

  useEffect(() => {
    endOfMessagesRef.current?.scrollIntoView({
      behavior: loading ? "auto" : "smooth",
      block: "end",
    });
  }, [chat, loading]);

  const handleSend = async (message?: string) => {
    const contentToSend = message ?? input;
    if (!contentToSend.trim() || loading) return;

    setChat((prev) => [...prev, { role: "user", content: contentToSend }]);
    setInput("");
    setLoading(true);

    try {
      let thread_id = localStorage.getItem(THREAD_ID);
      if (!thread_id) {
        thread_id = crypto.randomUUID();
        localStorage.setItem(THREAD_ID, thread_id);
      }

      const res = await fetch(`${process.env.NEXT_PUBLIC_API_URL}/chat`, {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ input: contentToSend, thread_id }),
      });

      if (!res.ok) throw new Error(`Request failed with status ${res.status}`);
      const data = await res.json();
      const aiResponse = data.response ?? "No answer received";

      setChat((prev) => [...prev, { role: "ai", content: aiResponse }]);
    } catch (error) {
      console.error(error);
      setChat((prev) => [
        ...prev,
        {
          role: "ai",
          content: "I'm currently unavailable. Please try again later.",
        },
      ]);
    } finally {
      setLoading(false);
    }
  };

  const handleKeyDown = (e: React.KeyboardEvent<HTMLTextAreaElement>) => {
    if (e.key === "Enter" && !e.shiftKey) {
      e.preventDefault();
      handleSend();
    }
  };

  return (
    <>
      <div
        className={`min-h-dvh bg-gradient-to-b from-slate-50 to-slate-100 px-3 sm:px-4 ${
          chat.length === 0 ? "flex flex-col items-center justify-center" : ""
        }`}
      >
        <div className="max-w-4xl w-full min-w-0 mx-auto">
          {chat.length === 0 && (
            <div className="pt-20 pb-36 md:-mt-20 md:py-0 space-y-6 md:space-y-8 text-center">
              <div className="space-y-3 md:space-y-4">
                <h1 className="text-2xl sm:text-3xl md:text-4xl font-bold text-gray-700">
                  How can I help you today?
                </h1>
                <p className="text-base md:text-lg text-gray-600">
                  Ask me anything, and I{"'"}ll do my best to help you learn and
                  solve problems.
                </p>
              </div>
              <div className="grid grid-cols-1 sm:grid-cols-2 gap-3 md:gap-4 max-w-3xl mx-auto">
                {suggestions.map((item) => (
                  <button
                    key={item.title}
                    type="button"
                    className="example-prompt p-3 md:p-4 text-left border border-gray-200 rounded-xl hover:border-gray-300 hover:bg-gray-50 transition-all duration-200 group"
                    onClick={() => handleSend(item.subtitle)}
                  >
                    <div className="flex items-start space-x-3">
                      <div
                        className={`w-8 h-8 shrink-0 rounded-lg flex items-center justify-center transition-colors duration-200 ${item.box}`}
                      >
                        <svg
                          className={iconClass}
                          fill="none"
                          stroke="currentColor"
                          viewBox="0 0 24 24"
                        >
                          <path
                            strokeLinecap="round"
                            strokeLinejoin="round"
                            strokeWidth="2"
                            d={item.path}
                          />
                        </svg>
                      </div>
                      <div className="min-w-0">
                        <h3 className="font-medium text-gray-700">
                          {item.title}
                        </h3>
                        <p className="text-sm text-gray-600 mt-1">
                          {item.subtitle}
                        </p>
                      </div>
                    </div>
                  </button>
                ))}
              </div>
            </div>
          )}

          {chat.length !== 0 && (
            <div className="pt-16 md:pt-24 pb-36 sm:px-4 h-dvh overflow-y-auto space-y-4 scrollable-hidden">
              {chat.map((msg, i) => (
                <article
                  key={i}
                  className={`${styles.markdown} break-words whitespace-normal min-w-0 px-3 sm:px-4 py-3 rounded-2xl shadow max-w-[95%] sm:max-w-[85%] w-fit text-sm leading-relaxed [&_pre]:overflow-x-auto [&_table]:block [&_table]:overflow-x-auto [&_img]:max-w-full ${
                    msg.role === "user"
                      ? "bg-indigo-100 ml-auto"
                      : "bg-gray-100 mr-auto"
                  }`}
                >
                  <ReactMarkdown remarkPlugins={[remarkGfm]}>
                    {msg.content}
                  </ReactMarkdown>
                </article>
              ))}
              {loading && (
                <div className="flex items-center space-x-2 mt-2 ml-2">
                  <div className="w-2.5 h-2.5 bg-gray-400 rounded-full animate-bounce" />
                  <div className="w-2.5 h-2.5 bg-gray-400 rounded-full animate-bounce [animation-delay:150ms]" />
                  <div className="w-2.5 h-2.5 bg-gray-400 rounded-full animate-bounce [animation-delay:300ms]" />
                </div>
              )}
              <div ref={endOfMessagesRef} />
            </div>
          )}
        </div>
      </div>

      {/* Input area: full width on mobile, offset by the sidebar from md up */}
      <div className="fixed bottom-0 left-0 md:left-64 right-0 border-t border-gray-300 bg-slate-100/90 backdrop-blur-sm pb-[env(safe-area-inset-bottom)]">
        <div className="max-w-4xl mx-auto px-3 sm:px-4 py-3 md:py-4">
          <div className="relative">
            <textarea
              placeholder="Message AI Assistant..."
              value={input}
              onChange={(e) => setInput(e.target.value)}
              onKeyDown={handleKeyDown}
              className="block w-full resize-none border border-gray-300 rounded-xl px-4 py-3 pr-14 text-base md:text-sm focus:ring-2 focus:ring-blue-500 focus:border-blue-500 outline-none transition-all duration-200 max-h-32"
              rows={1}
            />
            <button
              type="button"
              aria-label="Send message"
              onClick={() => handleSend()}
              disabled={loading || !input.trim()}
              className="absolute right-2 top-1/2 -translate-y-1/2 p-2 bg-gray-100 hover:bg-gray-200 disabled:bg-gray-50 disabled:text-gray-400 text-gray-600 rounded-lg transition-all duration-200 rotate-90"
            >
              <svg
                className="w-4 h-4"
                fill="none"
                stroke="currentColor"
                viewBox="0 0 24 24"
              >
                <path
                  strokeLinecap="round"
                  strokeLinejoin="round"
                  strokeWidth="2"
                  d="M12 19l9 2-9-18-9 18 9-2zm0 0v-8"
                />
              </svg>
            </button>
          </div>
          <p className="text-xs text-gray-500 mt-2 text-center">
            AI can make mistakes. Consider checking important information.
          </p>
        </div>
      </div>
    </>
  );
};

export default Page;