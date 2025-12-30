// Chatbot JavaScript
let currentSources = [];
let currentSourcesCount = 0;
let conversationHistory = [];
let currentSessionId = null;

function openChatbot() {
    const modal = document.getElementById('chatbot-modal');
    if (modal) {
        modal.showModal();
        // If no session exists, create one automatically
        if (!currentSessionId) {
            createNewChat();
        } else {
            loadChatHistory();
        }
        setTimeout(() => {
            document.getElementById('chatbot-input')?.focus();
        }, 100);
    }
}

async function loadChatHistory() {
    if (!currentSessionId) {
        // No session, show welcome message
        const messagesContainer = document.getElementById('chat-messages');
        if (messagesContainer) {
            messagesContainer.innerHTML = `
                <div class="flex items-start gap-3">
                    <div class="w-8 h-8 rounded-full bg-gradient-to-br from-cyan-500 to-blue-600 flex items-center justify-center flex-shrink-0">
                        <svg class="w-5 h-5 text-white" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                            <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M9.663 17h4.673M12 3v1m6.364 1.636l-.707.707M21 12h-1M4 12H3m3.343-5.657l-.707-.707m2.828 9.9a5 5 0 117.072 0l-.548.547A3.374 3.374 0 0014 18.469V19a2 2 0 11-4 0v-.531c0-.895-.356-1.754-.988-2.386l-.548-.547z"/>
                        </svg>
                    </div>
                    <div class="flex-1 bg-white rounded-2xl rounded-tl-sm px-4 py-3 shadow-sm">
                        <p class="text-gray-700">Hello! I'm your AI assistant. I can help you find information from your notes. What would you like to know?</p>
                    </div>
                </div>
            `;
        }
        return;
    }
    
    try {
        const response = await fetch(`/api/chat/sessions/${currentSessionId}`);
        if (response.ok) {
            const data = await response.json();
            const messages = data.messages || [];
            
            const messagesContainer = document.getElementById('chat-messages');
            if (!messagesContainer) return;
            
            // Clear and add welcome message
            messagesContainer.innerHTML = `
                <div class="flex items-start gap-3">
                    <div class="w-8 h-8 rounded-full bg-gradient-to-br from-cyan-500 to-blue-600 flex items-center justify-center flex-shrink-0">
                        <svg class="w-5 h-5 text-white" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                            <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M9.663 17h4.673M12 3v1m6.364 1.636l-.707.707M21 12h-1M4 12H3m3.343-5.657l-.707-.707m2.828 9.9a5 5 0 117.072 0l-.548.547A3.374 3.374 0 0014 18.469V19a2 2 0 11-4 0v-.531c0-.895-.356-1.754-.988-2.386l-.548-.547z"/>
                        </svg>
                    </div>
                    <div class="flex-1 bg-white rounded-2xl rounded-tl-sm px-4 py-3 shadow-sm">
                        <p class="text-gray-700">Hello! I'm your AI assistant. I can help you find information from your notes. What would you like to know?</p>
                    </div>
                </div>
            `;
            
            conversationHistory = [];
            messages.forEach(msg => {
                if (msg.role === 'user') {
                    addMessageToChat('user', msg.content);
                } else if (msg.role === 'assistant') {
                    addMessageToChat('bot', msg.content);
                    // Store sources if available
                    if (msg.retrieved_notes && msg.retrieved_notes.length > 0) {
                        currentSources = msg.retrieved_notes;
                        currentSourcesCount = msg.retrieved_notes.length;
                    }
                }
                conversationHistory.push({
                    role: msg.role,
                    content: msg.content
                });
            });
            
            // Show sources if available
            if (currentSources.length > 0) {
                showSourcesSection(currentSourcesCount);
            }
            
            setTimeout(() => {
                messagesContainer.scrollTop = messagesContainer.scrollHeight;
            }, 200);
        } else if (response.status === 404) {
            // Session not found, create new one
            currentSessionId = null;
            createNewChat();
        }
    } catch (error) {
        console.error('Error loading chat history:', error);
    }
}

