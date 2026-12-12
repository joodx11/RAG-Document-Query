// Modern RAG Application JavaScript
class RAGApp {
    constructor() {
        this.selectedFiles = [];
        this.documents = [];
        this.currentUser = null;
        this.init();
    }

    async init() {
        this.setupEventListeners();
        await this.checkCurrentUser();
        this.initializeAnimations();
    }

    initializeAnimations() {
        // Add entrance animations to cards
        const cards = document.querySelectorAll('.upload-card, .documents-card, .query-card');
        cards.forEach((card, index) => {
            card.style.opacity = '0';
            card.style.transform = 'translateY(20px)';
            setTimeout(() => {
                card.style.transition = 'all 0.6s ease';
                card.style.opacity = '1';
                card.style.transform = 'translateY(0)';
            }, index * 150);
        });
    }

    async checkCurrentUser() {
        try {
            const response = await fetch('/api/auth/current-user');
            const result = await response.json();
            
            if (result.success && result.user) {
                this.currentUser = result.user;
                this.showUserLoggedIn(result.user.username);
                await this.loadDocuments();
                await this.refreshStats();
            } else {
                this.showUserLoggedOut();
            }
        } catch (error) {
            this.showUserLoggedOut();
        }
    }

    showUserLoggedIn(username) {
        document.getElementById('currentUsername').textContent = username;
        document.getElementById('userSection').style.display = 'flex';
        document.getElementById('authSection').style.display = 'none';
    }

    showUserLoggedOut() {
        this.currentUser = null;
        document.getElementById('userSection').style.display = 'none';
        document.getElementById('authSection').style.display = 'flex';
        this.documents = [];
        this.clearUserData();
        this.renderDocuments();
    }

    clearUserData() {
        // Clear query input
        const queryInput = document.getElementById('queryInput');
        if (queryInput) {
            queryInput.value = '';
        }
        
        // Clear documents search input
        const searchInput = document.getElementById('documentsSearch');
        if (searchInput) {
            searchInput.value = '';
        }
        
        // Hide results section
        this.hideResults();
        
        // Clear any stored query data
        this.lastQuery = null;
        this.lastAnswer = null;
        this.lastSources = null;
        
        // Reset stats to show empty state
        this.updateStats(0, 0);
        
        // Clear any notifications
        this.clearNotifications();
    }

    async handleLogin() {
        const username = document.getElementById('loginUsername').value.trim();
        const password = document.getElementById('loginPassword').value.trim();
        const errorDiv = document.getElementById('loginError');
        
        errorDiv.style.display = 'none';
        
        if (!username || !password) {
            errorDiv.textContent = 'Please enter username and password';
            errorDiv.style.display = 'block';
            return;
        }

        try {
            const response = await fetch('/api/auth/login', {
                method: 'POST',
                headers: { 'Content-Type': 'application/json' },
                body: JSON.stringify({ username, password })
            });

            const result = await response.json();

            if (result.success) {
                this.clearUserData();
                this.currentUser = result.user;
                this.showUserLoggedIn(result.user.username);
                this.closeModal('loginModal');
                this.showNotification('Logged in successfully!', 'success');
                document.getElementById('loginForm').reset();
                await this.loadDocuments();
                await this.refreshStats();
            } else {
                errorDiv.textContent = result.error || 'Login failed';
                errorDiv.style.display = 'block';
            }
        } catch (error) {
            errorDiv.textContent = 'Login failed: ' + error.message;
            errorDiv.style.display = 'block';
        }
    }

