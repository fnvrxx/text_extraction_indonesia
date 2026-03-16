import React, { useState, useEffect } from 'react';
import FileUpload from './components/FileUpload';
import ProcessingOptions from './components/ProcessingOptions';
import ProgressBar from './components/ProgressBar';
import ResultPreview from './components/ResultPreview';
import { uploadFile, processJob, getJobStatus, downloadResult, getPreview } from './services/api';
import './App.css';

function App() {
    const [selectedFile, setSelectedFile] = useState(null);
    const [jobId, setJobId] = useState(null);
    const [status, setStatus] = useState(null);
    const [progress, setProgress] = useState(0);
    const [isProcessing, setIsProcessing] = useState(false);
    const [error, setError] = useState(null);
    const [result, setResult] = useState(null);
    const [previewData, setPreviewData] = useState(null);
    const [isLoadingPreview, setIsLoadingPreview] = useState(false);

    const [options, setOptions] = useState({
        enhance_images: true,
        use_yolo: true,
        force_ocr: false,
        use_both_ocr: false
    });

    // Poll job status
    useEffect(() => {
        if (!jobId || !isProcessing) return;

        console.log('Starting status polling for job:', jobId);

        const interval = setInterval(async () => {
            try {
                const statusData = await getJobStatus(jobId);
                console.log('Status update:', statusData);

                setStatus(statusData.status);
                setProgress(statusData.progress);

                if (statusData.status === 'completed') {
                    console.log('Job completed!', statusData.result);
                    setIsProcessing(false);
                    setResult(statusData.result);
                    clearInterval(interval);
                    setIsLoadingPreview(true);
                    getPreview(statusData.job_id || jobId)
                        .then(data => setPreviewData(data))
                        .catch(err => console.warn('Preview unavailable:', err))
                        .finally(() => setIsLoadingPreview(false));
                } else if (statusData.status === 'failed') {
                    console.error('Job failed:', statusData.error);
                    setIsProcessing(false);
                    setError(statusData.error || 'Processing failed');
                    clearInterval(interval);
                }
            } catch (err) {
                console.error('Status check failed:', err);
            }
        }, 2000);

        return () => {
            console.log('Cleaning up status polling');
            clearInterval(interval);
        };
    }, [jobId, isProcessing]);

    const handleFileSelect = async (file) => {
        setSelectedFile(file);
        setError(null);
        setResult(null);
        setJobId(null);
        setProgress(0);
    };

    const handleProcess = async () => {
        if (!selectedFile) return;

        try {
            setIsProcessing(true);
            setError(null);
            setProgress(0);
            setStatus(null);

            console.log('Starting upload...', selectedFile.name);

            // Upload file
            const uploadResponse = await uploadFile(selectedFile);
            console.log('Upload response:', uploadResponse);

            if (!uploadResponse.success || !uploadResponse.job_id) {
                throw new Error('Upload failed: No job ID returned');
            }

            setJobId(uploadResponse.job_id);
            console.log('Job ID set:', uploadResponse.job_id);

            // Start processing
            console.log('Starting processing with options:', options);
            const processResponse = await processJob(uploadResponse.job_id, options);
            console.log('Process response:', processResponse);

            setStatus('processing');
            console.log('Status polling will start...');
        } catch (err) {
            console.error('Process error:', err);
            const errorMessage = err.response?.data?.detail || err.message || 'Upload failed';
            console.error('Error message:', errorMessage);
            setError(errorMessage);
            setIsProcessing(false);
        }
    };

    const handleDownload = () => {
        if (jobId) {
            downloadResult(jobId);
        }
    };

    const handleReset = () => {
        setSelectedFile(null);
        setJobId(null);
        setStatus(null);
        setProgress(0);
        setIsProcessing(false);
        setError(null);
        setResult(null);
        setPreviewData(null);
        setIsLoadingPreview(false);
    };

    return (
        <div className="app">
            <div className="container">
                <header className="header">
                    <div className="logo">
                        <svg className="logo-icon" viewBox="0 0 24 24" fill="none" stroke="currentColor">
                            <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M9 12h6m-6 4h6m2 5H7a2 2 0 01-2-2V5a2 2 0 012-2h5.586a1 1 0 01.707.293l5.414 5.414a1 1 0 01.293.707V19a2 2 0 01-2 2z" />
                        </svg>
                        <h1>OCR + YOLO Document Extraction</h1>
                    </div>
                    <p className="subtitle">Extract data from PDF, Excel, and Word documents with AI-powered OCR</p>
                </header>

                <main className="main-content">
                    {!selectedFile && !result && (
                        <FileUpload onFileSelect={handleFileSelect} isProcessing={isProcessing} />
                    )}

                    {selectedFile && !result && (
                        <div className="file-selected">
                            <div className="file-info">
                                <svg className="file-icon" viewBox="0 0 24 24" fill="none" stroke="currentColor">
                                    <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M9 12h6m-6 4h6m2 5H7a2 2 0 01-2-2V5a2 2 0 012-2h5.586a1 1 0 01.707.293l5.414 5.414a1 1 0 01.293.707V19a2 2 0 01-2 2z" />
                                </svg>
                                <div>
                                    <p className="file-name">{selectedFile.name}</p>
                                    <p className="file-size">{(selectedFile.size / 1024 / 1024).toFixed(2)} MB</p>
                                </div>
                            </div>

                            {!isProcessing && (
                                <>
                                    <ProcessingOptions
                                        options={options}
                                        setOptions={setOptions}
                                        disabled={isProcessing}
                                    />

                                    <div className="action-buttons">
                                        <button className="btn btn-secondary" onClick={handleReset}>
                                            Cancel
                                        </button>
                                        <button className="btn btn-primary" onClick={handleProcess}>
                                            Start Extraction
                                        </button>
                                    </div>
                                </>
                            )}

                            {isProcessing && (
                                <ProgressBar
                                    progress={progress}
                                    status={status}
                                    message={status === 'processing' ? 'Processing document...' : 'Uploading...'}
                                />
                            )}

                            {error && (
                                <div className="error-message">
                                    <svg className="error-icon" viewBox="0 0 24 24" fill="none" stroke="currentColor">
                                        <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M12 8v4m0 4h.01M21 12a9 9 0 11-18 0 9 9 0 0118 0z" />
                                    </svg>
                                    <p>{error}</p>
                                </div>
                            )}
                        </div>
                    )}

                    {result && (
                        <div className="result-container">
                            <div className="success-message">
                                <svg className="success-icon" viewBox="0 0 24 24" fill="none" stroke="currentColor">
                                    <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M9 12l2 2 4-4m6 2a9 9 0 11-18 0 9 9 0 0118 0z" />
                                </svg>
                                <h2>Extraction Complete!</h2>
                                <p>Your document has been processed successfully</p>
                            </div>

                            <div className="result-info">
                                <div className="info-card">
                                    <span className="info-label">File Type</span>
                                    <span className="info-value">{result.file_type.toUpperCase()}</span>
                                </div>
                                <div className="info-card">
                                    <span className="info-label">Processing Time</span>
                                    <span className="info-value">{result.processing_time?.toFixed(2)}s</span>
                                </div>
                                {result.total_pages && (
                                    <div className="info-card">
                                        <span className="info-label">Pages Processed</span>
                                        <span className="info-value">{result.total_pages}</span>
                                    </div>
                                )}
                            </div>

                            <ResultPreview previewData={previewData} isLoading={isLoadingPreview} />

                            <div className="action-buttons">
                                <button className="btn btn-secondary" onClick={handleReset}>
                                    Process Another File
                                </button>
                                <button className="btn btn-success" onClick={handleDownload}>
                                    <svg className="btn-icon" viewBox="0 0 24 24" fill="none" stroke="currentColor">
                                        <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M4 16v1a3 3 0 003 3h10a3 3 0 003-3v-1m-4-4l-4 4m0 0l-4-4m4 4V4" />
                                    </svg>
                                    Download Excel
                                </button>
                            </div>
                        </div>
                    )}
                </main>

                <footer className="footer">
                    <p>Powered by OCR (Tesseract + EasyOCR) and YOLOv11</p>
                    <p>Optimized for low-light document photos</p>
                </footer>
            </div>
        </div>
    );
}

export default App;