async function createNewChat(event) {
    if (event) {
        event.preventDefault();
        event.stopPropagation();
    }
    
    try {
        const response = await fetch('/api/chat/sessions', {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json',
            },
            credentials: 'same-origin'
        });
        
        if (response.ok) {
            const data = await response.json();
            currentSessionId = data.id;
            conversationHistory = [];
            currentSources = [];
            currentSourcesCount = 0;
            
            const messagesContainer = document.getElementById('chat-messages');
            if (messagesContainer) {
                messagesContainer.innerHTML = `
                    <div class="flex items-start gap-3">
                        <div class="w-8 h-8 rounded-full bg-gradient-to-br from-cyan-500 to-blue-600 flex items-center justify-center flex-shrink-0">
                            <svg class="w-5 h-5 text-white" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                                <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M9.663 17h4.673M12 3v1m6.364 1.636l-.707.707M21 12h-1M4 12H3m3.343-5.657l-.707-.707m2.828 9.9a5 5 0 117.072 0l-.548.547A3.374 3.374 0 0014 18.469V19a2 2 0 11-4 0v-.531c0-.895-.356-1.754-.988-2.386l-.548-.547z"/>
                            </svg>
                        </div>
                        <div class="flex-1 bg-white rounded-2xl rounded-tl-sm px-4 py-3 shadow-sm">
                            <p class="text-gray-700">Hello! I'm your AI assistant. I can help you find information from your notes. What would you like to know?</p>
                        </div>
                    </div>
                `;
                messagesContainer.scrollTop = 0;
            }
            
            // Hide sources section
            const sourcesSection = document.getElementById('sources-section');
            if (sourcesSection) {
                sourcesSection.classList.add('hidden');
            }
            
            const sidebar = document.getElementById('sessions-sidebar');
            if (sidebar && !sidebar.classList.contains('hidden')) {
                loadSessions();
            }
        } else {
            const errorData = await response.json().catch(() => ({}));
            console.error('Error creating new session:', errorData);
            alert('Failed to create new chat session. Please try again.');
        }
    } catch (error) {
        console.error('Error creating new chat:', error);
        alert('Failed to create new chat session. Please try again.');
    }
}

function clearChatHistory() {
    conversationHistory = [];
    currentSources = [];
    currentSourcesCount = 0;
    const messagesContainer = document.getElementById('chat-messages');
    if (messagesContainer) {
        messagesContainer.innerHTML = `
            <div class="flex items-start gap-3">
                <div class="w-8 h-8 rounded-full bg-gradient-to-br from-cyan-500 to-blue-600 flex items-center justify-center flex-shrink-0">
                    <svg class="w-5 h-5 text-white" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                        <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M9.663 17h4.673M12 3v1m6.364 1.636l-.707.707M21 12h-1M4 12H3m3.343-5.657l-.707-.707m2.828 9.9a5 5 0 117.072 0l-.548.547A3.374 3.374 0 0014 18.469V19a2 2 0 11-4 0v-.531c0-.895-.356-1.754-.988-2.386l-.548-.547z"/>
                    </svg>
                </div>
                <div class="flex-1 bg-white rounded-2xl rounded-tl-sm px-4 py-3 shadow-sm">
                    <p class="text-gray-700">Hello! I'm your AI assistant. I can help you find information from your notes. What would you like to know?</p>
                </div>
            </div>
        `;
        messagesContainer.scrollTop = 0;
    }
    
    const sourcesSection = document.getElementById('sources-section');
    if (sourcesSection) {
        sourcesSection.classList.add('hidden');
    }
}

function closeChatbot() {
    const modal = document.getElementById('chatbot-modal');
    if (modal) {
        modal.close();
    }
}

function handleChatInputKeydown(event) {
    if (event.key === 'Enter' && !event.shiftKey) {
        event.preventDefault();
        sendMessage(event);
    }
    autoResizeTextarea(event.target);
}

function autoResizeTextarea(textarea) {
    if (textarea) {
        textarea.style.height = 'auto';
        textarea.style.height = Math.min(textarea.scrollHeight, 120) + 'px';
    }
}