    async handleRegister() {
        const username = document.getElementById('registerUsername').value.trim();
        const email = document.getElementById('registerEmail').value.trim();
        const password = document.getElementById('registerPassword').value.trim();
        const confirmPassword = document.getElementById('registerPasswordConfirm').value.trim();
        const errorDiv = document.getElementById('registerError');
        
        errorDiv.style.display = 'none';

        if (!username || !password || !confirmPassword) {
            errorDiv.textContent = 'Please fill in all required fields';
            errorDiv.style.display = 'block';
            return;
        }

        if (password !== confirmPassword) {
            errorDiv.textContent = 'Passwords do not match';
            errorDiv.style.display = 'block';
            return;
        }

        if (password.length < 6) {
            errorDiv.textContent = 'Password must be at least 6 characters';
            errorDiv.style.display = 'block';
            return;
        }

        try {
            const response = await fetch('/api/auth/register', {
                method: 'POST',
                headers: { 'Content-Type': 'application/json' },
                body: JSON.stringify({ username, email, password })
            });

            const result = await response.json();

            if (result.success) {
                this.clearUserData();
                this.currentUser = result.user;
                this.showUserLoggedIn(result.user.username);
                this.closeModal('registerModal');
                this.showNotification('Account created successfully!', 'success');
                document.getElementById('registerForm').reset();
                await this.loadDocuments();
                await this.refreshStats();
            } else {
                errorDiv.textContent = result.error || 'Registration failed';
                errorDiv.style.display = 'block';
            }
        } catch (error) {
            errorDiv.textContent = 'Registration failed: ' + error.message;
            errorDiv.style.display = 'block';
        }
    }

    async handleLogout() {
        try {
            await fetch('/api/auth/logout', { method: 'POST' });
            this.showUserLoggedOut();
            this.showNotification('Logged out successfully', 'success');
        } catch (error) {
            this.showNotification('Logout failed: ' + error.message, 'error');
        }
    }

    openModal(modalId) {
        const modal = document.getElementById(modalId);
        modal.classList.add('show');
    }

    closeModal(modalId) {
        const modal = document.getElementById(modalId);
        modal.classList.remove('show');
    }

    setupEventListeners() {
        // File upload events
        const fileInput = document.getElementById('fileInput');
        const uploadArea = document.getElementById('uploadArea');
        const uploadBtn = document.getElementById('uploadBtn');
        const queryBtn = document.getElementById('queryBtn');
        const searchInput = document.getElementById('documentsSearch');
        const loginSubmit = document.getElementById('loginSubmit');
        const registerSubmit = document.getElementById('registerSubmit');
        const logoutBtn = document.getElementById('logoutBtn');
        const copyBtn = document.getElementById('copyAnswerBtn');
        const openLogin = document.getElementById('openLogin');
        const openRegister = document.getElementById('openRegister');

        // Auth event listeners
        if (loginSubmit) {
            loginSubmit.addEventListener('click', () => this.handleLogin());
        }

        if (registerSubmit) {
            registerSubmit.addEventListener('click', () => this.handleRegister());
        }

        if (logoutBtn) {
            logoutBtn.addEventListener('click', () => this.handleLogout());
        }

        if (openLogin) {
            openLogin.addEventListener('click', () => this.openModal('loginModal'));
        }

        if (openRegister) {
            openRegister.addEventListener('click', () => this.openModal('registerModal'));
        }

        // Enter key for login
        const loginUsername = document.getElementById('loginUsername');
        const loginPassword = document.getElementById('loginPassword');
        if (loginUsername && loginPassword) {
            [loginUsername, loginPassword].forEach(el => {
                el.addEventListener('keypress', (e) => {
                    if (e.key === 'Enter') {
                        e.preventDefault();
                        this.handleLogin();
                    }
                });
            });
        }

        // Enhanced drag and drop events
        uploadArea.addEventListener('dragover', (e) => {
            e.preventDefault();
            uploadArea.classList.add('dragover');
        });

        uploadArea.addEventListener('dragleave', (e) => {
            e.preventDefault();
            uploadArea.classList.remove('dragover');
        });

        uploadArea.addEventListener('drop', (e) => {
            e.preventDefault();
            uploadArea.classList.remove('dragover');
            const files = Array.from(e.dataTransfer.files);
            this.handleFileSelect(files);
        });

        // Click to browse
        uploadArea.addEventListener('click', () => {
            fileInput.click();
        });

        fileInput.addEventListener('change', (e) => {
            if (e.target.files.length > 0) {
                const files = Array.from(e.target.files);
                this.handleFileSelect(files);
            }
        });

        uploadBtn.addEventListener('click', () => {
            this.uploadDocuments();
        });

        queryBtn.addEventListener('click', () => {
            this.queryDocuments();
        });

        if (searchInput) {
            searchInput.addEventListener('input', () => this.renderDocuments());
        }

        // Enter key for query
        document.getElementById('queryInput').addEventListener('keypress', (e) => {
            if (e.key === 'Enter' && !e.shiftKey) {
                e.preventDefault();
                this.queryDocuments();
            }
        });

        // Copy button
        if (copyBtn) {
            copyBtn.addEventListener('click', () => this.copyAnswer());
        }

        // Modal close events
        document.querySelectorAll('.modal-close').forEach(btn => {
            btn.addEventListener('click', (e) => {
                const modal = e.target.closest('.modal');
                modal.classList.remove('show');
            });
        });

        // Click outside modal to close
        document.querySelectorAll('.modal').forEach(modal => {
            modal.addEventListener('click', (e) => {
                if (e.target === modal) {
                    modal.classList.remove('show');
                }
            });
        });
    }

