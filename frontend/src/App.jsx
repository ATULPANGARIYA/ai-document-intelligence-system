import { useEffect, useRef, useState } from "react";
import { getAccessToken } from "./authService";
import PrivacyNotice from "./PrivacyNotice";
import {
  LayoutDashboard,
  FileText,
  MessageSquare,
  UploadCloud,
  Search,
  Trash2,
  Send,
  Plus,
  Menu,
  X,
  Bot,
  Sparkles,
  FileUp,
  LoaderCircle,
  RefreshCw,
  Eye,
  ExternalLink,
} from "lucide-react";

import "./App.css";

const API_URL =
  import.meta.env.VITE_API_URL || "http://127.0.0.1:8000";

// Authenticated API request helper
async function authenticatedFetch(url, options = {}) {
  const accessToken = await getAccessToken();

  const headers = {
    ...(options.headers || {}),
    Authorization: `Bearer ${accessToken}`,
  };

  return fetch(url, {
    ...options,
    headers,
  });
}

function App() {
  const [documents, setDocuments] = useState([]);
  const [selectedDocument, setSelectedDocument] = useState(null);

  const [loading, setLoading] = useState(false);
  const [uploading, setUploading] = useState(false);
  const [questionLoading, setQuestionLoading] = useState(false);

  const [question, setQuestion] = useState("");
  const [messages, setMessages] = useState([]);

  const [searchTerm, setSearchTerm] = useState("");
  const [activePage, setActivePage] = useState("dashboard");
  const [sidebarOpen, setSidebarOpen] = useState(false);

  // PDF preview states
  const [previewDocument, setPreviewDocument] = useState(null);
  const [previewUrl, setPreviewUrl] = useState(null);
  const [previewLoading, setPreviewLoading] = useState(false);
  const [previewError, setPreviewError] = useState("");

  const fileInputRef = useRef(null);
  const chatEndRef = useRef(null);

  // Load documents on application start
  useEffect(() => {
    fetchDocuments();
  }, []);

  // Automatically scroll chat
  useEffect(() => {
    chatEndRef.current?.scrollIntoView({
      behavior: "smooth",
    });
  }, [messages]);

  // Revoke PDF Blob URL when it changes or component unmounts
  useEffect(() => {
    return () => {
      if (previewUrl) {
        URL.revokeObjectURL(previewUrl);
      }
    };
  }, [previewUrl]);

  // Close PDF preview using Escape key
  useEffect(() => {
    function handleEscape(event) {
      if (event.key === "Escape") {
        closePDFPreview();
      }
    }

    window.addEventListener("keydown", handleEscape);

    return () => {
      window.removeEventListener("keydown", handleEscape);
    };
  }, []);

  // FETCH DOCUMENTS
  async function fetchDocuments() {
    try {
      setLoading(true);

      const response = await authenticatedFetch(
        `${API_URL}/documents`
      );

      if (!response.ok) {
        const data = await response.json().catch(() => ({}));

        throw new Error(
          data.detail || "Could not load documents."
        );
      }

      const data = await response.json();

      setDocuments(data.documents || []);
    } catch (error) {
      console.error("Document loading error:", error);
    } finally {
      setLoading(false);
    }
  }

  // UPLOAD PDF
  async function uploadPDF(event) {
    const file = event.target.files[0];

    if (!file) return;

    if (!file.name.toLowerCase().endsWith(".pdf")) {
      alert("Please select a PDF file.");
      return;
    }

    const formData = new FormData();

    formData.append("file", file);

    try {
      setUploading(true);

      const response = await authenticatedFetch(
        `${API_URL}/upload-pdf`,
        {
          method: "POST",
          body: formData,
        }
      );

      const data = await response.json();

      if (!response.ok) {
        throw new Error(
          data.detail || "PDF upload failed."
        );
      }

      alert("PDF uploaded and indexed successfully!");

      await fetchDocuments();

      setSelectedDocument(data);

      setMessages([
        {
          role: "assistant",
          content: `Your document "${data.filename}" has been uploaded successfully. You can now ask questions about it.`,
        },
      ]);

      setActivePage("chat");

    } catch (error) {
      alert(error.message);
    } finally {
      setUploading(false);
      event.target.value = "";
    }
  }

  // SELECT DOCUMENT
  async function selectDocument(document) {
    setSelectedDocument(document);

    setMessages([
      {
        role: "assistant",
        content: `Hello! I am ready to answer questions about "${document.filename}". What would you like to know?`,
      },
    ]);

    setActivePage("chat");

    try {
      const response = await authenticatedFetch(
        `${API_URL}/chat-history/${document.file_id}`
      );

      if (response.ok) {
        const data = await response.json();

        const history =
          data.history || data.chat_history || [];

        if (history.length > 0) {
          const previousMessages = [];

          history.forEach((item) => {
            previousMessages.push({
              role: "user",
              content: item.question,
            });

            previousMessages.push({
              role: "assistant",
              content: item.answer,
              source_pages: item.source_pages,
            });
          });

          setMessages(previousMessages);
        }
      } else {
        const data = await response.json().catch(() => ({}));

        console.error(
          "Chat history error:",
          data.detail || response.status
        );
      }

    } catch (error) {
      console.error("Chat history error:", error);
    }
  }

  // SEND QUESTION
  async function sendQuestion(event) {
    event.preventDefault();

    if (
      !question.trim() ||
      !selectedDocument ||
      questionLoading
    ) {
      return;
    }

    const currentQuestion = question.trim();

    setMessages((previous) => [
      ...previous,
      {
        role: "user",
        content: currentQuestion,
      },
    ]);

    setQuestion("");
    setQuestionLoading(true);

    try {
      const response = await authenticatedFetch(
        `${API_URL}/ask-question`,
        {
          method: "POST",

          headers: {
            "Content-Type": "application/json",
          },

          body: JSON.stringify({
            file_id: selectedDocument.file_id,
            question: currentQuestion,
          }),
        }
      );

      const data = await response.json();

      if (!response.ok) {
        throw new Error(
          data.detail || "Question processing failed."
        );
      }

      setMessages((previous) => [
        ...previous,
        {
          role: "assistant",
          content: data.answer,
          source_pages: data.source_pages,
        },
      ]);

    } catch (error) {
      setMessages((previous) => [
        ...previous,
        {
          role: "assistant",
          content: `Sorry, something went wrong: ${error.message}`,
        },
      ]);
    } finally {
      setQuestionLoading(false);
    }
  }

  // DELETE DOCUMENT
  async function deleteDocument(document) {
    const confirmed = window.confirm(
      `Are you sure you want to delete "${document.filename}"? This action cannot be undone.`
    );

    if (!confirmed) return;

    try {
      const response = await authenticatedFetch(
        `${API_URL}/documents/${document.file_id}`,
        {
          method: "DELETE",
        }
      );

      const data = await response.json();

      if (!response.ok) {
        throw new Error(
          data.detail || "Document deletion failed."
        );
      }

      if (
        selectedDocument?.file_id === document.file_id
      ) {
        setSelectedDocument(null);
        setMessages([]);
        setActivePage("dashboard");
      }

      if (
        previewDocument?.file_id === document.file_id
      ) {
        closePDFPreview();
      }

      await fetchDocuments();

      alert("Document deleted successfully!");

    } catch (error) {
      alert(error.message);
    }
  }

  // OPEN AUTHENTICATED PDF PREVIEW
  async function openPDFPreview(document) {
    setPreviewDocument(document);
    setPreviewUrl(null);
    setPreviewError("");
    setPreviewLoading(true);

    try {
      const response = await authenticatedFetch(
        `${API_URL}/documents/${document.file_id}/preview`
      );

      if (!response.ok) {
        const data = await response.json().catch(() => ({}));

        throw new Error(
          data.detail || "Could not load PDF preview."
        );
      }

      const blob = await response.blob();

      const objectUrl = URL.createObjectURL(blob);

      setPreviewUrl(objectUrl);

    } catch (error) {
      setPreviewError(error.message);
    } finally {
      setPreviewLoading(false);
    }
  }

  // CLOSE PDF PREVIEW
  function closePDFPreview() {
    setPreviewDocument(null);
    setPreviewUrl(null);
    setPreviewError("");
    setPreviewLoading(false);
  }

  // FORMAT DATE
  function formatDate(date) {
    if (!date) return "N/A";

    return new Date(date).toLocaleDateString("en-IN", {
      day: "2-digit",
      month: "short",
      year: "numeric",
    });
  }

  const filteredDocuments = documents.filter((document) =>
    document.filename
      .toLowerCase()
      .includes(searchTerm.toLowerCase())
  );

  return (
    <div className="app-layout">

      {/* SIDEBAR */}

      <aside className={`sidebar ${sidebarOpen ? "sidebar-open" : ""}`}>

        <div className="brand">
          <div className="brand-icon">
            <Bot size={25} />
          </div>

          <div>
            <h2>DocuMind</h2>
            <span>AI Intelligence</span>
          </div>

          <button
            className="mobile-close"
            onClick={() => setSidebarOpen(false)}
          >
            <X size={20} />
          </button>
        </div>

        <div className="sidebar-section">
          <p className="sidebar-label">MAIN MENU</p>

          <button
            className={`nav-item ${
              activePage === "dashboard" ? "active" : ""
            }`}
            onClick={() => {
              setActivePage("dashboard");
              setSidebarOpen(false);
            }}
          >
            <LayoutDashboard size={19} />
            <span>Dashboard</span>
          </button>

          <button
            className={`nav-item ${
              activePage === "documents" ? "active" : ""
            }`}
            onClick={() => {
              setActivePage("documents");
              setSidebarOpen(false);
            }}
          >
            <FileText size={19} />
            <span>My Documents</span>

            <span className="nav-count">
              {documents.length}
            </span>
          </button>

          <button
            className={`nav-item ${
              activePage === "chat" ? "active" : ""
            }`}
            onClick={() => {
              setActivePage("chat");
              setSidebarOpen(false);
            }}
          >
            <MessageSquare size={19} />
            <span>AI Assistant</span>
          </button>
        </div>

        <div className="sidebar-bottom">

          <div className="ai-card">
            <div className="ai-card-icon">
              <Sparkles size={18} />
            </div>

            <h3>AI Powered</h3>

            <p>
              Ask questions and get intelligent answers from your documents.
            </p>
          </div>

          <div className="sidebar-footer">
            <div className="status-dot"></div>
            <span>Document Intelligence System</span>
          </div>

        </div>

      </aside>

      {sidebarOpen && (
        <div
          className="sidebar-overlay"
          onClick={() => setSidebarOpen(false)}
        ></div>
      )}

      {/* MAIN CONTENT */}

      <main className="main-content">

        {/* TOPBAR */}

        <header className="topbar">

          <button
            className="menu-button"
            onClick={() => setSidebarOpen(true)}
          >
            <Menu size={22} />
          </button>

          <div className="breadcrumb">
            <span>Workspace</span>
            <span className="breadcrumb-divider">/</span>

            <strong>
              {activePage === "dashboard"
                ? "Dashboard"
                : activePage === "documents"
                ? "My Documents"
                : "AI Assistant"}
            </strong>
          </div>

          <div className="topbar-right">
            <div className="user-avatar">AI</div>

            <div className="user-info">
              <strong>Workspace</strong>
              <span>Personal Account</span>
            </div>
          </div>

        </header>

        {/* DASHBOARD */}

        {activePage === "dashboard" && (

          <section className="page-container">

            <div className="welcome-section">

              <div>
                <p className="eyebrow">YOUR AI WORKSPACE</p>

                <h1>Document Intelligence Dashboard</h1>

                <p className="welcome-description">
                  Upload your documents and let AI help you understand them.
                </p>
              </div>

              <button
                className="primary-button"
                onClick={() => fileInputRef.current?.click()}
                disabled={uploading}
              >
                {uploading ? (
                  <LoaderCircle className="spin" size={18} />
                ) : (
                  <Plus size={19} />
                )}

                {uploading ? "Uploading..." : "Upload Document"}
              </button>

            </div>

            {/* STATISTICS */}

            <div className="stats-grid">

              <div className="stat-card">
                <div className="stat-icon purple">
                  <FileText size={23} />
                </div>

                <div>
                  <p>Total Documents</p>
                  <h2>{documents.length}</h2>
                </div>
              </div>

              <div className="stat-card">
                <div className="stat-icon blue">
                  <FileUp size={23} />
                </div>

                <div>
                  <p>Total Pages</p>

                  <h2>
                    {documents.reduce(
                      (total, doc) =>
                        total + (doc.total_pages || 0),
                      0
                    )}
                  </h2>
                </div>
              </div>

              <div className="stat-card">
                <div className="stat-icon green">
                  <Sparkles size={23} />
                </div>

                <div>
                  <p>Total Text Chunks</p>

                  <h2>
                    {documents.reduce(
                      (total, doc) =>
                        total + (doc.total_chunks || 0),
                      0
                    )}
                  </h2>
                </div>
              </div>

            </div>
     <PrivacyNotice />
            {/* UPLOAD AREA */}

            <div className="upload-section">

              <div className="section-heading">
                <div>
                  <h2>Upload a Document</h2>
                  <p>Start by uploading a PDF document.</p>
                </div>
              </div>

              <div
                className="upload-box"
                onClick={() => fileInputRef.current?.click()}
              >

                <div className="upload-icon">
                  {uploading ? (
                    <LoaderCircle className="spin" size={34} />
                  ) : (
                    <UploadCloud size={34} />
                  )}
                </div>

                <h3>
                  {uploading
                    ? "Processing your document..."
                    : "Drop your PDF here or browse"}
                </h3>

                <p>
                  PDF files only · Maximum file size 20 MB
                </p>

                <button
                  className="secondary-button"
                  disabled={uploading}
                  onClick={(event) => {
                    event.stopPropagation();
                    fileInputRef.current?.click();
                  }}
                >
                  Select PDF File
                </button>

              </div>

            </div>

            {/* RECENT DOCUMENTS */}

            <div className="documents-section">

              <div className="section-heading">

                <div>
                  <h2>Recent Documents</h2>
                  <p>Your recently uploaded documents.</p>
                </div>

                <button
                  className="text-button"
                  onClick={() => setActivePage("documents")}
                >
                  View All
                </button>

              </div>

              <DocumentTable
                documents={documents.slice(0, 5)}
                loading={loading}
                onSelect={selectDocument}
                onPreview={openPDFPreview}
                onDelete={deleteDocument}
                formatDate={formatDate}
              />

            </div>

          </section>

        )}

        {/* DOCUMENTS PAGE */}

        {activePage === "documents" && (

          <section className="page-container">

            <div className="welcome-section">

              <div>
                <p className="eyebrow">DOCUMENT LIBRARY</p>

                <h1>My Documents</h1>

                <p className="welcome-description">
                  Manage and interact with your uploaded PDF documents.
                </p>
              </div>

              <button
                className="primary-button"
                onClick={() => fileInputRef.current?.click()}
                disabled={uploading}
              >
                <Plus size={19} />
                Upload Document
              </button>

            </div>

            <div className="document-toolbar">

              <div className="search-box">
                <Search size={19} />

                <input
                  type="text"
                  placeholder="Search documents..."
                  value={searchTerm}
                  onChange={(event) =>
                    setSearchTerm(event.target.value)
                  }
                />
              </div>

              <button
                className="icon-button"
                onClick={fetchDocuments}
                title="Refresh documents"
              >
                <RefreshCw size={19} />
              </button>

            </div>

            <DocumentTable
              documents={filteredDocuments}
              loading={loading}
              onSelect={selectDocument}
              onPreview={openPDFPreview}
              onDelete={deleteDocument}
              formatDate={formatDate}
            />

          </section>

        )}

        {/* AI CHAT PAGE */}

        {activePage === "chat" && (

          <section className="chat-page">

            <div className="chat-heading">

              <div>
                <p className="eyebrow">AI DOCUMENT ASSISTANT</p>
                <h1>Chat with your Documents</h1>
                <p>Ask questions and get answers from your PDFs.</p>
              </div>

            </div>

            {!selectedDocument ? (

              <div className="empty-chat">

                <div className="empty-chat-icon">
                  <MessageSquare size={35} />
                </div>

                <h2>Select a Document</h2>

                <p>
                  Choose a document from your library to start asking questions.
                </p>

                <button
                  className="primary-button"
                  onClick={() => setActivePage("documents")}
                >
                  Browse Documents
                </button>

              </div>

            ) : (

              <div className="chat-container">

                <div className="chat-document-bar">

                  <div className="chat-document-icon">
                    <FileText size={22} />
                  </div>

                  <div>
                    <strong>{selectedDocument.filename}</strong>

                    <span>
                      {selectedDocument.total_pages || 0} Pages
                    </span>
                  </div>

                  <div className="connected-badge">
                    <span></span>
                    Connected
                  </div>

                </div>

                <div className="chat-messages">

                  {messages.length === 0 && (
                    <div className="chat-welcome">

                      <div className="chat-welcome-icon">
                        <Bot size={32} />
                      </div>

                      <h2>How can I help you?</h2>

                      <p>
                        Ask anything about your selected document.
                      </p>

                    </div>
                  )}

                  {messages.map((message, index) => (

                    <div
                      key={index}
                      className={`message-row ${message.role}`}
                    >

                      <div className="message-avatar">
                        {message.role === "assistant" ? (
                          <Bot size={19} />
                        ) : (
                          "U"
                        )}
                      </div>

                      <div className="message-content">

                        <div className="message-name">
                          {message.role === "assistant"
                            ? "AI Assistant"
                            : "You"}
                        </div>

                        <div className="message-bubble">
                          {message.content}
                        </div>

                        {message.source_pages?.length > 0 && (
                          <div className="source-pages">
                            <FileText size={14} />
                            Source pages: {message.source_pages.join(", ")}
                          </div>
                        )}

                      </div>

                    </div>

                  ))}

                  {questionLoading && (
                    <div className="message-row assistant">

                      <div className="message-avatar">
                        <Bot size={19} />
                      </div>

                      <div className="message-content">

                        <div className="message-name">
                          AI Assistant
                        </div>

                        <div className="message-bubble typing">
                          <LoaderCircle className="spin" size={18} />
                          Thinking...
                        </div>

                      </div>

                    </div>
                  )}

                  <div ref={chatEndRef}></div>

                </div>

                <form
                  className="chat-input-area"
                  onSubmit={sendQuestion}
                >

                  <input
                    type="text"
                    placeholder="Ask a question about your document..."
                    value={question}
                    onChange={(event) =>
                      setQuestion(event.target.value)
                    }
                    disabled={questionLoading}
                  />

                  <button
                    type="submit"
                    className="send-button"
                    disabled={!question.trim() || questionLoading}
                  >
                    <Send size={19} />
                  </button>

                </form>

                <p className="chat-disclaimer">
                  AI responses are generated using your document content.
                </p>

              </div>

            )}

          </section>

        )}

      </main>

      {/* HIDDEN FILE INPUT */}

      <input
        ref={fileInputRef}
        type="file"
        accept=".pdf,application/pdf"
        hidden
        onChange={uploadPDF}
      />

      {/* PDF PREVIEW MODAL */}

      {previewDocument && (

        <div
          className="pdf-preview-overlay"
          onClick={closePDFPreview}
        >

          <div
            className="pdf-preview-modal"
            onClick={(event) => event.stopPropagation()}
          >

            <div className="pdf-preview-header">

              <div className="pdf-preview-title">

                <div className="pdf-preview-icon">
                  <FileText size={21} />
                </div>

                <div>
                  <h2>{previewDocument.filename}</h2>
                  <span>PDF Document Preview</span>
                </div>

              </div>

              <div className="pdf-preview-actions">

                {previewUrl && (
                  <a
                    href={previewUrl}
                    target="_blank"
                    rel="noreferrer"
                    className="preview-open-button"
                    title="Open PDF in new tab"
                  >
                    <ExternalLink size={17} />
                    <span>Open in New Tab</span>
                  </a>
                )}

                <button
                  className="preview-close-button"
                  onClick={closePDFPreview}
                  title="Close preview"
                >
                  <X size={21} />
                </button>

              </div>

            </div>

            <div className="pdf-preview-body">

              {previewLoading && (
                <div className="table-empty">
                  <LoaderCircle className="spin" size={30} />
                  <p>Loading PDF preview...</p>
                </div>
              )}

              {previewError && (
                <div className="table-empty">
                  <FileText size={30} />
                  <h3>Preview unavailable</h3>
                  <p>{previewError}</p>
                </div>
              )}

              {previewUrl && !previewLoading && (
                <iframe
                  key={previewDocument.file_id}
                  src={previewUrl}
                  title={`Preview of ${previewDocument.filename}`}
                  className="pdf-preview-frame"
                />
              )}

            </div>

          </div>

        </div>

      )}

    </div>
  );
}