async function sendMessage(event) {
    event.preventDefault();
    
    const input = document.getElementById('chatbot-input');
    const question = input?.value.trim();
    
    if (!question) return;
    
    // Ensure we have a session
    if (!currentSessionId) {
        await createNewChat();
        // Wait a bit for session creation
        await new Promise(resolve => setTimeout(resolve, 100));
    }
    
    input.value = '';
    input.style.height = 'auto';
    
    addMessageToChat('user', question);
    conversationHistory.push({ role: 'user', content: question });
    
    setLoadingState(true);
    
    const sourcesSection = document.getElementById('sources-section');
    if (sourcesSection) {
        sourcesSection.classList.add('hidden');
    }
    currentSources = [];
    currentSourcesCount = 0;
    
    try {
        const response = await fetch(`/api/chat/sessions/${currentSessionId}/messages`, {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json',
            },
            body: JSON.stringify({ 
                message: question
            })
        });
        
        if (!response.ok) {
            const errorData = await response.json().catch(() => ({}));
            throw new Error(errorData.error || `HTTP error! status: ${response.status}`);
        }
        
        const data = await response.json();
        
        // Add assistant response
        const assistantContent = data.assistant_message?.content || "I couldn't find relevant information in your notes.";
        addMessageToChat('bot', assistantContent);
        conversationHistory.push({ role: 'assistant', content: assistantContent });
        
        // Handle retrieved notes/sources
        if (data.assistant_message?.retrieved_notes && data.assistant_message.retrieved_notes.length > 0) {
            currentSources = data.assistant_message.retrieved_notes;
            currentSourcesCount = data.assistant_message.retrieved_notes.length;
            showSourcesSection(currentSourcesCount);
        }
        
        if (conversationHistory.length > 20) {
            conversationHistory = conversationHistory.slice(-20);
        }
        
        const sidebar = document.getElementById('sessions-sidebar');
        if (sidebar && !sidebar.classList.contains('hidden')) {
            loadSessions();
        }
        
    } catch (error) {
        console.error('Error sending message:', error);
        addMessageToChat('bot', `Sorry, I encountered an error: ${error.message}. Please check your configuration and try again.`);
    } finally {
        setLoadingState(false);
    }
}

function addMessageToChat(sender, message) {
    const messagesContainer = document.getElementById('chat-messages');
    if (!messagesContainer) return;
    
    const messageDiv = document.createElement('div');
    
    if (sender === 'user') {
        messageDiv.className = 'flex items-start gap-3 justify-end mb-4';
        messageDiv.innerHTML = `
            <div class="flex items-end gap-2 max-w-[85%]">
                <div class="flex-1 bg-gradient-to-r from-cyan-500 to-blue-600 text-white rounded-2xl rounded-tr-sm px-5 py-4 shadow-lg border-2 border-blue-400">
                    <p class="whitespace-pre-wrap break-words px-2 font-medium">${escapeHtml(message)}</p>
                </div>
                <div class="w-10 h-10 rounded-full bg-gradient-to-br from-blue-500 to-cyan-500 flex items-center justify-center flex-shrink-0 shadow-md">
                    <svg class="w-6 h-6 text-white" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                        <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M16 7a4 4 0 11-8 0 4 4 0 018 0zM12 14a7 7 0 00-7 7h14a7 7 0 00-7-7z"/>
                    </svg>
                </div>
            </div>
        `;
    } else {
        messageDiv.className = 'flex items-start gap-3 mb-4';
        messageDiv.innerHTML = `
            <div class="w-10 h-10 rounded-full bg-gradient-to-br from-cyan-500 to-blue-600 flex items-center justify-center flex-shrink-0 shadow-md">
                <svg class="w-6 h-6 text-white" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                    <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M9.663 17h4.673M12 3v1m6.364 1.636l-.707.707M21 12h-1M4 12H3m3.343-5.657l-.707-.707m2.828 9.9a5 5 0 117.072 0l-.548.547A3.374 3.374 0 0014 18.469V19a2 2 0 11-4 0v-.531c0-.895-.356-1.754-.988-2.386l-.548-.547z"/>
                </svg>
            </div>
            <div class="flex-1 bg-white rounded-2xl rounded-tl-sm px-5 py-4 shadow-md max-w-[85%] border border-gray-200">
                <div class="text-gray-800 break-words px-2 leading-relaxed markdown-content">${markdownToHtml(message)}</div>
            </div>
        `;
    }
    
    messagesContainer.appendChild(messageDiv);
    
    setTimeout(() => {
        messagesContainer.scrollTop = messagesContainer.scrollHeight;
    }, 100);
}