    handleFileSelect(files) {
        this.selectedFiles = files.filter(file => {
            // Validate file type
            const allowedTypes = ['text/plain', 'application/pdf', 'application/vnd.openxmlformats-officedocument.wordprocessingml.document'];
            const isValidType = allowedTypes.includes(file.type) || this.isValidFileExtension(file.name);
            
            if (!isValidType) {
                this.showNotification(`Invalid file type: ${file.name}. Please upload TXT, PDF, or DOCX files.`, 'error');
                return false;
            }

            // Validate file size (16MB)
            if (file.size > 16 * 1024 * 1024) {
                this.showNotification(`File too large: ${file.name}. Maximum size is 16MB.`, 'error');
                return false;
            }

            return true;
        });

        if (this.selectedFiles.length === 0) {
            return;
        }

        // Update UI
        const uploadArea = document.getElementById('uploadArea');
        const uploadBtn = document.getElementById('uploadBtn');

        if (this.selectedFiles.length === 1) {
            uploadArea.innerHTML = `
                <div class="upload-icon">
                    <i class="fas fa-file-check"></i>
                </div>
                <div class="upload-text">
                    <p class="upload-main-text">${this.selectedFiles[0].name}</p>
                    <p class="upload-sub-text">Size: ${this.formatFileSize(this.selectedFiles[0].size)}</p>
                </div>
            `;
        } else {
            uploadArea.innerHTML = `
                <div class="upload-icon">
                    <i class="fas fa-files"></i>
                </div>
                <div class="upload-text">
                    <p class="upload-main-text">${this.selectedFiles.length} files selected</p>
                    <p class="upload-sub-text">Total size: ${this.formatFileSize(this.selectedFiles.reduce((sum, file) => sum + file.size, 0))}</p>
                </div>
            `;
        }

        uploadBtn.disabled = false;
    }

    isValidFileExtension(filename) {
        const extension = filename.split('.').pop().toLowerCase();
        return ['txt', 'pdf', 'docx'].includes(extension);
    }

    formatDate(dateString) {
        try {
            const date = new Date(dateString);
            if (isNaN(date.getTime())) {
                return 'Unknown date';
            }
            
            return date.toLocaleDateString('en-US', {
                year: 'numeric',
                month: 'short',
                day: 'numeric',
                hour: '2-digit',
                minute: '2-digit'
            });
        } catch (error) {
            return 'Invalid date';
        }
    }

    formatFileSize(bytes) {
        if (bytes === 0) return '0 Bytes';
        const k = 1024;
        const sizes = ['Bytes', 'KB', 'MB', 'GB'];
        const i = Math.floor(Math.log(bytes) / Math.log(k));
        return parseFloat((bytes / Math.pow(k, i)).toFixed(2)) + ' ' + sizes[i];
    }

