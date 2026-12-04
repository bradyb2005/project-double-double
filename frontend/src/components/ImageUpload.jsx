import { useId, useRef, useState } from 'react'

// Picks an image file and hands it back as a data URL. Used for restaurant logos and menu item photos.
export default function ImageUpload({
  current = null,
  onChange,
  error = '',
  label = 'Image (optional)',
  hint = 'PNG, JPG, or other image format.',
  ariaLabel = 'Upload image',
  previewAlt = 'Image preview',
}) {
  const [preview, setPreview] = useState(current || null)
  const fileInputRef = useRef(null)
  const id = useId()

  const handleFileChange = (e) => {
    const file = e.target.files?.[0]
    if (!file || !file.type.startsWith('image/')) return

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
    if (fileInputRef.current) fileInputRef.current.value = ''
  }

  return (
    <div className="logo-upload-container">
      <div className="logo-upload-controls">
        <div>
          <label className="label" htmlFor={id}>{label}</label>
          <input
            ref={fileInputRef}
            id={id}
            type="file"
            accept="image/*"
            onChange={handleFileChange}
            className="logo-upload-input"
            aria-label={ariaLabel}
          />
          <p className="small muted">{hint}</p>
        </div>
        {preview && (
          <button type="button" onClick={handleClear} className="btn btn--sm btn--ghost" title="Remove image">
            Remove
          </button>
        )}
      </div>

      {preview && (
        <div className="logo-preview">
          <div className="logo-preview-image">
            <img src={preview} alt={previewAlt} className="logo-thumbnail" />
          </div>
          <span className="small muted">{preview === current ? 'Current image' : 'New image preview'}</span>
        </div>
      )}

      {error && <p className="small error" style={{ color: 'var(--error, red)' }}>{error}</p>}
    </div>
  )
}
