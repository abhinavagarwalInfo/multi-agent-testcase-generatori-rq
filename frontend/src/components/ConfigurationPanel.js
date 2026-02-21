import React, { useState } from 'react';

const ConfigurationPanel = ({ onConfigChange, config }) => {
  const [isExpanded, setIsExpanded] = useState(false);

  const handleChange = (key, value) => {
    onConfigChange({ ...config, [key]: value });
  };

  return (
    <div className="configuration-panel">
      <div className="config-header" onClick={() => setIsExpanded(!isExpanded)}>
        <h3>⚙️ Generation Options</h3>
        <span className={`config-toggle ${isExpanded ? 'open' : ''}`}>▼</span>
      </div>

      {isExpanded && (
        <div className="config-content">
          <div className="config-group">
            <label>Test Cases per Feature</label>
            <input
              type="number"
              min="0"
              max="100"
              value={config.testCaseCount}
              onChange={(e) => handleChange('testCaseCount', parseInt(e.target.value) || 0)}
              placeholder="0 = Generate all possible"
            />
            <small>Set to 0 to generate all possible test cases, or specify exact number (1-100)</small>
          </div>

          <div className="config-group">
            <label>Test Case Types</label>
            <div className="checkbox-group">
              <input
                type="checkbox"
                id="includePositive"
                checked={config.includePositive}
                onChange={(e) => handleChange('includePositive', e.target.checked)}
              />
              <label htmlFor="includePositive">✅ Positive Test Cases</label>
            </div>

            <div className="checkbox-group">
              <input
                type="checkbox"
                id="includeNegative"
                checked={config.includeNegative}
                onChange={(e) => handleChange('includeNegative', e.target.checked)}
              />
              <label htmlFor="includeNegative">❌ Negative Test Cases</label>
            </div>

            <div className="checkbox-group">
              <input
                type="checkbox"
                id="includeCorner"
                checked={config.includeCorner}
                onChange={(e) => handleChange('includeCorner', e.target.checked)}
              />
              <label htmlFor="includeCorner">⚠️ Corner/Edge Cases</label>
            </div>
          </div>

          <div className="config-group">
            <label>Priority Filter</label>
            <select
              value={config.priorityFilter}
              onChange={(e) => handleChange('priorityFilter', e.target.value)}
            >
              <option value="all">All Priorities</option>
              <option value="high_only">High Priority Only</option>
              <option value="high_medium">High & Medium Priority</option>
              <option value="medium_low">Medium & Low Priority</option>
            </select>
            <small>Filter test cases by priority level</small>
          </div>

          <div className="config-group">
            <label>Quality Controls</label>
            <div className="checkbox-group">
              <input
                type="checkbox"
                id="removeDuplicates"
                checked={config.removeDuplicates}
                onChange={(e) => handleChange('removeDuplicates', e.target.checked)}
              />
              <label htmlFor="removeDuplicates">🚫 Remove Duplicate Test Cases</label>
            </div>

            <div className="checkbox-group">
              <input
                type="checkbox"
                id="validateCompleteness"
                checked={config.validateCompleteness}
                onChange={(e) => handleChange('validateCompleteness', e.target.checked)}
              />
              <label htmlFor="validateCompleteness">✓ Validate Completeness</label>
            </div>

            <div className="checkbox-group">
              <input
                type="checkbox"
                id="strictValidation"
                checked={config.strictValidation}
                onChange={(e) => handleChange('strictValidation', e.target.checked)}
              />
              <label htmlFor="strictValidation">🔒 Strict Validation</label>
            </div>
          </div>

          <div className="config-group">
            <label>Detail Level</label>
            <select
              value={config.detailLevel}
              onChange={(e) => handleChange('detailLevel', e.target.value)}
            >
              <option value="brief">Brief</option>
              <option value="standard">Standard</option>
              <option value="detailed">Detailed</option>
            </select>
            <small>Level of detail in test case descriptions and steps</small>
          </div>

          <div className="config-group">
            <label>Additional Options</label>
            <div className="checkbox-group">
              <input
                type="checkbox"
                id="includeTestData"
                checked={config.includeTestData}
                onChange={(e) => handleChange('includeTestData', e.target.checked)}
              />
              <label htmlFor="includeTestData">Generate Sample Test Data</label>
            </div>

            <div className="checkbox-group">
              <input
                type="checkbox"
                id="includePreconditions"
                checked={config.includePreconditions}
                onChange={(e) => handleChange('includePreconditions', e.target.checked)}
              />
              <label htmlFor="includePreconditions">Include Preconditions</label>
            </div>
          </div>

          <div style={{gridColumn: '1 / -1', marginTop: '8px'}}>
            <button
              className="btn btn-secondary btn-block"
              onClick={() => onConfigChange(getDefaultConfig())}
            >
              🔄 Reset to Defaults
            </button>
          </div>
        </div>
      )}
    </div>
  );
};

// Default configuration
export const getDefaultConfig = () => ({
  testCaseCount: 6,  // 0 = generate all, or specify exact number
  includePositive: true,
  includeNegative: true,
  includeCorner: false,  // Disabled by default for speed
  priorityFilter: 'all',
  removeDuplicates: true,
  validateCompleteness: true,
  strictValidation: false,
  detailLevel: 'standard',
  includeTestData: true,
  includePreconditions: false,  // Disabled by default for speed
});

export default ConfigurationPanel;
