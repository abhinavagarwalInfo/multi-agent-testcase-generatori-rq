import React, { useState } from 'react';
import './ExportPanel.css';

const ExportPanel = ({ 
  sessionId, 
  hasTestCases, 
  onExport, 
  onExportBDD, 
  onExportStepDefinitions,
  onClear 
}) => {
  const [exportFormat, setExportFormat] = useState('excel');
  const [includeMetadata, setIncludeMetadata] = useState(true);

  const handleExport = () => {
    if (onExport) {
      onExport(exportFormat, includeMetadata);
    }
  };

  return (
    <div className="export-panel">
      <h3>📥 Export Test Cases</h3>
      
      {!hasTestCases && (
        <p className="no-data-message">
          No test cases available to export. Generate test cases first.
        </p>
      )}

      {hasTestCases && (
        <>
          {/* Grid Layout for Export Cards */}
          <div className="export-sections-grid">
            
            {/* Standard Export Card */}
            <div className="export-section">
              <h4>📊 Standard Export</h4>
              <p className="section-description">
                Export as Excel or CSV format
              </p>
              
              <div className="export-options">
                <label>
                  <input
                    type="radio"
                    value="excel"
                    checked={exportFormat === 'excel'}
                    onChange={(e) => setExportFormat(e.target.value)}
                  />
                  Excel
                </label>
                <label>
                  <input
                    type="radio"
                    value="csv"
                    checked={exportFormat === 'csv'}
                    onChange={(e) => setExportFormat(e.target.value)}
                  />
                  CSV
                </label>
              </div>

              <label className="metadata-checkbox">
                <input
                  type="checkbox"
                  checked={includeMetadata}
                  onChange={(e) => setIncludeMetadata(e.target.checked)}
                />
                Include metadata
              </label>

              <button
                className="export-btn primary-btn"
                onClick={handleExport}
              >
                📊 Export as {exportFormat.toUpperCase()}
              </button>
            </div>

            {/* BDD Export Card */}
            <div className="export-section bdd-section">
              <h4>🥒 BDD/Gherkin</h4>
              <p className="section-description">
                Cucumber BDD feature files
              </p>
              <button
                className="export-btn bdd-btn"
                onClick={onExportBDD}
              >
                🥒 Export BDD Features
              </button>
            </div>

            {/* Step Definitions Card */}
            <div className="export-section step-def-section">
              <h4>☕ Step Definitions</h4>
              <p className="section-description">
                Java Cucumber step definitions
              </p>
              <button
                className="export-btn step-def-btn"
                onClick={onExportStepDefinitions}
              >
                ☕ Export Java Files
              </button>
            </div>

          </div>

          {/* Clear Button - Full Width Below */}
          {onClear && (
            <div className="clear-section">
              <button
                className="export-btn clear-btn"
                onClick={onClear}
              >
                🗑️ Clear Test Cases
              </button>
            </div>
          )}
        </>
      )}
    </div>
  );
};

export default ExportPanel;