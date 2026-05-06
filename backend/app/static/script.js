document.addEventListener('DOMContentLoaded', () => {
    // --- Elements ---
    const uploadArea = document.getElementById('upload-area');
    const fileInput = document.getElementById('file-input');
    const browseBtn = document.getElementById('browse-btn');
    const uploadStatus = document.getElementById('upload-status');
    const statusIndicator = uploadStatus.querySelector('.status-indicator');
    const statusMessage = uploadStatus.querySelector('.status-message');
    
    const chatForm = document.getElementById('chat-form');
    const questionInput = document.getElementById('question-input');
    const sendBtn = document.getElementById('send-btn');
    const chatMessages = document.getElementById('chat-messages');
    const sourceTemplate = document.getElementById('source-template');

    // --- Upload Logic ---
    browseBtn.addEventListener('click', (e) => {
        e.preventDefault();
        fileInput.click();
    });

    uploadArea.addEventListener('dragover', (e) => {
        e.preventDefault();
        uploadArea.classList.add('dragover');
    });

    uploadArea.addEventListener('dragleave', () => {
        uploadArea.classList.remove('dragover');
    });

    uploadArea.addEventListener('drop', (e) => {
        e.preventDefault();
        uploadArea.classList.remove('dragover');
        if (e.dataTransfer.files.length > 0) {
            handleFileUpload(e.dataTransfer.files[0]);
        }
    });

    fileInput.addEventListener('change', () => {
        if (fileInput.files.length > 0) {
            handleFileUpload(fileInput.files[0]);
        }
    });

    async function handleFileUpload(file) {
        // Show loading status
        uploadStatus.classList.remove('hidden');
        statusIndicator.className = 'status-indicator loading';
        statusMessage.textContent = `Uploading ${file.name}...`;

        const formData = new FormData();
        formData.append('file', file);

        try {
            const response = await fetch('/documents/upload', {
                method: 'POST',
                body: formData
            });

            const data = await response.json();

            if (response.ok) {
                statusIndicator.className = 'status-indicator success';
                statusMessage.textContent = `${file.name} indexed (${data.chunks_created} chunks)`;
                addSystemMessage(`Successfully processed and indexed **${file.name}**.`);
            } else {
                throw new Error(data.detail || 'Upload failed');
            }
        } catch (error) {
            statusIndicator.className = 'status-indicator error';
            statusMessage.textContent = `Error: ${error.message}`;
            addSystemMessage(`Failed to upload ${file.name}. Error: ${error.message}`);
        }
        
        // Reset file input so the same file can be uploaded again if needed
        fileInput.value = '';
    }

    // --- Chat Logic ---
    chatForm.addEventListener('submit', async (e) => {
        e.preventDefault();
        const question = questionInput.value.trim();
        if (!question) return;

        // Add user message
        addUserMessage(question);
        questionInput.value = '';
        sendBtn.disabled = true;

        // Add loading indicator
        const typingId = addTypingIndicator();

        try {
            const response = await fetch('/chat/ask', {
                method: 'POST',
                headers: { 'Content-Type': 'application/json' },
                body: JSON.stringify({ question: question, top_k: 5 })
            });

            const data = await response.json();
            
            // Remove typing indicator
            removeElement(typingId);

            if (response.ok) {
                addAssistantMessage(data.answer, data.sources);
            } else {
                throw new Error(data.detail || 'Failed to get answer');
            }
        } catch (error) {
            removeElement(typingId);
            addSystemMessage(`Error: ${error.message}`);
        } finally {
            sendBtn.disabled = false;
            questionInput.focus();
        }
    });

    // --- UI Helpers ---
    function addUserMessage(text) {
        const msgDiv = document.createElement('div');
        msgDiv.className = 'message user';
        msgDiv.innerHTML = `
            <div class="avatar">
                <svg width="20" height="20" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><path d="M20 21v-2a4 4 0 0 0-4-4H8a4 4 0 0 0-4 4v2"></path><circle cx="12" cy="7" r="4"></circle></svg>
            </div>
            <div class="message-content">${escapeHTML(text)}</div>
        `;
        chatMessages.appendChild(msgDiv);
        scrollToBottom();
    }

    function addAssistantMessage(text, sources) {
        const msgDiv = document.createElement('div');
        msgDiv.className = 'message system';
        
        // Format basic markdown (bold, code)
        let formattedText = escapeHTML(text)
            .replace(/\*\*(.*?)\*\*/g, '<strong>$1</strong>')
            .replace(/`(.*?)`/g, '<code>$1</code>')
            .replace(/\n/g, '<br>');

        let contentHTML = `<div class="message-content">${formattedText}`;

        // Add sources if available
        if (sources && sources.length > 0) {
            contentHTML += `<div class="sources-container">`;
            sources.forEach(source => {
                const clone = sourceTemplate.content.cloneNode(true);
                const filenameElem = clone.querySelector('.source-filename');
                const pageElem = clone.querySelector('.source-page');
                const previewElem = clone.querySelector('.source-preview');

                filenameElem.textContent = source.filename || 'Unknown Document';
                if (source.page_number) {
                    pageElem.textContent = `• Page ${source.page_number}`;
                }
                previewElem.textContent = `"...${source.content_preview}..."`;
                
                const tempDiv = document.createElement('div');
                tempDiv.appendChild(clone);
                contentHTML += tempDiv.innerHTML;
            });
            contentHTML += `</div>`;
        }

        contentHTML += `</div>`;

        msgDiv.innerHTML = `
            <div class="avatar">
                <svg width="20" height="20" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><circle cx="12" cy="12" r="10"></circle><line x1="12" y1="16" x2="12" y2="12"></line><line x1="12" y1="8" x2="12.01" y2="8"></line></svg>
            </div>
            ${contentHTML}
        `;
        
        chatMessages.appendChild(msgDiv);
        scrollToBottom();
    }

    function addSystemMessage(text) {
        const msgDiv = document.createElement('div');
        msgDiv.className = 'message system';
        
        // Format bold text
        const formattedText = escapeHTML(text).replace(/\*\*(.*?)\*\*/g, '<strong>$1</strong>');
        
        msgDiv.innerHTML = `
            <div class="avatar" style="background: rgba(255, 255, 255, 0.1); border: 1px solid var(--border-glass);">
                <svg width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><path d="M10.29 3.86L1.82 18a2 2 0 0 0 1.71 3h16.94a2 2 0 0 0 1.71-3L13.71 3.86a2 2 0 0 0-3.42 0z"></path><line x1="12" y1="9" x2="12" y2="13"></line><line x1="12" y1="17" x2="12.01" y2="17"></line></svg>
            </div>
            <div class="message-content" style="font-size: 0.85rem; color: var(--text-secondary);">${formattedText}</div>
        `;
        chatMessages.appendChild(msgDiv);
        scrollToBottom();
    }

    function addTypingIndicator() {
        const id = 'typing-' + Date.now();
        const msgDiv = document.createElement('div');
        msgDiv.id = id;
        msgDiv.className = 'message system';
        msgDiv.innerHTML = `
            <div class="avatar">
                <svg width="20" height="20" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><circle cx="12" cy="12" r="10"></circle><line x1="12" y1="16" x2="12" y2="12"></line><line x1="12" y1="8" x2="12.01" y2="8"></line></svg>
            </div>
            <div class="typing-indicator">
                <div class="typing-dot"></div>
                <div class="typing-dot"></div>
                <div class="typing-dot"></div>
            </div>
        `;
        chatMessages.appendChild(msgDiv);
        scrollToBottom();
        return id;
    }

    function removeElement(id) {
        const elem = document.getElementById(id);
        if (elem) {
            elem.remove();
        }
    }

    function scrollToBottom() {
        chatMessages.scrollTop = chatMessages.scrollHeight;
    }

    function escapeHTML(str) {
        return str.replace(/[&<>'"]/g, 
            tag => ({
                '&': '&amp;',
                '<': '&lt;',
                '>': '&gt;',
                "'": '&#39;',
                '"': '&quot;'
            }[tag] || tag)
        );
    }
});