// DOCUMENT TABLE COMPONENT

function DocumentTable({
  documents,
  loading,
  onSelect,
  onPreview,
  onDelete,
  formatDate,
}) {

  if (loading) {
    return (
      <div className="table-empty">
        <LoaderCircle className="spin" size={28} />
        <p>Loading documents...</p>
      </div>
    );
  }

  if (documents.length === 0) {
    return (
      <div className="table-empty">
        <FileText size={32} />
        <h3>No documents found</h3>
        <p>Upload your first PDF document to get started.</p>
      </div>
    );
  }

  return (

    <div className="document-table-wrapper">

      <table className="document-table">

        <thead>
          <tr>
            <th>DOCUMENT NAME</th>
            <th>PAGES</th>
            <th>CHUNKS</th>
            <th>UPLOAD DATE</th>
            <th>ACTIONS</th>
          </tr>
        </thead>

        <tbody>

          {documents.map((document) => (

            <tr key={document.file_id}>

              <td>

                <div className="document-name-cell">

                  <div className="pdf-icon">
                    <FileText size={20} />
                  </div>

                  <div>
                    <strong>{document.filename}</strong>
                    <span>PDF Document</span>
                  </div>

                </div>

              </td>

              <td>{document.total_pages || 0}</td>

              <td>{document.total_chunks || 0}</td>

              <td>{formatDate(document.created_at)}</td>

              <td>

                <div className="table-actions">

                  <button
                    className="action-button preview-action"
                    onClick={() => onPreview(document)}
                    title="Preview PDF"
                  >
                    <Eye size={17} />
                  </button>

                  <button
                    className="action-button open-action"
                    onClick={() => onSelect(document)}
                    title="Chat with document"
                  >
                    <MessageSquare size={17} />
                  </button>

                  <button
                    className="action-button delete-action"
                    onClick={() => onDelete(document)}
                    title="Delete document"
                  >
                    <Trash2 size={17} />
                  </button>

                </div>

              </td>

            </tr>

          ))}

        </tbody>

      </table>

    </div>

  );
}

export default App;