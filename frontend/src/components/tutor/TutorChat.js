import React, { useState, useEffect, useRef } from 'react';
import { tutorAPI } from '../../services/api';
import './TutorChat.css';
const TutorChat = () => {
    const [messages, setMessages] = useState([]);
    const [inputMessage, setInputMessage] = useState('');
    const [conversationId, setConversationId] = useState(null);
    const [loading, setLoading] = useState(false);
    const [streaming, setStreaming] = useState(false);
    const [depth, setDepth] = useState('detailed');
    const [topic, setTopic] = useState('');
    
    const messagesEndRef = useRef(null);
    const eventSourceRef = useRef(null);

    const scrollToBottom = () => {
        messagesEndRef.current?.scrollIntoView({ behavior: 'smooth' });
    };

    useEffect(() => {
        scrollToBottom();
    }, [messages]);

    useEffect(() => {
        // Cleanup EventSource on unmount
        return () => {
            if (eventSourceRef.current) {
                eventSourceRef.current.close();
            }
        };
    }, []);

    const handleSend = async () => {
        if (!inputMessage.trim() || streaming) return;

        const userMessage = inputMessage.trim();
        setInputMessage('');

        // Add user message immediately
        setMessages(prev => [...prev, {
            role: 'user',
            content: userMessage,
            timestamp: new Date().toISOString()
        }]);

        setStreaming(true);

        try {
            // Create SSE connection for streaming
            const token = localStorage.getItem('token');
            const url = new URL(`${process.env.REACT_APP_API_URL || 'http://localhost:5001/api/v1'}/tutor/ask`);
            
            const response = await fetch(url, {
                method: 'POST',
                headers: {
                    'Content-Type': 'application/json',
                    'Authorization': `Bearer ${token}`
                },
                body: JSON.stringify({
                    message: userMessage,
                    conversation_id: conversationId,
                    depth: depth,
                    topic: topic || 'General'
                })
            });

            if (!response.ok) {
                throw new Error('Failed to get response');
            }

            const reader = response.body.getReader();
            const decoder = new TextDecoder();
            let assistantMessage = '';
            let tempMessageIndex = null;

            while (true) {
                const { done, value } = await reader.read();
                if (done) break;

                const chunk = decoder.decode(value);
                const lines = chunk.split('\n');

                for (const line of lines) {
                    if (line.startsWith('data: ')) {
                        const data = JSON.parse(line.slice(6));
                        
                        if (data.chunk) {
                            assistantMessage += data.chunk;
                            
                            // Update or add assistant message safely
                            setMessages(prev => {
                                const newMessages = [...prev];
                                const lastIndex = newMessages.length - 1;

                                // If array is empty or the last message is NOT from the assistant, make a new bubble
                                if (lastIndex < 0 || newMessages[lastIndex].role !== 'assistant') {
                                    newMessages.push({
                                        role: 'assistant',
                                        content: assistantMessage,
                                        timestamp: new Date().toISOString()
                                    });
                                } else {
                                    // Otherwise, update the existing bubble's content
                                    newMessages[lastIndex].content = assistantMessage;
                                }
                                
                                return newMessages;
                            });
                        }
                        
                        if (data.done) {
                            setConversationId(data.conversation_id);
                        }
                    }
                }
            }
        } catch (error) {
            console.error('Streaming error:', error);
            setMessages(prev => [...prev, {
                role: 'assistant',
                content: 'Sorry, I encountered an error. Please try again.',
                timestamp: new Date().toISOString(),
                error: true
            }]);
        } finally {
            setStreaming(false);
        }
    };

    const handleKeyPress = (e) => {
        if (e.key === 'Enter' && !e.shiftKey) {
            e.preventDefault();
            handleSend();
        }
    };

    const handleFeedback = async (messageIndex, rating) => {
        if (!conversationId) return;
        
        try {
            await tutorAPI.submitFeedback(conversationId, messageIndex, rating);
            // Update message with feedback
            setMessages(prev => {
                const newMessages = [...prev];
                newMessages[messageIndex].feedback = rating;
                return newMessages;
            });
        } catch (error) {
            console.error('Failed to submit feedback:', error);
        }
    };

    const startNewConversation = () => {
        setMessages([]);
        setConversationId(null);
        setTopic('');
    };

    return (
        <div className="tutor-container">
            <div className="tutor-header">
                <div>
                    <h2>AI Tutor</h2>
                    <p>Ask questions and get personalized explanations</p>
                </div>
                <div className="tutor-controls">
                    <select 
                        value={depth} 
                        onChange={(e) => setDepth(e.target.value)}
                        className="depth-selector"
                    >
                        <option value="simple">Simple</option>
                        <option value="medium">Medium</option>
                        <option value="detailed">Detailed</option>
                    </select>
                    <button onClick={startNewConversation} className="btn-secondary">
                        New Chat
                    </button>
                </div>
            </div>

            {!conversationId && messages.length === 0 && (
                <div className="tutor-empty">
                    <h3>Welcome to AI Tutor!</h3>
                    <p>I can help you understand complex topics, explain concepts, and answer your questions.</p>
                    <input
                        type="text"
                        placeholder="What topic would you like to learn about? (optional)"
                        value={topic}
                        onChange={(e) => setTopic(e.target.value)}
                        className="topic-input"
                    />
                </div>
            )}

            <div className="chat-messages">
                {messages.map((msg, idx) => (
                    <div key={idx} className={`message message-${msg.role}`}>
                        <div className="message-header">
                            <span className="message-sender">
                                {msg.role === 'user' ? 'You' : 'AI Tutor'}
                            </span>
                            <span className="message-time">
                                {new Date(msg.timestamp).toLocaleTimeString()}
                            </span>
                        </div>
                        <div className="message-content">
                            {msg.content}
                        </div>
                        {msg.role === 'assistant' && !msg.error && (
                            <div className="message-feedback">
                                <button 
                                    onClick={() => handleFeedback(idx, 'thumbs_up')}
                                    className={`feedback-btn ${msg.feedback === 'thumbs_up' ? 'active' : ''}`}
                                    title="Helpful"
                                >
                                    👍
                                </button>
                                <button 
                                    onClick={() => handleFeedback(idx, 'thumbs_down')}
                                    className={`feedback-btn ${msg.feedback === 'thumbs_down' ? 'active' : ''}`}
                                    title="Not helpful"
                                >
                                    👎
                                </button>
                            </div>
                        )}
                    </div>
                ))}
                <div ref={messagesEndRef} />
            </div>

            <div className="chat-input-container">
                <textarea
                    value={inputMessage}
                    onChange={(e) => setInputMessage(e.target.value)}
                    onKeyPress={handleKeyPress}
                    placeholder="Ask a question..."
                    disabled={streaming}
                    rows="3"
                    className="chat-input"
                />
                <button 
                    onClick={handleSend}
                    disabled={!inputMessage.trim() || streaming}
                    className="btn-primary send-btn"
                >
                    {streaming ? 'Thinking...' : 'Send'}
                </button>
            </div>
        </div>
    );
};

export default TutorChat;