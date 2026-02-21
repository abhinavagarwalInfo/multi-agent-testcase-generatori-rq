import React, { useState } from 'react';

const TestCaseList = ({ testCases }) => {
  const [filter, setFilter] = useState('all');
  const [searchTerm, setSearchTerm] = useState('');
  const [expandedIds, setExpandedIds] = useState(new Set());

  const getPriorityColor = (priority) => {
    switch (priority) {
      case 'HIGH': return '#ff6b6b';
      case 'MEDIUM': return '#ffd93d';
      case 'LOW': return '#95e1d3';
      default: return '#ccc';
    }
  };

  const getTypeIcon = (type) => {
    switch (type) {
      case 'POSITIVE': return '✅';
      case 'NEGATIVE': return '❌';
      case 'CORNER':
      case 'EDGE': return '⚠️';
      default: return '📋';
    }
  };

  const toggleExpand = (id) => {
    // Auto-collapse: only one expanded at a time
    if (expandedIds.has(id)) {
      setExpandedIds(new Set());
    } else {
      setExpandedIds(new Set([id]));
    }
  };

  const filteredTestCases = testCases.filter(tc => {
    // Filter by type
    if (filter !== 'all' && tc.type !== filter) return false;
    
    // Filter by search term
    if (searchTerm) {
      const search = searchTerm.toLowerCase();
      return (
        tc.description.toLowerCase().includes(search) ||
        tc.test_case_id.toLowerCase().includes(search) ||
        (tc.feature && tc.feature.toLowerCase().includes(search))
      );
    }
    
    return true;
  });

  const stats = {
    total: testCases.length,
    positive: testCases.filter(tc => tc.type === 'POSITIVE').length,
    negative: testCases.filter(tc => tc.type === 'NEGATIVE').length,
    corner: testCases.filter(tc => tc.type === 'CORNER' || tc.type === 'EDGE').length,
    high: testCases.filter(tc => tc.priority === 'HIGH').length,
    medium: testCases.filter(tc => tc.priority === 'MEDIUM').length,
    low: testCases.filter(tc => tc.priority === 'LOW').length,
  };

  return (
    <div className="test-cases-container">
      <div className="test-cases-header">
        <h2>📋 Generated Test Cases ({filteredTestCases.length})</h2>
      </div>

      <div className="test-controls-row">
        <input
          type="text"
          placeholder="🔍 Search test cases..."
          value={searchTerm}
          onChange={(e) => setSearchTerm(e.target.value)}
          className="search-input"
        />
        
        <select 
          value={filter} 
          onChange={(e) => setFilter(e.target.value)} 
          className="filter-select"
        >
          <option value="all">All Types ({stats.total})</option>
          <option value="POSITIVE">✅ Positive ({stats.positive})</option>
          <option value="NEGATIVE">❌ Negative ({stats.negative})</option>
          <option value="CORNER">⚠️ Corner/Edge ({stats.corner})</option>
        </select>
      </div>

      <div className="priority-stats">
        <div className="priority-stat high">
          🔴 High Priority: <strong>{stats.high}</strong>
        </div>
        <div className="priority-stat medium">
          🟡 Medium Priority: <strong>{stats.medium}</strong>
        </div>
        <div className="priority-stat low">
          🟢 Low Priority: <strong>{stats.low}</strong>
        </div>
      </div>

      <div className="test-case-list">
        {filteredTestCases.map((testCase, index) => (
          <div key={index} className="test-case-card">
            <div className="test-case-header" onClick={() => toggleExpand(testCase.test_case_id)}>
              <div className="test-case-title">
                <span className="type-icon">{getTypeIcon(testCase.type)}</span>
                <span className="test-case-id">{testCase.test_case_id}</span>
                <span className="test-case-description">{testCase.description}</span>
              </div>
              <div className="test-case-meta">
                <span 
                  className="priority-badge"
                  style={{ backgroundColor: getPriorityColor(testCase.priority) }}
                >
                  {testCase.priority}
                </span>
                <span className="type-badge">{testCase.type}</span>
                <span className="expand-icon">
                  {expandedIds.has(testCase.test_case_id) ? '▼' : '▶'}
                </span>
              </div>
            </div>

            {expandedIds.has(testCase.test_case_id) && (
              <div className="test-case-body">
                {testCase.feature && (
                  <div className="test-case-section">
                    <strong>Feature:</strong>
                    <p>{testCase.feature}</p>
                  </div>
                )}

                {testCase.preconditions && testCase.preconditions.length > 0 && (
                  <div className="test-case-section">
                    <strong>Preconditions:</strong>
                    <ul>
                      {testCase.preconditions.map((pre, i) => (
                        <li key={i}>{pre}</li>
                      ))}
                    </ul>
                  </div>
                )}

                <div className="test-case-section">
                  <strong>Steps:</strong>
                  <ol className="test-steps">
                    {testCase.steps.map((step, i) => (
                      <li key={i}>{step}</li>
                    ))}
                  </ol>
                </div>

                {testCase.test_data && Object.keys(testCase.test_data).length > 0 && (
                  <div className="test-case-section">
                    <strong>Test Data:</strong>
                    <div className="test-data">
                      {Object.entries(testCase.test_data).map(([key, value]) => (
                        <div key={key} className="test-data-item">
                          <span className="data-key">{key}:</span>
                          <span className="data-value">{value}</span>
                        </div>
                      ))}
                    </div>
                  </div>
                )}

                <div className="test-case-section">
                  <strong>Expected Output:</strong>
                  <p className="expected-output">{testCase.expected_output}</p>
                </div>

                {testCase.postconditions && testCase.postconditions.length > 0 && (
                  <div className="test-case-section">
                    <strong>Postconditions:</strong>
                    <ul>
                      {testCase.postconditions.map((post, i) => (
                        <li key={i}>{post}</li>
                      ))}
                    </ul>
                  </div>
                )}

                {testCase.tags && testCase.tags.length > 0 && (
                  <div className="test-case-section">
                    <strong>Tags:</strong>
                    <div className="tags">
                      {testCase.tags.map((tag, i) => (
                        <span key={i} className="tag">{tag}</span>
                      ))}
                    </div>
                  </div>
                )}
              </div>
            )}
          </div>
        ))}
      </div>
    </div>
  );
};

export default TestCaseList;
