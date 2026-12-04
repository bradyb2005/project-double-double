import ImageUpload from './ImageUpload'

export default function LogoUpload({ currentLogo = null, onChange, error = '' }) {
  return (
    <ImageUpload
      current={currentLogo}
      onChange={onChange}
      error={error}
      label="Logo (optional)"
      hint="PNG, JPG, or other image format. Recommended: square image, at least 200x200px."
      ariaLabel="Upload restaurant logo"
      previewAlt="Logo preview"
    />
  )
}
