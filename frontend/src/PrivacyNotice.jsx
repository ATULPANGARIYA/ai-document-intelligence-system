import { ShieldCheck, LockKeyhole, BrainCircuit, Trash2 } from "lucide-react";
import "./PrivacyNotice.css";

function PrivacyNotice() {
  return (
    <section className="privacy-notice">
      <div className="privacy-notice-heading">
        <div className="privacy-notice-icon">
          <ShieldCheck size={23} />
        </div>

        <div>
          <h2>Your Privacy Matters</h2>
          <p>Understand how DocuMind handles your documents and data.</p>
        </div>
      </div>

      <div className="privacy-notice-grid">

        <div className="privacy-notice-item">
          <LockKeyhole size={20} />
          <div>
            <h3>Private Storage</h3>
            <p>
              Uploaded PDFs are stored in private cloud storage.
              Documents are associated with your account.
            </p>
          </div>
        </div>

        <div className="privacy-notice-item">
          <BrainCircuit size={20} />
          <div>
            <h3>AI Processing</h3>
            <p>
              Relevant document content is sent to Google's Gemini API
              to generate answers to your questions.
            </p>
          </div>
        </div>

        <div className="privacy-notice-item">
          <ShieldCheck size={20} />
          <div>
            <h3>Account Isolation</h3>
            <p>
              Access controls restrict documents to their respective
              authenticated users.
            </p>
          </div>
        </div>

        <div className="privacy-notice-item">
          <Trash2 size={20} />
          <div>
            <h3>Document Deletion</h3>
            <p>
              You can delete your uploaded documents and their
              associated application records.
            </p>
          </div>
        </div>

      </div>

      <p className="privacy-notice-footer">
        Please avoid uploading highly sensitive personal or confidential
        information. Third-party AI processing is subject to Google's
        applicable data handling and privacy terms.
      </p>
    </section>
  );
}

export default PrivacyNotice;