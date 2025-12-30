// Chatbot JavaScript
let currentSources = [];
let currentSourcesCount = 0;
let conversationHistory = []; // Store conversation history
let currentSessionId = null; // Current chat session ID

function openChatbot() {
    const modal = document.getElementById('chatbot-modal');
    if (modal) {
        modal.showModal();
        // Load chat history
        loadChatHistory();
        // Sessions section is always visible, no need to show it
        // Focus on input
        setTimeout(() => {
            document.getElementById('chatbot-input')?.focus();
        }, 100);
    }
}

async function loadChatHistory() {
    try {
        const response = await fetch(`/api/chatbot/history${currentSessionId ? `?session_id=${currentSessionId}` : ''}`);
        if (response.ok) {
            const data = await response.json();
            const history = data.history || [];
            
            // Update session ID if provided in response
            if (data.session_id && !currentSessionId) {
                currentSessionId = data.session_id;
            }
            
            // Clear current messages except welcome
            const messagesContainer = document.getElementById('chat-messages');
            if (!messagesContainer) return;
            
            const welcomeMsg = messagesContainer.querySelector('.flex.items-start.gap-3:first-child');
            messagesContainer.innerHTML = '';
            if (welcomeMsg) {
                messagesContainer.appendChild(welcomeMsg);
            }
            
            // Restore conversation history
            conversationHistory = [];
            history.forEach(msg => {
                if (msg.role === 'user') {
                    addMessageToChat('user', msg.content);
                } else if (msg.role === 'assistant') {
                    addMessageToChat('bot', msg.content);
                }
                conversationHistory.push({
                    role: msg.role,
                    content: msg.content
                });
            });
            
            // Scroll to bottom - ensure it works
            setTimeout(() => {
                messagesContainer.scrollTop = messagesContainer.scrollHeight;
                // Force scroll if needed
                if (messagesContainer.scrollHeight > messagesContainer.clientHeight) {
                    messagesContainer.scrollTop = messagesContainer.scrollHeight;
                }
            }, 200);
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
        console.log('Creating new chat session...');
        // Create a new session
        const response = await fetch('/api/chatbot/sessions/new', {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json',
            },
            credentials: 'same-origin'
        });
        
        console.log('Response status:', response.status);
        
        if (response.ok) {
            const data = await response.json();
            console.log('New session created:', data);
            currentSessionId = data.session_id;
            conversationHistory = [];
            
            // Clear messages and show welcome
            const messagesContainer = document.getElementById('chat-messages');
            if (messagesContainer) {
                // Recreate welcome message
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
                
                // Scroll to top
                messagesContainer.scrollTop = 0;
            }
            
            // Refresh sessions list if sidebar is open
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
    // Only clear the UI, don't delete the session or reset session ID
    conversationHistory = [];
    const messagesContainer = document.getElementById('chat-messages');
    if (messagesContainer) {
        // Keep only the welcome message
        const welcomeMsg = messagesContainer.querySelector('.flex.items-start.gap-3:first-child');
        messagesContainer.innerHTML = '';
        if (welcomeMsg) {
            messagesContainer.appendChild(welcomeMsg);
        } else {
            // Recreate welcome message if not found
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
        // Scroll to top
        messagesContainer.scrollTop = 0;
    }
    // Note: currentSessionId is NOT reset - the session remains active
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
    // Auto-resize textarea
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
    
    // Clear input and reset textarea height
    input.value = '';
    input.style.height = 'auto';
    
    // Add user message to chat
    addMessageToChat('user', question);
    
    // Add to conversation history
    conversationHistory.push({ role: 'user', content: question });
    
    // Show loading state
    setLoadingState(true);
    
    // Hide sources section
    const sourcesSection = document.getElementById('sources-section');
    if (sourcesSection) {
        sourcesSection.classList.add('hidden');
    }
    currentSources = [];
    
    try {
        const response = await fetch('/api/chatbot/chat', {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json',
            },
            body: JSON.stringify({ 
                question: question,
                session_id: currentSessionId
            })
        });
        
        if (!response.ok) {
            const errorData = await response.json().catch(() => ({}));
            throw new Error(errorData.error || `HTTP error! status: ${response.status}`);
        }
        
        const data = await response.json();
        
        // Update session ID if provided
        if (data.session_id) {
            currentSessionId = data.session_id;
        }
        
        // Add bot response to chat
        addMessageToChat('bot', data.response);
        
        // Add to conversation history
        conversationHistory.push({ role: 'assistant', content: data.response });
        
        // Limit conversation history to last 20 messages (10 exchanges)
        if (conversationHistory.length > 20) {
            conversationHistory = conversationHistory.slice(-20);
        }
        
        // Show sources if available
        if (data.sources && data.sources.length > 0) {
            currentSources = data.sources;
            currentSourcesCount = data.context_notes_count || data.sources.length;
            showSourcesSection(currentSourcesCount);
        }
        
        // Refresh sessions list if sidebar is open
        const sidebar = document.getElementById('sessions-sidebar');
        if (sidebar && !sidebar.classList.contains('hidden')) {
            loadSessions();
        }
        
    } catch (error) {
        console.error('Error sending message:', error);
        addMessageToChat('bot', `Sorry, I encountered an error: ${error.message}. Please check your Gemini API configuration and try again.`);
    } finally {
        setLoadingState(false);
    }
}

function addMessageToChat(sender, message) {
    const messagesContainer = document.getElementById('chat-messages');
    if (!messagesContainer) return;
    
    const messageDiv = document.createElement('div');
    
    if (sender === 'user') {
        // User messages on the right side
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
        // Bot messages on the left side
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
    
    // Smooth scroll to bottom - ensure scrolling works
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
    // Note: sessions section is always visible now, no need to show it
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
        
        // Load sessions when opening
        if (isHidden) {
            loadSessions();
        }
    }
}

async function loadSessions() {
    try {
        const response = await fetch('/api/chatbot/sessions');
        if (response.ok) {
            const data = await response.json();
            const sessions = data.sessions || [];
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
                    <div class="bg-white rounded-lg p-3 border ${isActive ? 'border-cyan-500 shadow-md' : 'border-gray-200'} cursor-pointer hover:shadow-md transition-all" 
                         onclick="loadSession(${session.id})">
                        <div class="flex items-center justify-between">
                            <div class="flex-1">
                                <div class="text-sm font-medium text-gray-800">Session ${session.id}</div>
                                <div class="text-xs text-gray-500 mt-1">${dateStr} at ${timeStr}</div>
                            </div>
                            ${isActive ? '<div class="w-2 h-2 bg-cyan-500 rounded-full"></div>' : ''}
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
    // Optionally close the sidebar after selecting
    const sidebar = document.getElementById('sessions-sidebar');
    if (sidebar && !sidebar.classList.contains('hidden')) {
        toggleSessionsPanel();
    }
}

function viewSources() {
    if (currentSources.length === 0) return;
    
    // Create note IDs array
    const noteIds = currentSources.map(source => source.note_id).join(',');
    
    // Open sources in popup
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
    
    // Headers (must be before other formatting)
    html = html.replace(/^### (.*?)$/gim, '<h3 class="text-lg font-bold mt-4 mb-2 text-gray-900">$1</h3>');
    html = html.replace(/^## (.*?)$/gim, '<h2 class="text-xl font-bold mt-4 mb-2 text-gray-900">$1</h2>');
    html = html.replace(/^# (.*?)$/gim, '<h1 class="text-2xl font-bold mt-4 mb-2 text-gray-900">$1</h1>');
    
    // Bold **text** (must be before italic)
    html = html.replace(/\*\*([^*]+)\*\*/g, '<strong class="font-bold">$1</strong>');
    html = html.replace(/__(.+?)__/g, '<strong class="font-bold">$1</strong>');
    
    // Italic *text* (single asterisk, not part of **)
    // Only match single asterisks that aren't part of double asterisks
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
            // Process markdown inside list item (bold, italic, etc.)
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
            // Process markdown inside list item (bold, italic, etc.)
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
        // Don't wrap if already a block element
        if (/^<(h[1-6]|ul|ol|pre|p)/i.test(para)) {
            return para;
        }
        return `<p class="my-2">${para}</p>`;
    }).join('');
    
    // Convert single newlines to <br> (but not inside code blocks or lists)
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
        // Close when clicking backdrop
        modal.addEventListener('click', function(event) {
            if (event.target === modal) {
                closeChatbot();
            }
        });
        
        // Close when pressing ESC key
        modal.addEventListener('keydown', function(event) {
            if (event.key === 'Escape') {
                closeChatbot();
            }
        });
    }
    
    // Auto-resize textarea on input
    const input = document.getElementById('chatbot-input');
    if (input) {
        input.addEventListener('input', function() {
            autoResizeTextarea(this);
        });
        
        // Prevent form submission on Enter without Shift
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

