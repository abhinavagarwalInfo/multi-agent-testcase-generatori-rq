import React, { useState } from 'react';
import { useDropzone } from 'react-dropzone';

const InputForm = ({ onGenerate, loading }) => {
  const [inputType, setInputType] = useState('text');
  const [content, setContent] = useState('');
  const [figmaFileKey, setFigmaFileKey] = useState('');
  const [files, setFiles] = useState([]);

  const { getRootProps, getInputProps, isDragActive } = useDropzone({
    onDrop: (acceptedFiles) => {
      if (inputType === 'mixed') {
        setFiles([...files, ...acceptedFiles]);
      } else {
        setFiles(acceptedFiles.slice(0, 1));
      }
    },
    multiple: inputType === 'mixed',
    accept: {
      'application/pdf': ['.pdf'],
      'application/vnd.openxmlformats-officedocument.wordprocessingml.document': ['.docx'],
      'image/*': ['.png', '.jpg', '.jpeg'],
      'text/plain': ['.txt']
    }
  });

  const handleSubmit = (e) => {
    e.preventDefault();
    
    // Auto-detect input type from first file if using multiple files mode
    let detectedInputType = inputType;
    if (inputType === 'mixed' && files.length > 0) {
      const firstFile = files[0];
      if (firstFile.type.includes('pdf')) {
        detectedInputType = 'pdf';
      } else if (firstFile.type.includes('word') || firstFile.name.endsWith('.docx')) {
        detectedInputType = 'docx';
      } else if (firstFile.type.includes('image')) {
        detectedInputType = 'image';
      } else {
        detectedInputType = 'pdf'; // fallback
      }
    }
    
    const inputData = {
      inputType: detectedInputType,
      content,
      figmaFileKey,
      file: files.length === 1 ? files[0] : null,  // Single file
      files: files.length > 1 ? files : undefined   // Multiple files
    };

    onGenerate(inputData);
  };

  const handleClearFile = (index) => {
    if (index !== undefined) {
      setFiles(files.filter((_, i) => i !== index));
    } else {
      setFiles([]);
    }
  };

  const handleTypeChange = (type) => {
    setInputType(type);
    if (type !== 'mixed' && files.length > 1) {
      setFiles(files.slice(0, 1));
    }
  };

  return (
    <div className="input-form">
      <h2>📝 Generate Test Cases</h2>
      
      <form onSubmit={handleSubmit}>
        <div className="form-group">
          <label>Input Type:</label>
          <div className="input-type-selector">
            <button
              type="button"
              className={`input-type-btn ${inputType === 'text' ? 'active' : ''}`}
              onClick={() => handleTypeChange('text')}
            >
              📝 Text
            </button>
            <button
              type="button"
              className={`input-type-btn ${inputType === 'mixed' ? 'active' : ''}`}
              onClick={() => handleTypeChange('mixed')}
              title="Upload multiple files (PDFs, DOCXs, Images)"
            >
              📦 Multiple Files
            </button>
            <button
              type="button"
              className={`input-type-btn ${inputType === 'pdf' ? 'active' : ''}`}
              onClick={() => handleTypeChange('pdf')}
            >
              📄 PDF
            </button>
            <button
              type="button"
              className={`input-type-btn ${inputType === 'docx' ? 'active' : ''}`}
              onClick={() => handleTypeChange('docx')}
            >
              📃 DOCX
            </button>
            <button
              type="button"
              className={`input-type-btn ${inputType === 'image' ? 'active' : ''}`}
              onClick={() => handleTypeChange('image')}
            >
              🖼️ Image
            </button>
            <button
              type="button"
              className={`input-type-btn ${inputType === 'url' ? 'active' : ''}`}
              onClick={() => handleTypeChange('url')}
            >
              🔗 URL
            </button>
            <button
              type="button"
              className={`input-type-btn ${inputType === 'figma' ? 'active' : ''}`}
              onClick={() => handleTypeChange('figma')}
            >
              🎨 Figma
            </button>
          </div>
        </div>

        {inputType === 'text' && (
          <div className="form-group">
            <label>Requirements / Description:</label>
            <textarea
              value={content}
              onChange={(e) => setContent(e.target.value)}
              placeholder="Enter your requirements, PRD, or feature description here..."
              rows={10}
              required
            />
          </div>
        )}

        {inputType === 'url' && (
          <div className="form-group">
            <label>URL:</label>
            <input
              type="url"
              value={content}
              onChange={(e) => setContent(e.target.value)}
              placeholder="https://example.com/requirements"
              required
            />
          </div>
        )}

        {inputType === 'figma' && (
          <div className="form-group">
            <label>Figma File Key:</label>
            <input
              type="text"
              value={figmaFileKey}
              onChange={(e) => setFigmaFileKey(e.target.value)}
              placeholder="Figma file key from URL"
              required
            />
            <small>Extract the file key from your Figma URL: 
              https://www.figma.com/file/<strong>[FILE_KEY]</strong>/...
            </small>
          </div>
        )}

        {['pdf', 'docx', 'image', 'mixed'].includes(inputType) && (
          <div className="form-group">
            <label>Upload File{inputType === 'mixed' ? 's' : ''}:</label>
            {files.length === 0 ? (
              <div {...getRootProps()} className={`file-upload-area ${isDragActive ? 'active' : ''}`}>
                <input {...getInputProps()} />
                <div className="upload-icon">📎</div>
                <p>Drag & drop {inputType === 'mixed' ? 'files' : 'a file'} here, or click to select</p>
                <p>Supported: PDF, DOCX, PNG, JPG (Max 50MB {inputType === 'mixed' ? 'per file' : ''})</p>
              </div>
            ) : (
              <div className="files-preview">
                {files.map((file, index) => (
                  <div key={index} className="file-info">
                    <span className="file-icon">
                      {file.type.includes('pdf') ? '📄' : 
                       file.type.includes('word') ? '📃' : 
                       file.type.includes('image') ? '🖼️' : '📎'}
                    </span>
                    <span className="file-name">{file.name}</span>
                    <span className="file-size">
                      ({(file.size / 1024 / 1024).toFixed(2)} MB)
                    </span>
                    <button 
                      type="button" 
                      onClick={() => handleClearFile(index)} 
                      className="btn-remove-file"
                      title="Remove file"
                    >
                      ✕
                    </button>
                  </div>
                ))}
                {inputType === 'mixed' && (
                  <div {...getRootProps()} className="add-more-files">
                    <input {...getInputProps()} />
                    <button type="button" className="btn-add-more">
                      ➕ Add More Files
                    </button>
                  </div>
                )}
              </div>
            )}
          </div>
        )}

        <button 
          type="submit" 
          className="btn btn-primary btn-large btn-block"
          disabled={loading || (!content && files.length === 0 && inputType !== 'figma')}
        >
          {loading ? '⏳ Generating...' : '✨ Generate Test Cases'}
        </button>
      </form>
    </div>
  );
};

export default InputForm;
