import { useRef, useState } from "react";
import { api } from "../api/client";
import { useAsync } from "../hooks/useAsync";
import DocumentRow from "../components/DocumentRow";

export default function Intake() {
  const { data: documents, error, loading, reload } = useAsync(() => api.listDocuments(), []);
  const [dragging, setDragging] = useState(false);
  const [uploading, setUploading] = useState(false);
  const [uploadError, setUploadError] = useState(null);
  const inputRef = useRef(null);

  async function handleFiles(fileList) {
    const files = Array.from(fileList);
    if (files.length === 0) return;
    setUploading(true);
    setUploadError(null);
    try {
      for (const file of files) {
        await api.uploadDocument(file);
      }
      reload();
    } catch (err) {
      setUploadError(err.message || String(err));
    } finally {
      setUploading(false);
    }
  }

  return (
    <section>
      <div className="topbar">
        <div>
          <h1>Document intake</h1>
          <p className="desc">
            Drop documents in — the pipeline classifies, extracts, and routes them automatically
          </p>
        </div>
      </div>

      {uploadError && <div className="error-banner">Upload failed: {uploadError}</div>}

      <div className="panel">
        <div
          className={`dropzone ${dragging ? "dragging" : ""}`}
          onDragOver={(e) => {
            e.preventDefault();
            setDragging(true);
          }}
          onDragLeave={() => setDragging(false)}
          onDrop={(e) => {
            e.preventDefault();
            setDragging(false);
            handleFiles(e.dataTransfer.files);
          }}
        >
          <div style={{ fontSize: "26px", marginBottom: "8px" }}>⇪</div>
          <div style={{ fontWeight: 650, marginBottom: "4px" }}>
            {uploading ? "Processing…" : "Drag files here or click to upload"}
          </div>
          <div style={{ color: "var(--text-muted)", fontSize: "12px" }}>
            PDF, JPG, PNG — invoices, receipts, IDs, permits, waybills
          </div>
          <button className="btn primary" style={{ marginTop: "14px" }} onClick={() => inputRef.current?.click()} disabled={uploading}>
            Select files
          </button>
          <input
            ref={inputRef}
            type="file"
            accept=".pdf,.png,.jpg,.jpeg"
            multiple
            style={{ display: "none" }}
            onChange={(e) => handleFiles(e.target.files)}
          />
        </div>
      </div>

      <div className="panel">
        <div className="panel-head">
          <h2>Recently processed</h2>
          <span className="hint">{documents?.length ?? 0} documents</span>
        </div>
        <div className="table-scroll">
          {error && <div className="error-banner" style={{ margin: "18px" }}>Could not load documents: {error}</div>}
          {loading && !documents && <div className="empty-state">Loading…</div>}
          {documents && documents.length === 0 && (
            <div className="empty-state">No documents processed yet — upload one above.</div>
          )}
          {documents && documents.length > 0 && (
            <table>
              <thead>
                <tr>
                  <th>Document</th>
                  <th>Type</th>
                  <th>OCR confidence</th>
                  <th>Extracted fields</th>
                  <th>Status</th>
                  <th></th>
                </tr>
              </thead>
              <tbody>
                {documents.map((doc) => (
                  <DocumentRow key={doc.id} doc={doc} />
                ))}
              </tbody>
            </table>
          )}
        </div>
      </div>
    </section>
  );
}
