import React from 'react';

const ProcessingOptions = ({ options, setOptions, disabled }) => {
    const handleChange = (key, value) => {
        setOptions(prev => ({ ...prev, [key]: value }));
    };

    return (
        <div className="options-panel">
            <h3>Processing Options</h3>
            <div className="options-grid">
                <label className="option-item">
                    <input
                        type="checkbox"
                        checked={options.enhance_images}
                        onChange={(e) => handleChange('enhance_images', e.target.checked)}
                        disabled={disabled}
                    />
                    <span className="option-label">
                        <strong>Enhance Low-Light Images</strong>
                        <small>Apply image enhancement for dark/low-light photos</small>
                    </span>
                </label>

                <label className="option-item">
                    <input
                        type="checkbox"
                        checked={options.use_yolo}
                        onChange={(e) => handleChange('use_yolo', e.target.checked)}
                        disabled={disabled}
                    />
                    <span className="option-label">
                        <strong>Use YOLO Layout Detection</strong>
                        <small>Detect tables, text regions, and document structure</small>
                    </span>
                </label>

                <label className="option-item">
                    <input
                        type="checkbox"
                        checked={options.force_ocr}
                        onChange={(e) => handleChange('force_ocr', e.target.checked)}
                        disabled={disabled}
                    />
                    <span className="option-label">
                        <strong>Force OCR</strong>
                        <small>Use OCR even for text-based PDFs</small>
                    </span>
                </label>

                <label className="option-item">
                    <input
                        type="checkbox"
                        checked={options.use_both_ocr}
                        onChange={(e) => handleChange('use_both_ocr', e.target.checked)}
                        disabled={disabled}
                    />
                    <span className="option-label">
                        <strong>Use Both OCR Engines</strong>
                        <small>Compare Tesseract and EasyOCR results (slower)</small>
                    </span>
                </label>
            </div>
        </div>
    );
};

export default ProcessingOptions;