    async uploadDocuments() {
        if (!this.currentUser) {
            this.showNotification('Please log in to upload documents.', 'error');
            return;
        }

        if (this.selectedFiles.length === 0) {
            this.showNotification('Please select files first.', 'error');
            return;
        }

        const uploadBtn = document.getElementById('uploadBtn');
        const originalText = uploadBtn.innerHTML;
        
        uploadBtn.disabled = true;
        uploadBtn.innerHTML = '<i class="fas fa-spinner fa-spin"></i> Uploading...';

        const progress = document.getElementById('uploadProgress');
        const progressBar = document.getElementById('uploadProgressBar');
        const progressText = document.getElementById('progressText');
        
        if (progress && progressBar && progressText) {
            progress.style.display = 'block';
            progressBar.style.width = '0%';
            progressText.textContent = '0%';
        }

        let successCount = 0;
        let errorCount = 0;

        for (let i = 0; i < this.selectedFiles.length; i++) {
            const file = this.selectedFiles[i];
            
            try {
                const formData = new FormData();
                formData.append('file', file);

                const result = await new Promise((resolve, reject) => {
                    const xhr = new XMLHttpRequest();
                    xhr.open('POST', '/api/documents');
                    xhr.upload.onprogress = (e) => {
                        if (!e.lengthComputable || !progressBar || !progressText) return;
                        const fileProgress = (i / this.selectedFiles.length) * 100;
                        const uploadProgress = (e.loaded / e.total) * (100 / this.selectedFiles.length);
                        const totalProgress = fileProgress + uploadProgress;
                        progressBar.style.width = totalProgress + '%';
                        progressText.textContent = Math.round(totalProgress) + '%';
                    };
                    xhr.onload = () => {
                        try { 
                            resolve(JSON.parse(xhr.responseText)); 
                        } catch (err) { 
                            reject(err); 
                        }
                    };
                    xhr.onerror = () => reject(new Error('Network error'));
                    xhr.send(formData);
                });

                if (result.success) {
                    successCount++;
                } else {
                    errorCount++;
                    console.error(`Failed to upload ${file.name}:`, result.error);
                }
            } catch (error) {
                errorCount++;
                console.error(`Failed to upload ${file.name}:`, error.message);
            }
        }

        // Show results
        if (successCount > 0) {
            this.showNotification(`${successCount} document(s) uploaded successfully!`, 'success');
            this.resetUploadArea();
            await this.loadDocuments();
            await this.refreshStats();
        }

        if (errorCount > 0) {
            this.showNotification(`${errorCount} document(s) failed to upload.`, 'error');
        }

        // Reset UI
        uploadBtn.disabled = false;
        uploadBtn.innerHTML = originalText;
        
        if (progress && progressBar && progressText) {
            setTimeout(() => {
                progress.style.display = 'none';
                progressBar.style.width = '0%';
                progressText.textContent = '0%';
            }, 1000);
        }
    }

    resetUploadArea() {
        const uploadArea = document.getElementById('uploadArea');
        const uploadBtn = document.getElementById('uploadBtn');
        
        uploadArea.innerHTML = `
            <div class="upload-icon">
                <i class="fas fa-cloud-upload-alt"></i>
            </div>
            <div class="upload-text">
                <p class="upload-main-text">Drop files here</p>
                <p class="upload-sub-text">or click to browse</p>
            </div>
        `;
        uploadBtn.disabled = true;
        this.selectedFiles = [];
    }

    async loadDocuments() {
        if (!this.currentUser) {
            this.documents = [];
            this.renderDocuments();
            return;
        }

        try {
            const response = await fetch('/api/documents');
            const result = await response.json();

            if (result.success) {
                this.documents = result.documents;
                this.renderDocuments();
                this.refreshStats();
            } else if (response.status === 401) {
                this.showUserLoggedOut();
                this.showNotification('Session expired. Please log in again.', 'warning');
            } else {
                throw new Error(result.error || 'Failed to load documents');
            }
        } catch (error) {
            this.showNotification(`Failed to load documents: ${error.message}`, 'error');
            this.renderDocuments();
        }
    }

    renderDocuments() {
        const documentsList = document.getElementById('documentsList');
        
        if (this.documents.length === 0) {
            documentsList.innerHTML = `
                <div class="loading-state">
                    <div class="loading-spinner"></div>
                    <p>No documents uploaded yet</p>
                </div>
            `;
            return;
        }

        const query = (document.getElementById('documentsSearch')?.value || '').toLowerCase().trim();
        const filtered = !query ? this.documents : this.documents.filter(d =>
            d.filename.toLowerCase().includes(query) ||
            (d.content_preview || '').toLowerCase().includes(query)
        );

        documentsList.innerHTML = filtered.map(doc => `
            <div class="document-item slide-in-left">
                <div class="document-header">
                    <div class="document-title">${doc.filename}</div>
                    <div class="document-actions">
                        <button class="btn-secondary btn-copy" onclick="ragApp.showDetails('${doc.id}','${doc.filename.replace(/'/g, "\\'")}')">
                            <i class="fas fa-info-circle"></i>
                        </button>
                        <button class="btn-danger btn-copy" onclick="ragApp.deleteDocument('${doc.id}')">
                            <i class="fas fa-trash"></i>
                        </button>
                    </div>
                </div>
                <div class="document-meta">
                    <span class="document-date">${this.formatDate(doc.upload_date)}</span>
                    <span class="document-size">${this.formatFileSize(doc.file_size || 0)}</span>
                </div>
            </div>
        `).join('');
    }

