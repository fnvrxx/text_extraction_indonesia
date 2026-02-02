import React from 'react';

const ProgressBar = ({ progress, status, message }) => {
    const getStatusColor = () => {
        switch (status) {
            case 'completed':
                return '#10b981';
            case 'failed':
                return '#ef4444';
            case 'processing':
                return '#3b82f6';
            default:
                return '#6b7280';
        }
    };

    return (
        <div className="progress-container">
            <div className="progress-header">
                <span className="progress-status">{message}</span>
                <span className="progress-percentage">{progress}%</span>
            </div>
            <div className="progress-bar-bg">
                <div
                    className="progress-bar-fill"
                    style={{
                        width: `${progress}%`,
                        backgroundColor: getStatusColor()
                    }}
                />
            </div>
        </div>
    );
};

export default ProgressBar;
