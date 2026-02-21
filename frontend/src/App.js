import React, { useState } from 'react';
import { ToastContainer, toast } from 'react-toastify';
import 'react-toastify/dist/ReactToastify.css';
import './App.css';
import InputForm from './components/InputForm';
import TestCaseList from './components/TestCaseList';
import ExportPanel from './components/ExportPanel';
import ConfigurationPanel, { getDefaultConfig } from './components/ConfigurationPanel';
import apiService from './services/api';

// API Base URL for job status polling
const API_BASE_URL = process.env.REACT_APP_API_URL || 'http://localhost:8000/api/v1';

function App() {
  const [testCases, setTestCases] = useState([]);
  const [sessionId, setSessionId] = useState(null);
  const [loading, setLoading] = useState(false);
  const [metadata, setMetadata] = useState({});
  const [config, setConfig] = useState(getDefaultConfig());
  const [processingStatus, setProcessingStatus] = useState('');

  // Enhanced job status polling with timeout and better error handling
  const pollJobStatus = async (jobId, currentSessionId) => {
    let pollCount = 0;
    const maxPolls = 360; // 30 minutes maximum (360 * 5 seconds)
    
    const pollInterval = setInterval(async () => {
      try {
        pollCount++;
        
        // Stop polling after maximum time
        if (pollCount > maxPolls) {
          clearInterval(pollInterval);
          setLoading(false);
          setProcessingStatus('');
          toast.error('Processing timeout - please try again or contact support');
          return;
        }
        
        // Poll job status endpoint
        const response = await fetch(`${API_BASE_URL}/job/${jobId}`);
        const data = await response.json();
        
        // Update processing status based on job state
        if (data.status === 'queued') {
          setProcessingStatus('Job queued, waiting for available worker...');
        } else if (data.status === 'started') {
          setProcessingStatus('Processing test cases... This may take several minutes.');
        } else if (data.status === 'finished') {
          // Job completed successfully
          clearInterval(pollInterval);
          setLoading(false);
          setProcessingStatus('');
          
          // Update state with results
          if (data.result && data.result.status === 'success') {
            setTestCases(data.result.test_cases);
            setSessionId(currentSessionId);
            setMetadata(data.result.metadata || {});
            toast.success(`Generated ${data.result.total_count} test cases successfully!`);
          } else {
            toast.error(data.result?.message || 'Test case generation completed with errors');
          }
        } else if (data.status === 'failed') {
          // Job failed
          clearInterval(pollInterval);
          setLoading(false);
          setProcessingStatus('');
          toast.error('Test case generation failed: ' + (data.error || 'Unknown error'));
        }
      } catch (error) {
        console.error('Polling error:', error);
        // Don't stop polling on network errors, just log them
      }
    }, 5000); // Poll every 5 seconds
  };

  const handleGenerate = async (inputData) => {
    setLoading(true);
    setProcessingStatus('Preparing to generate test cases...');
    
    try {
      let response;
      let uploadedSessionId;
      
      // Handle multiple files
      if (inputData.files && inputData.files.length > 0) {
        setProcessingStatus('Uploading multiple files...');
        
        // Upload all files at once using the upload-multiple endpoint
        const uploadResponse = await apiService.uploadMultipleFiles(inputData.files);
        toast.success(`${inputData.files.length} file(s) uploaded successfully`);
        uploadedSessionId = uploadResponse.session_id;
        
        // Auto-detect type from first file
        const firstFile = inputData.files[0];
        let detectedType = 'pdf'; // fallback
        if (firstFile.type.includes('pdf')) {
          detectedType = 'pdf';
        } else if (firstFile.type.includes('word') || firstFile.name.endsWith('.docx')) {
          detectedType = 'docx';
        } else if (firstFile.type.includes('image')) {
          detectedType = 'image';
        }
        
        setProcessingStatus('Queuing test case generation...');
        
        // Generate test cases from all uploaded files
        response = await apiService.generateTestCases({
          input_type: detectedType,
          session_id: uploadedSessionId,
          options: config
        });
        
      } else if (inputData.file) {
        setProcessingStatus('Uploading file...');
        
        // Single file upload
        const uploadResponse = await apiService.uploadFile(inputData.file, inputData.inputType);
        toast.success('File uploaded successfully');
        uploadedSessionId = uploadResponse.session_id;
        
        setProcessingStatus('Queuing test case generation...');
        
        // Generate test cases from uploaded file
        response = await apiService.generateTestCases({
          input_type: inputData.inputType,
          session_id: uploadedSessionId,
          options: config
        });
      } else {
        setProcessingStatus('Queuing test case generation...');
        
        // Generate from text or URL
        response = await apiService.generateTestCases({
          input_type: inputData.inputType,
          content: inputData.content,
          figma_file_key: inputData.figmaFileKey,
          options: config
        });
        uploadedSessionId = response.session_id;
      }
      
      // Check if job was queued (concurrent user support)
      if (response.status === 'queued' && response.metadata?.job_id) {
        toast.info('Job queued for processing. Please wait...');
        setProcessingStatus('Job queued, waiting for available worker...');
        
        // Start polling for job completion
        pollJobStatus(response.metadata.job_id, uploadedSessionId);
        
      } else if (response.status === 'success') {
        // Immediate processing (no queue) - backward compatibility
        setLoading(false);
        setProcessingStatus('');
        setTestCases(response.test_cases);
        setSessionId(response.session_id);
        setMetadata(response.metadata || {});
        toast.success(`Generated ${response.total_count} test cases successfully!`);
        
      } else {
        // Error response
        setLoading(false);
        setProcessingStatus('');
        toast.error(response.message || 'Failed to generate test cases');
      }
      
    } catch (error) {
      console.error('Generation error:', error);
      setLoading(false);
      setProcessingStatus('');
      toast.error(error.message || 'Failed to generate test cases');
    }
  };

  const handleExport = async (format, includeMetadata) => {
    if (!sessionId) {
      toast.error('No test cases to export');
      return;
    }

    try {
      const response = await apiService.exportTestCases(sessionId, format, includeMetadata);      
      // Trigger download
      window.open(response.download_url, '_blank');  // URL already fixed! ✅
      toast.success(`Exported ${testCases.length} test cases to ${format.toUpperCase()}`);
    } catch (error) {
      console.error('Export error:', error);
      toast.error('Failed to export test cases');
    }
  };

  const handleExportBDD = async () => {
    if (!sessionId) {
      toast.error('No test cases to export');
      return;
    }

    try {
      console.log('Exporting BDD features for session:', sessionId);
      toast.info('Preparing BDD feature files...');
      
      const response = await apiService.exportBDDFeatures(sessionId);
      
      console.log('BDD export response:', response);
      
      if (response.download_url) {
        // Trigger download - use relative URL if it starts with /api
        const downloadUrl = response.download_url.startsWith('/') 
          ? `http://localhost:8000${response.download_url}`
          : response.download_url;
        
        console.log('Downloading from:', downloadUrl);
        window.open(response.download_url, '_blank');  // URL already fixed! ✅
        toast.success(`Exported ${response.total_cases} feature files as BDD/Gherkin format!`);
      } else {
        toast.error('No download URL received');
      }
    } catch (error) {
      console.error('BDD export error:', error);
      console.error('Error response:', error.response);
      
      const errorMessage = error.response?.data?.detail || error.message || 'Failed to export BDD features';
      toast.error(errorMessage);
      
      // Show more helpful message
      if (errorMessage.includes('No BDD features available')) {
        toast.info('Try generating test cases again. BDD conversion may have failed.', {
          autoClose: 5000
        });
      }
    }
  };

  const handleExportStepDefinitions = async () => {
    if (!sessionId) {
      toast.error('No test cases to export');
      return;
    }

    try {
      console.log('Exporting step definitions for session:', sessionId);
      toast.info('Preparing Java step definition files...');
      
      const response = await apiService.exportStepDefinitions(sessionId);
      
      console.log('Step definitions export response:', response);
      
      if (response.download_url) {
        // Trigger download
        const downloadUrl = response.download_url.startsWith('/') 
          ? `http://localhost:8000${response.download_url}`
          : response.download_url;
        
        console.log('Downloading from:', downloadUrl);
        window.open(response.download_url, '_blank');  // URL already fixed! ✅        toast.success(`Exported ${response.total_cases} Java step definition files!`);
      } else {
        toast.error('No download URL received');
      }
    } catch (error) {
      console.error('Step definitions export error:', error);
      console.error('Error response:', error.response);
      
      const errorMessage = error.response?.data?.detail || error.message || 'Failed to export step definitions';
      toast.error(errorMessage);
      
      // Show more helpful message
      if (errorMessage.includes('No step definitions available')) {
        toast.info('Step definitions are generated from BDD features. Try generating test cases again.', {
          autoClose: 5000
        });
      }
    }
  };

  const handleClear = () => {
    setTestCases([]);
    setSessionId(null);
    setMetadata({});
    setProcessingStatus('');
    toast.info('Cleared test cases');
  };

  return (
    <div className="App">
      <ToastContainer position="top-right" autoClose={3000} />
      
      <header className="App-header">
        <h1>🧪 QA Test Case Generator</h1>
        <p>AI-Powered Multi-Agent System for Comprehensive Test Case Generation</p>
      </header>

      <main className="App-main">
        <div className="container">
          <ConfigurationPanel config={config} onConfigChange={setConfig} />
          <InputForm onGenerate={handleGenerate} loading={loading} />
          
          {loading && (
            <div className="loading-container">
              <div className="spinner"></div>
              <p className="loading-message">
                {processingStatus || 'Generating test cases with multi-agent system...'}
              </p>
              <p className="loading-subtext">
                {processingStatus.includes('queued') || processingStatus.includes('Queuing')
                  ? 'Your request is in queue. Processing will start shortly.'
                  : 'Processing document → Analyzing context → Generating cases → Validating'
                }
              </p>
              {processingStatus.includes('queued') && (
                <p className="loading-info" style={{ marginTop: '10px', fontSize: '13px', color: '#666' }}>
                  💡 Tip: Large documents may take 15-30 minutes. You can close this tab and come back later.
                </p>
              )}
            </div>
          )}
          
          {testCases.length > 0 && !loading && (
            <>
              <div className="stats-panel">
                <div className="stat-item">
                  <span className="stat-label">Total Test Cases</span>
                  <span className="stat-value">{testCases.length}</span>
                </div>
                <div className="stat-item">
                  <span className="stat-label">Modules/Scenarios</span>
                  <span className="stat-value">
                    {new Set(testCases.map(tc => tc.module || tc.feature)).size}
                  </span>
                </div>
                <div className="stat-item">
                  <span className="stat-label">Processing Time</span>
                  <span className="stat-value">
                    {metadata.processing_time ? 
                      `${metadata.processing_time.toFixed(1)}s` : 'N/A'}
                  </span>
                </div>
              </div>

              <ExportPanel 
                sessionId={sessionId}
                hasTestCases={testCases.length > 0}
                onExport={handleExport} 
                onExportBDD={handleExportBDD}
                onExportStepDefinitions={handleExportStepDefinitions}
                onClear={handleClear} 
              />
              <TestCaseList testCases={testCases} />
            </>
          )}
        </div>
      </main>

      <footer className="App-footer">
        <p>Powered by Ollama, ChromaDB & Multi-Agent Architecture</p>
      </footer>
    </div>
  );
}

export default App;