function setLoadingState(isLoading) {
    const sendButton = document.getElementById('send-button');
    const sendText = document.getElementById('send-text');
    const sendIcon = document.getElementById('send-icon');
    const loadingSpinner = document.getElementById('loading-spinner');
    const input = document.getElementById('chatbot-input');
    
    if (isLoading) {
        sendButton.disabled = true;
        sendText.textContent = 'Sending...';
        sendIcon.classList.add('hidden');
        loadingSpinner.classList.remove('hidden');
        input.disabled = true;
    } else {
        sendButton.disabled = false;
        sendText.textContent = 'Send';
        sendIcon.classList.remove('hidden');
        loadingSpinner.classList.add('hidden');
        input.disabled = false;
        input.focus();
    }
}

function showSourcesSection(count) {
    const sourcesSection = document.getElementById('sources-section');
    const sourcesCount = document.getElementById('sources-count');
    
    if (sourcesSection && sourcesCount) {
        sourcesCount.textContent = count;
        sourcesSection.classList.remove('hidden');
    }
}

function toggleSessionsPanel() {
    const sidebar = document.getElementById('sessions-sidebar');
    const toggleText = document.getElementById('sessions-toggle-text');
    
    if (sidebar) {
        const isHidden = sidebar.classList.contains('hidden');
        sidebar.classList.toggle('hidden');
        
        if (toggleText) {
            toggleText.textContent = isHidden ? 'Hide Sessions' : 'View Sessions';
        }
        
        if (isHidden) {
            loadSessions();
        }
    }
}

async function loadSessions() {
    try {
        const response = await fetch('/api/chat/sessions');
        if (response.ok) {
            const sessions = await response.json();
            const sessionsList = document.getElementById('sessions-list');
            
            if (!sessionsList) return;
            
            if (sessions.length === 0) {
                sessionsList.innerHTML = '<div class="text-sm text-gray-500 text-center py-4">No chat sessions yet</div>';
                return;
            }
            
            sessionsList.innerHTML = sessions.map(session => {
                const date = new Date(session.created_at);
                const dateStr = date.toLocaleDateString();
                const timeStr = date.toLocaleTimeString([], { hour: '2-digit', minute: '2-digit' });
                const isActive = session.id === currentSessionId;
                
                return `
                    <div class="bg-white rounded-lg p-3 border ${isActive ? 'border-cyan-500 shadow-md' : 'border-gray-200'} cursor-pointer hover:shadow-md transition-all mb-2" 
                         onclick="loadSession(${session.id})">
                        <div class="flex items-center justify-between">
                            <div class="flex-1">
                                <div class="text-sm font-medium text-gray-800">Session ${session.id}</div>
                                <div class="text-xs text-gray-500 mt-1">${dateStr} at ${timeStr}</div>
                            </div>
                            <div class="flex items-center gap-2">
                                ${isActive ? '<div class="w-2 h-2 bg-cyan-500 rounded-full"></div>' : ''}
                                <button onclick="event.stopPropagation(); deleteSession(${session.id})" 
                                        class="p-1 hover:bg-red-100 rounded text-red-600 transition-colors" 
                                        title="Delete session">
                                    <svg class="w-4 h-4" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                                        <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M19 7l-.867 12.142A2 2 0 0116.138 21H7.862a2 2 0 01-1.995-1.858L5 7m5 4v6m4-6v6m1-10V4a1 1 0 00-1-1h-4a1 1 0 00-1 1v3M4 7h16"/>
                                    </svg>
                                </button>
                            </div>
                        </div>
                    </div>
                `;
            }).join('');
        }
    } catch (error) {
        console.error('Error loading sessions:', error);
        const sessionsList = document.getElementById('sessions-list');
        if (sessionsList) {
            sessionsList.innerHTML = '<div class="text-sm text-red-500 text-center py-4">Error loading sessions</div>';
        }
    }
}

async function loadSession(sessionId) {
    currentSessionId = sessionId;
    await loadChatHistory();
    const sidebar = document.getElementById('sessions-sidebar');
    if (sidebar && !sidebar.classList.contains('hidden')) {
        loadSessions();
    }
}