    async showDetails(documentId, filename) {
        try {
            const resp = await fetch(`/api/documents/${documentId}/chunks`);
            const j = await resp.json();
            if (!j.success) throw new Error(j.error || 'Failed to fetch chunks');
            const chunks = j.chunks || [];
            
            // Create a simple modal for details
            const modal = document.createElement('div');
            modal.className = 'modal show';
            modal.innerHTML = `
                <div class="modal-content">
                    <div class="modal-header">
                        <h3><i class="fas fa-file-alt"></i> Document Details</h3>
                        <button class="modal-close"><i class="fas fa-times"></i></button>
                    </div>
                    <div class="modal-body">
                        <div class="form-group">
                            <label class="form-label">File Name</label>
                            <div class="form-input">${filename}</div>
                        </div>
                        <div class="form-group">
                            <label class="form-label">Total Chunks</label>
                            <div class="form-input">${chunks.length}</div>
                        </div>
                        <div class="form-group">
                            <label class="form-label">Sample Chunks</label>
                            <div style="max-height: 300px; overflow-y: auto; background: var(--bg-secondary); border-radius: var(--radius-md); padding: var(--spacing-md);">
                                ${chunks.slice(0, 10).map((c, i) => `
                                    <div style="margin-bottom: var(--spacing-sm); padding-bottom: var(--spacing-sm); border-bottom: 1px solid var(--border-color);">
                                        <small style="color: var(--text-muted);">Chunk #${i+1}</small>
                                        <div style="margin-top: var(--spacing-xs); font-size: 13px; color: var(--text-secondary);">
                                            ${(c.content || '').slice(0, 200)}${(c.content || '').length > 200 ? '...' : ''}
                                        </div>
                                    </div>
                                `).join('')}
                            </div>
                        </div>
                    </div>
                    <div class="modal-footer">
                        <button class="btn-secondary" onclick="this.closest('.modal').remove()">Close</button>
                    </div>
                </div>
            `;
            
            document.body.appendChild(modal);
            
            // Close modal when clicking close button
            modal.querySelector('.modal-close').addEventListener('click', () => {
                modal.remove();
            });
            
            // Close modal when clicking outside
            modal.addEventListener('click', (e) => {
                if (e.target === modal) {
                    modal.remove();
                }
            });
            
        } catch (e) {
            this.showNotification(`Failed to load details: ${e.message}`, 'error');
        }
    }

    async deleteDocument(documentId) {
        if (!confirm('Are you sure you want to delete this document?')) {
            return;
        }

        try {
            const response = await fetch(`/api/documents/${documentId}`, {
                method: 'DELETE'
            });

            const result = await response.json();

            if (result.success) {
                this.showNotification('Document deleted successfully!', 'success');
                await this.loadDocuments();
                await this.refreshStats();
            } else {
                throw new Error(result.error || 'Delete failed');
            }
        } catch (error) {
            this.showNotification(`Delete failed: ${error.message}`, 'error');
        }
    }

    async queryDocuments() {
        if (!this.currentUser) {
            this.showNotification('Please log in to query documents.', 'error');
            return;
        }

        const queryInput = document.getElementById('queryInput');
        const query = queryInput.value.trim();

        if (!query) {
            this.showNotification('Please enter a question.', 'error');
            return;
        }

        if (this.documents.length === 0) {
            this.showNotification('No documents available. Please upload some documents first.', 'error');
            return;
        }

        // Show loading state
        this.showLoadingState(true);
        this.hideResults();

        try {
            const response = await fetch('/api/query', {
                method: 'POST',
                headers: {
                    'Content-Type': 'application/json'
                },
                body: JSON.stringify({ query })
            });

            const result = await response.json();

            if (result.success) {
                this.displayResults(result.answer, result.sources);
            } else {
                throw new Error(result.error || 'Query failed');
            }
        } catch (error) {
            this.showNotification(`Query failed: ${error.message}`, 'error');
        } finally {
            this.showLoadingState(false);
        }
    }

