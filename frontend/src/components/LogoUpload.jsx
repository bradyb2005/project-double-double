import { useState, useRef } from 'react'
import Field from './Field'

export default function LogoUpload({ currentLogo = null, onChange, error = '' }) {
  const [preview, setPreview] = useState(currentLogo)
  const fileInputRef = useRef(null)

  const handleFileChange = (e) => {
    const file = e.target.files?.[0]
    if (!file) return

    if (!file.type.startsWith('image/')) {
      return
    }

    const reader = new FileReader()
    reader.onload = (event) => {
      const dataUrl = event.target?.result
      setPreview(dataUrl)
      onChange(dataUrl)
    }
    reader.readAsDataURL(file)
  }

  const handleClear = () => {
    setPreview(null)
    onChange(null)
    if (fileInputRef.current) {
      fileInputRef.current.value = ''
    }
  }

  return (
    <div className="logo-upload-container">
      <div className="logo-upload-controls">
        <div>
          <label className="label" htmlFor="logo-input">Logo (optional)</label>
          <input
            ref={fileInputRef}
            id="logo-input"
            type="file"
            accept="image/*"
            onChange={handleFileChange}
            className="logo-upload-input"
            aria-label="Upload restaurant logo"
          />
          <p className="small muted">PNG, JPG, or other image format. Recommended: square image, at least 200x200px.</p>
        </div>
        {preview && (
          <button
            type="button"
            onClick={handleClear}
            className="btn btn--sm btn--ghost"
            title="Remove logo"
          >
            Remove
          </button>
        )}
      </div>

      {preview && (
        <div className="logo-preview">
          <div className="logo-preview-image">
            <img
              src={preview}
              alt="Logo preview"
              className="logo-thumbnail"
            />
          </div>
          <span className="small muted">Current: Logo preview</span>
        </div>
      )}

      {currentLogo && !preview && (
        <div className="logo-preview">
          <div className="logo-preview-image">
            <img
              src={currentLogo}
              alt="Current logo"
              className="logo-thumbnail"
            />
          </div>
          <span className="small muted">Current: Existing logo</span>
        </div>
      )}

      {error && <p className="small error" style={{ color: 'var(--error, red)' }}>{error}</p>}
    </div>
  )
}
