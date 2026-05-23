import React, { useState } from 'react';
import axios from 'axios';

function App() {
  const [role, setRole] = useState('AI/ML Engineer');
  const [file, setFile] = useState(null);
  const [message, setMessage] = useState('');
  const [question, setQuestion] = useState(''); // New state for the AI question
  const [loading, setLoading] = useState(false);

  const handleFileChange = (e) => {
    setFile(e.target.files[0]);
  };

  const handleStartInterview = async () => {
    if (!file) {
      setMessage('Please select a resume PDF first.');
      return;
    }

    const formData = new FormData();
    formData.append('role', role);
    formData.append('file', file);

    setLoading(true);
    setMessage('Reading resume and generating question...');
    setQuestion('');

    try {
      const response = await axios.post('http://localhost:8000/api/upload-resume', formData, {
        headers: { 'Content-Type': 'multipart/form-data' }
      });
      
      setMessage(`Success! Candidate context loaded.`);
      // THIS is where we grab the question from your backend!
      setQuestion(response.data.question); 
      
    } catch (error) {
      setMessage('Upload failed. Check console for details.');
      console.error(error);
    } finally {
      setLoading(false);
    }
  };

  return (
    <div className="min-h-screen bg-gray-100 flex flex-col items-center pt-20 p-4">
      <h1 className="text-4xl font-extrabold text-slate-800 mb-8 tracking-tight">
        PG-AGI Interview Portal
      </h1>

      <div className="bg-white p-8 rounded-xl shadow-lg w-full max-w-lg flex flex-col gap-5 border border-slate-200">
        <div>
          <label className="block text-sm font-semibold text-slate-700 mb-1">Select Role</label>
          <select
            value={role}
            onChange={(e) => setRole(e.target.value)}
            className="block w-full border border-slate-300 rounded-lg p-2.5 bg-slate-50 focus:ring-blue-500 focus:border-blue-500"
          >
            <option>AI/ML Engineer</option>
            <option>Backend Engineer</option>
            <option>Frontend Engineer</option>
          </select>
        </div>

        <div>
          <label className="block text-sm font-semibold text-slate-700 mb-1">Upload Resume (PDF)</label>
          <input
            type="file"
            accept=".pdf"
            onChange={handleFileChange}
            className="block w-full text-sm text-slate-500 file:mr-4 file:py-2.5 file:px-4 file:rounded-lg file:border-0 file:text-sm file:font-semibold file:bg-blue-50 file:text-blue-700 hover:file:bg-blue-100"
          />
        </div>

        <button
          onClick={handleStartInterview}
          disabled={loading}
          className="mt-2 bg-blue-600 text-white font-bold py-3 px-4 rounded-lg hover:bg-blue-700 transition-colors disabled:bg-blue-300 shadow-sm"
        >
          {loading ? 'Processing AI Pipeline...' : 'Start Interview'}
        </button>

        {message && (
          <div className="text-center text-slate-600 font-medium text-sm mt-2">
            {message}
          </div>
        )}

        {/* The AI Question Box */}
        {question && (
          <div className="mt-4 p-5 border-l-4 border-blue-500 bg-blue-50 rounded-r-lg shadow-sm">
            <h3 className="font-bold text-blue-900 mb-2 flex items-center gap-2">
              🤖 AI Interviewer:
            </h3>
            <p className="text-slate-800 leading-relaxed">{question}</p>
          </div>
        )}
      </div>
    </div>
  );
}

export default App;
