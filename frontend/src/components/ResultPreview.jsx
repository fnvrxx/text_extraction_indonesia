import React, { useState } from 'react';

const TableRenderer = ({ data, isDict = false, columnNames = [] }) => {
    if (!data || data.length === 0) return <p className="preview-empty">No data</p>;

    const headers = isDict
        ? (columnNames.length > 0 ? columnNames : Object.keys(data[0]))
        : (data[0] || []);
    const rows = isDict ? data : data.slice(1);

    return (
        <div className="preview-table-wrapper">
            <table className="preview-table">
                <thead>
                    <tr>
                        {headers.map((h, i) => (
                            <th key={i}>{h != null ? String(h) : ''}</th>
                        ))}
                    </tr>
                </thead>
                <tbody>
                    {rows.map((row, ri) => (
                        <tr key={ri}>
                            {isDict
                                ? headers.map((h, ci) => (
                                    <td key={ci}>{row[h] != null ? String(row[h]) : ''}</td>
                                ))
                                : (Array.isArray(row) ? row : []).map((cell, ci) => (
                                    <td key={ci}>{cell != null ? String(cell) : ''}</td>
                                ))
                            }
                        </tr>
                    ))}
                </tbody>
            </table>
        </div>
    );
};

const PDFPreview = ({ data }) => (
    <div className="preview-pdf">
        {(data.pages || []).map((page) => (
            <div key={page.page_number} className="preview-page">
                <div className="preview-page-header">
                    <span className="preview-badge">Page {page.page_number}</span>
                    {page.method && <span className="preview-badge preview-badge-secondary">{page.method}</span>}
                </div>
                {page.text && (
                    <pre className="preview-text">{page.text}</pre>
                )}
                {page.tables && page.tables.length > 0 && (
                    <div className="preview-tables">
                        {page.tables.map((t, i) => (
                            <div key={i} className="preview-table-block">
                                <div className="preview-table-meta">
                                    Table {i + 1} — showing {t.showing} of {t.total_rows} rows
                                </div>
                                <TableRenderer data={t.data} isDict={false} />
                            </div>
                        ))}
                    </div>
                )}
            </div>
        ))}
    </div>
);

const ExcelPreview = ({ data }) => {
    const [activeSheet, setActiveSheet] = useState(0);
    const sheets = data.sheets || [];
    if (sheets.length === 0) return <p className="preview-empty">No sheets found</p>;
    const sheet = sheets[activeSheet];

    return (
        <div className="preview-excel">
            <div className="preview-sheet-tabs">
                {sheets.map((s, i) => (
                    <button
                        key={i}
                        className={`preview-tab ${i === activeSheet ? 'active' : ''}`}
                        onClick={() => setActiveSheet(i)}
                    >
                        {s.sheet_name}
                    </button>
                ))}
            </div>
            <div className="preview-table-meta">
                Showing {sheet.showing} of {sheet.total_rows} rows
                {sheet.columns != null && ` · ${sheet.columns} columns`}
            </div>
            <TableRenderer data={sheet.data} isDict={true} columnNames={sheet.column_names} />
        </div>
    );
};

const WordPreview = ({ data }) => (
    <div className="preview-word">
        {data.paragraphs && data.paragraphs.length > 0 && (
            <div className="preview-section">
                <h4 className="preview-section-title">Paragraphs</h4>
                <div className="preview-paragraphs">
                    {data.paragraphs.map((p, i) => (
                        <p key={i} className="preview-paragraph">{p}</p>
                    ))}
                </div>
            </div>
        )}
        {data.tables && data.tables.length > 0 && (
            <div className="preview-section">
                <h4 className="preview-section-title">Tables</h4>
                {data.tables.map((t, i) => (
                    <div key={i} className="preview-table-block">
                        <div className="preview-table-meta">
                            Table {(t.table_index != null ? t.table_index + 1 : i + 1)} — showing {t.showing} of {t.total_rows} rows
                        </div>
                        <TableRenderer data={t.data} isDict={false} />
                    </div>
                ))}
            </div>
        )}
    </div>
);

const ResultPreview = ({ previewData, isLoading }) => {
    const [isOpen, setIsOpen] = useState(false);

    if (!previewData && !isLoading) return null;

    return (
        <div className="preview-container">
            <button
                className="preview-toggle-btn"
                onClick={() => setIsOpen(o => !o)}
                disabled={isLoading}
            >
                {isLoading ? (
                    <span className="preview-spinner" />
                ) : (
                    <svg className="btn-icon" viewBox="0 0 24 24" fill="none" stroke="currentColor">
                        <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2}
                            d="M15 12a3 3 0 11-6 0 3 3 0 016 0z" />
                        <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2}
                            d="M2.458 12C3.732 7.943 7.523 5 12 5c4.478 0 8.268 2.943 9.542 7-1.274 4.057-5.064 7-9.542 7-4.477 0-8.268-2.943-9.542-7z" />
                    </svg>
                )}
                {isLoading ? 'Loading preview...' : (isOpen ? 'Hide Extracted Content' : 'Show Extracted Content')}
            </button>

            {isOpen && previewData && (
                <div className="preview-body">
                    {previewData.file_type === 'pdf' && <PDFPreview data={previewData} />}
                    {previewData.file_type === 'excel' && <ExcelPreview data={previewData} />}
                    {previewData.file_type === 'word' && <WordPreview data={previewData} />}
                </div>
            )}
        </div>
    );
};

export default ResultPreview;