    displayResults(answer, sources) {
        const responseCard = document.getElementById('responseCard');
        const sourcesCard = document.getElementById('sourcesCard');
        const answerBox = document.getElementById('answerBox');
        const sourcesBox = document.getElementById('sourcesBox');

        // Display answer
        answerBox.innerHTML = `<div class="answer-section">${answer}</div>`;

        // Display sources
        if (sources && sources.length > 0) {
            sourcesBox.innerHTML = sources.map(source => `
                <div class="source-item slide-in-right">
                    <div class="source-header">
                        <div class="source-title">${source.file_path ? source.file_path.split('/').pop() : 'Unknown Document'}</div>
                        <div class="source-meta">Chunk ${source.chunk_index || 0}</div>
                    </div>
                    <div class="source-content">
                        ${source.content ? source.content.slice(0, 300) + (source.content.length > 300 ? '...' : '') : 'No content preview available'}
                    </div>
                </div>
            `).join('');
        } else {
            sourcesBox.innerHTML = '<div class="source-item"><div class="source-content">No sources available</div></div>';
        }

        // Show results with animation
        responseCard.style.display = 'block';
        responseCard.classList.add('fade-in');
        
        if (sources && sources.length > 0) {
            sourcesCard.style.display = 'block';
            sourcesCard.classList.add('fade-in');
        }
    }

    async copyAnswer() {
        const answerBox = document.getElementById('answerBox');
        const answerText = answerBox.textContent || answerBox.innerText;
        
        try {
            await navigator.clipboard.writeText(answerText);
            this.showNotification('Answer copied to clipboard', 'success');
        } catch (err) {
            this.showNotification('Failed to copy answer', 'error');
        }
    }

    async refreshStats() {
        try {
            const r = await fetch('/api/vector-store/info');
            const j = await r.json();
            if (j.success) {
                document.getElementById('metricDocs').textContent = this.documents.length;
                document.getElementById('metricChunks').textContent = (j.info && j.info.total_chunks) || 0;
            }
        } catch (error) {
            console.error('Failed to refresh stats:', error);
        }
    }

    updateStats(docs, chunks) {
        document.getElementById('metricDocs').textContent = docs;
        document.getElementById('metricChunks').textContent = chunks;
    }

    clearNotifications() {
        const toast = document.getElementById('notificationToast');
        if (toast) {
            toast.classList.remove('show');
        }
    }


    hideResults() {
        const responseCard = document.getElementById('responseCard');
        const sourcesCard = document.getElementById('sourcesCard');
        
        responseCard.style.display = 'none';
        sourcesCard.style.display = 'none';
        
        responseCard.classList.remove('fade-in');
        sourcesCard.classList.remove('fade-in');
    }

    showLoadingState(show) {
        const loadingCard = document.getElementById('loadingCard');
        loadingCard.style.display = show ? 'block' : 'none';
        
        if (show) {
            loadingCard.classList.add('fade-in');
        } else {
            loadingCard.classList.remove('fade-in');
        }
    }

    showNotification(message, type = 'info') {
        const toast = document.getElementById('notificationToast');
        const toastMessage = document.getElementById('toastMessage');
        
        // Set message
        toastMessage.textContent = message;
        
        // Set toast style based on type
        const toastIcon = toast.querySelector('.toast-icon i');
        
        switch (type) {
            case 'success':
                toastIcon.className = 'fas fa-check-circle';
                toastIcon.style.color = 'var(--brand-success)';
                break;
            case 'error':
                toastIcon.className = 'fas fa-exclamation-circle';
                toastIcon.style.color = 'var(--brand-danger)';
                break;
            case 'warning':
                toastIcon.className = 'fas fa-exclamation-triangle';
                toastIcon.style.color = 'var(--brand-warning)';
                break;
            default:
                toastIcon.className = 'fas fa-bell';
                toastIcon.style.color = 'var(--brand-primary)';
        }
        
        // Show toast
        toast.classList.add('show');
        
        // Auto hide after 5 seconds
        setTimeout(() => {
            toast.classList.remove('show');
        }, 5000);
    }
}

// Initialize the application
const ragApp = new RAGApp();