async function deleteSession(sessionId) {
    if (!confirm('Are you sure you want to delete this session? All messages will be lost.')) {
        return;
    }
    
    try {
        const response = await fetch(`/api/chat/sessions/${sessionId}`, {
            method: 'DELETE',
            credentials: 'same-origin'
        });
        
        if (response.ok || response.status === 204) {
            // If deleted session was current, create new one
            if (sessionId === currentSessionId) {
                currentSessionId = null;
                await createNewChat();
            }
            // Reload sessions list
            loadSessions();
        } else {
            const errorData = await response.json().catch(() => ({}));
            alert(errorData.error || 'Failed to delete session');
        }
    } catch (error) {
        console.error('Error deleting session:', error);
        alert('Failed to delete session. Please try again.');
    }
}

function viewSources() {
    if (currentSources.length === 0) return;
    
    // Extract note IDs from retrieved_notes
    const noteIds = currentSources
        .map(source => source.note_id || source.id)
        .filter(id => id)
        .join(',');
    
    if (!noteIds) {
        alert('No source notes available');
        return;
    }
    
    const url = `/api/chatbot/sources?note_ids=${noteIds}`;
    window.open(url, 'sources-popup', 'width=1200,height=800,scrollbars=yes,resizable=yes');
}

function escapeHtml(text) {
    const div = document.createElement('div');
    div.textContent = text;
    return div.innerHTML;
}

