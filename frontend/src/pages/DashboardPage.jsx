import { useEffect, useState } from 'react';
import { api } from '../api/client';

export default function DashboardPage() {
  const [balance, setBalance] = useState(null);
  const [papers, setPapers] = useState([]);
  const [selectedId, setSelectedId] = useState('');
  const [question, setQuestion] = useState('');
  const [result, setResult] = useState(null);
  const [summary, setSummary] = useState('');
  const [error, setError] = useState('');
  const [loading, setLoading] = useState(false);

  async function loadInitial() {
    try {
      const [bal, pap] = await Promise.all([api.getBalance(), api.listPapers()]);
      setBalance(bal.balance);
      setPapers(pap.papers || []);
      if (pap.papers?.length && !selectedId) {
        setSelectedId(String(pap.papers[0].id));
      }
    } catch (err) {
      setError(err.message);
    }
  }

  useEffect(() => {
    loadInitial();
  }, []);

  async function handleUpload(e) {
    const file = e.target.files?.[0];
    if (!file) return;
    setError('');
    setLoading(true);
    try {
      const doc = await api.uploadPaper(file);
      await loadInitial();
      setSelectedId(String(doc.id));
    } catch (err) {
      setError(err.message);
    } finally {
      setLoading(false);
      e.target.value = '';
    }
  }

  async function handleAsk(e) {
    e.preventDefault();
    if (!selectedId) return;
    setError('');
    setResult(null);
    setLoading(true);
    try {
      const data = await api.askPaper(selectedId, question.trim());
      setBalance(data.balance);
      setResult(data);
    } catch (err) {
      setError(err.message);
    } finally {
      setLoading(false);
    }
  }

  async function handleSummarize() {
    if (!selectedId) return;
    setError('');
    setSummary('');
    setLoading(true);
    try {
      const data = await api.summarizePaper(selectedId);
      setBalance(data.balance);
      setSummary(data.summary);
    } catch (err) {
      setError(err.message);
    } finally {
      setLoading(false);
    }
  }

  return (
    <>
      {error && <div className="error-box">{error}</div>}

      <div className="card">
        <div className="row" style={{ alignItems: 'center' }}>
          <div>Credits: <strong>{balance === null ? '...' : balance}</strong></div>
          <div>
            <label htmlFor="pdfUpload">Upload PDF</label>
            <input id="pdfUpload" type="file" accept=".pdf" onChange={handleUpload} disabled={loading} />
          </div>
        </div>
      </div>

      <div className="card">
        <h2 className="card-title">Ask Research Paper</h2>

        <div className="form-group">
          <label htmlFor="paperSelect">Paper</label>
          <select
            id="paperSelect"
            value={selectedId}
            onChange={(e) => setSelectedId(e.target.value)}
            disabled={!papers.length}
          >
            {papers.length === 0 && <option value="">No papers uploaded</option>}
            {papers.map((p) => (
              <option key={p.id} value={p.id}>
                {p.title} ({p.num_pages} pages)
              </option>
            ))}
          </select>
        </div>

        <form onSubmit={handleAsk} className="row">
          <div>
            <label htmlFor="questionInput">Question (1 credit)</label>
            <input
              id="questionInput"
              type="text"
              value={question}
              onChange={(e) => setQuestion(e.target.value)}
              minLength={3}
              maxLength={500}
              required
            />
          </div>
          <button type="submit" disabled={loading || !selectedId}>
            {loading ? 'Working...' : 'Ask'}
          </button>
          <button
            type="button"
            className="secondary"
            onClick={handleSummarize}
            disabled={loading || !selectedId}
          >
            Summarize
          </button>
        </form>

        {result && (
          <div className="answer-box">
            <div><strong>Answer:</strong> {result.answer}</div>
            <div className="meta"><strong>Source:</strong> {result.source_hint}</div>
          </div>
        )}

        {summary && (
          <div className="answer-box">
            <div><strong>Summary:</strong></div>
            <div>{summary}</div>
          </div>
        )}
      </div>
    </>
  );
}
