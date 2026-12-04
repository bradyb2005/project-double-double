import { useState } from 'react'
import { Link } from 'react-router-dom'
import Field from './Field'
import ImageUpload from './ImageUpload'

const EMPTY_ITEM = { name: '', price: '', category: '', description: '', image: '', availability: true }

// Shared by the add and edit pages. `onSubmit(payload)` may throw; its message is shown under the form.
export default function MenuItemForm({ initial = EMPTY_ITEM, categories = [], submitLabel, busyLabel, cancelTo, onSubmit }) {
  const [values, setValues] = useState(initial)
  const [addingNew, setAddingNew] = useState(() => Boolean(initial.category) && !categories.includes(initial.category))
  const [newCategory, setNewCategory] = useState(() => (initial.category && !categories.includes(initial.category) ? initial.category : ''))
  const [errors, setErrors] = useState({})
  const [formError, setFormError] = useState('')
  const [busy, setBusy] = useState(false)

  const bind = (key) => ({
    value: values[key],
    onChange: (e) => setValues({ ...values, [key]: e.target.value }),
    error: errors[key],
  })

  const showNewInput = addingNew || categories.length === 0
  const selectedCategory = showNewInput ? newCategory.trim() : values.category

  function selectExisting(category) {
    setAddingNew(false)
    setValues({ ...values, category: values.category === category ? '' : category })
  }

  function toggleAddNew(checked) {
    setAddingNew(checked)
    if (checked) {
      setValues({ ...values, category: '' })
    }
  }

  async function submit(e) {
    e.preventDefault()
    setFormError('')
    const found = {}
    if (!values.name.trim()) found.name = 'Name is required.'
    if (!(Number(values.price) > 0)) found.price = 'Price must be greater than 0.'
    if (!selectedCategory) found.category = 'Pick or enter a category.'
    setErrors(found)
    if (Object.keys(found).length) return
    setBusy(true)
    try {
      await onSubmit({
        name: values.name.trim(),
        price: Number(values.price),
        category: selectedCategory,
        image: values.image ?? '',
        availability: values.availability,
        description: values.description.trim() || null,
      })
    } catch (err) {
      setFormError(err.message)
      setBusy(false)
    }
  }

  return (
    <form className="stack form-narrow" style={{ '--stack': 'var(--s-5)' }} onSubmit={submit} noValidate>
      <Field label="Name" required {...bind('name')} />
      <Field label="Price (CAD)" type="number" inputMode="decimal" min="0" step="0.01" placeholder="9.50" required {...bind('price')} />
      <div className="field">
        <span className="label">Category</span>
        <div className="stack" style={{ '--stack': 'var(--s-2)' }}>
          {categories.map((category) => (
            <label className="check" key={category}>
              <input
                type="checkbox"
                checked={!addingNew && values.category === category}
                onChange={() => selectExisting(category)}
              />
              <span className="small">{category}</span>
            </label>
          ))}
          {categories.length > 0 && (
            <label className="check">
              <input
                type="checkbox"
                checked={addingNew}
                onChange={(e) => toggleAddNew(e.target.checked)}
              />
              <span className="small">Add new category</span>
            </label>
          )}
          {showNewInput && (
            <input
              className="input"
              type="text"
              placeholder="e.g. Signature Bowls"
              value={newCategory}
              onChange={(e) => setNewCategory(e.target.value)}
              aria-label="New category name"
            />
          )}
        </div>
        {errors.category && <span className="field__err" role="alert">{errors.category}</span>}
      </div>
      <Field label="Description (optional)" as="textarea" rows={4} {...bind('description')} />
      <ImageUpload
        current={initial.image || null}
        onChange={(image) => setValues((v) => ({ ...v, image: image ?? '' }))}
        label="Photo (optional)"
        hint="PNG, JPG, or other image format. Recommended: landscape image, at least 600px wide."
        ariaLabel="Upload menu item photo"
        previewAlt="Menu item photo preview"
      />
      <label className="check">
        <input
          type="checkbox" checked={values.availability}
          onChange={(e) => setValues({ ...values, availability: e.target.checked })}
        />
        <span className="small">Available to order</span>
      </label>

      <div className="btn-row">
        <button className="btn" type="submit" disabled={busy}>{busy ? busyLabel : submitLabel}</button>
        <Link className="btn btn--ghost" to={cancelTo}>Cancel</Link>
      </div>
      <p className="small" role="alert">{formError}</p>
    </form>
  )
}