function markdownToHtml(markdown) {
    if (!markdown) return '';
    
    let html = markdown;
    
    // Process code blocks first (before escaping)
    const codeBlocks = [];
    html = html.replace(/```([\s\S]*?)```/g, (match, code) => {
        const id = `CODEBLOCK_${codeBlocks.length}`;
        codeBlocks.push({ id, code: escapeHtml(code) });
        return id;
    });
    
    // Process inline code (before escaping)
    const inlineCodes = [];
    html = html.replace(/`([^`\n]+)`/g, (match, code) => {
        const id = `INLINECODE_${inlineCodes.length}`;
        inlineCodes.push({ id, code: escapeHtml(code) });
        return id;
    });
    
    // Escape HTML to prevent XSS
    html = escapeHtml(html);
    
    // Restore code blocks
    codeBlocks.forEach(({ id, code }) => {
        html = html.replace(id, `<pre class="bg-gray-100 p-3 rounded my-2 overflow-x-auto border border-gray-300"><code class="text-sm">${code}</code></pre>`);
    });
    
    // Restore inline code
    inlineCodes.forEach(({ id, code }) => {
        html = html.replace(id, `<code class="bg-gray-100 px-1.5 py-0.5 rounded text-sm font-mono border border-gray-300">${code}</code>`);
    });
    
    // Headers
    html = html.replace(/^### (.*?)$/gim, '<h3 class="text-lg font-bold mt-4 mb-2 text-gray-900">$1</h3>');
    html = html.replace(/^## (.*?)$/gim, '<h2 class="text-xl font-bold mt-4 mb-2 text-gray-900">$1</h2>');
    html = html.replace(/^# (.*?)$/gim, '<h1 class="text-2xl font-bold mt-4 mb-2 text-gray-900">$1</h1>');
    
    // Bold **text** (must be before italic)
    html = html.replace(/\*\*([^*]+)\*\*/g, '<strong class="font-bold">$1</strong>');
    html = html.replace(/__(.+?)__/g, '<strong class="font-bold">$1</strong>');
    
    // Italic *text*
    html = html.replace(/([^*]|^)\*([^*\n]+?)\*([^*]|$)/g, '$1<em class="italic">$2</em>$3');
    html = html.replace(/([^_]|^)_([^_\n]+?)_([^_]|$)/g, '$1<em class="italic">$2</em>$3');
    
    // Links [text](url)
    html = html.replace(/\[([^\]]+)\]\(([^)]+)\)/g, '<a href="$2" class="text-cyan-600 hover:text-cyan-700 underline" target="_blank" rel="noopener noreferrer">$1</a>');
    
    // Process lists line by line
    const lines = html.split('\n');
    const processedLines = [];
    let inList = false;
    let listType = null;
    let listItems = [];
    
    for (let i = 0; i < lines.length; i++) {
        const line = lines[i];
        
        // Unordered list item
        const ulMatch = line.match(/^[\*\-\+]\s+(.+)$/);
        if (ulMatch) {
            if (!inList || listType !== 'ul') {
                if (inList && listItems.length > 0) {
                    processedLines.push(`<${listType} class="list-disc ml-6 my-2 space-y-1">${listItems.join('')}</${listType}>`);
                    listItems = [];
                }
                inList = true;
                listType = 'ul';
            }
            let itemContent = ulMatch[1];
            itemContent = itemContent.replace(/\*\*([^*]+)\*\*/g, '<strong class="font-bold">$1</strong>');
            itemContent = itemContent.replace(/__(.+?)__/g, '<strong class="font-bold">$1</strong>');
            itemContent = itemContent.replace(/([^*]|^)\*([^*\n]+?)\*([^*]|$)/g, '$1<em class="italic">$2</em>$3');
            listItems.push(`<li class="ml-2">${itemContent}</li>`);
            continue;
        }
        
        // Ordered list item
        const olMatch = line.match(/^\d+\.\s+(.+)$/);
        if (olMatch) {
            if (!inList || listType !== 'ol') {
                if (inList && listItems.length > 0) {
                    processedLines.push(`<${listType} class="list-disc ml-6 my-2 space-y-1">${listItems.join('')}</${listType}>`);
                    listItems = [];
                }
                inList = true;
                listType = 'ol';
            }
            let itemContent = olMatch[1];
            itemContent = itemContent.replace(/\*\*([^*]+)\*\*/g, '<strong class="font-bold">$1</strong>');
            itemContent = itemContent.replace(/__(.+?)__/g, '<strong class="font-bold">$1</strong>');
            itemContent = itemContent.replace(/([^*]|^)\*([^*\n]+?)\*([^*]|$)/g, '$1<em class="italic">$2</em>$3');
            listItems.push(`<li class="ml-2">${itemContent}</li>`);
            continue;
        }
        
        // Not a list item - close any open list
        if (inList && listItems.length > 0) {
            processedLines.push(`<${listType} class="${listType === 'ul' ? 'list-disc' : 'list-decimal'} ml-6 my-2 space-y-1">${listItems.join('')}</${listType}>`);
            listItems = [];
            inList = false;
            listType = null;
        }
        
        // Regular line
        if (line.trim()) {
            processedLines.push(line);
        } else {
            processedLines.push('');
        }
    }
    
    // Close any remaining list
    if (inList && listItems.length > 0) {
        processedLines.push(`<${listType} class="${listType === 'ul' ? 'list-disc' : 'list-decimal'} ml-6 my-2 space-y-1">${listItems.join('')}</${listType}>`);
    }
    
    html = processedLines.join('\n');
    
    // Convert double newlines to paragraphs
    html = html.split('\n\n').map(para => {
        para = para.trim();
        if (!para) return '';
        if (/^<(h[1-6]|ul|ol|pre|p)/i.test(para)) {
            return para;
        }
        return `<p class="my-2">${para}</p>`;
    }).join('');
    
    // Convert single newlines to <br>
    html = html.replace(/\n/g, '<br>');
    
    // Clean up empty paragraphs
    html = html.replace(/<p[^>]*>\s*<\/p>/g, '');
    html = html.replace(/<p[^>]*><br><\/p>/g, '');
    
    return html;
}

// Close modal when clicking outside or pressing ESC
document.addEventListener('DOMContentLoaded', function() {
    const modal = document.getElementById('chatbot-modal');
    if (modal) {
        modal.addEventListener('click', function(event) {
            if (event.target === modal) {
                closeChatbot();
            }
        });
        
        modal.addEventListener('keydown', function(event) {
            if (event.key === 'Escape') {
                closeChatbot();
            }
        });
    }
    
    const input = document.getElementById('chatbot-input');
    if (input) {
        input.addEventListener('input', function() {
            autoResizeTextarea(this);
        });
        
        input.addEventListener('keydown', function(event) {
            if (event.key === 'Enter' && !event.shiftKey) {
                event.preventDefault();
                const form = document.getElementById('chatbot-form');
                if (form) {
                    form.dispatchEvent(new Event('submit'));
                }
            }
        });
    }
});
