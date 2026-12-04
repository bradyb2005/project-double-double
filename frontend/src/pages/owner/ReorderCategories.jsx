import { useEffect, useMemo, useState } from 'react'
import { useNavigate } from 'react-router-dom'
import { getMenu, reorderMenu } from '../../api'
import { useFetch } from '../../useFetch'
import ManagedRestaurant from '../../components/ManagedRestaurant'
import { Empty, ErrorState, Loading } from '../../components/States'

function ReorderCategoriesManager({ restaurant }) {
  const navigate = useNavigate()
  const menu = useFetch(() => getMenu(restaurant.id), [restaurant.id])
  const [busy, setBusy] = useState(false)
  const [error, setError] = useState('')
  const [items, setItems] = useState([])
  const [originalItems, setOriginalItems] = useState([])

  useEffect(() => {
    if (menu.data) {
      setItems([...menu.data])
      setOriginalItems([...menu.data])
    }
  }, [menu.data])

  const categories = useMemo(() => {
    const seen = new Set()
    const result = []
    for (const item of items) {
      if (!seen.has(item.category)) {
        seen.add(item.category)
        result.push(item.category)
      }
    }
    return result
  }, [items])

  const categoryItems = useMemo(() => {
    const map = new Map()
    for (const item of items) {
      if (!map.has(item.category)) map.set(item.category, [])
      map.get(item.category).push(item)
    }
    return map
  }, [items])

  const moveUp = (indexInCategories) => {
    if (indexInCategories === 0) return
    
    const categoryA = categories[indexInCategories - 1]
    const categoryB = categories[indexInCategories]
    const itemsA = categoryItems.get(categoryA)
    const itemsB = categoryItems.get(categoryB)
    
    const newItems = [...items]
    
    // Find indices of these items in the main array
    const idxA = newItems.findIndex(item => item.category === categoryA)
    const idxB = newItems.findIndex(item => item.category === categoryB)
    
    // Swap the groups by moving all of categoryB items to before categoryA items
    const movedItems = newItems.splice(idxB, itemsB.length)
    newItems.splice(idxA, 0, ...movedItems)
    
    setItems(newItems)
  }

  const moveDown = (indexInCategories) => {
    if (indexInCategories === categories.length - 1) return
    moveUp(indexInCategories + 1)
  }

  const isSorted = items.length === originalItems.length && items.every((item, idx) => item.id === originalItems[idx].id)

  async function save() {
    setBusy(true)
    setError('')
    try {
      const itemIds = items.map((item) => item.id)
      await reorderMenu(restaurant.id, itemIds)
      navigate('/owner/menu')
    } catch (e) {
      setError(e.message)
      setBusy(false)
    }
  }

  return (
    <section className="section mode-paper">
      <title>Reorder Categories | Double Double</title>
      <div className="wrap stack" style={{ '--stack': 'var(--s-8)' }}>
        <div className="stack" style={{ '--stack': 'var(--s-4)' }}>
          <span className="eyebrow">{restaurant.name}</span>
          <h1 className="h2">Reorder categories</h1>
          <p className="measure muted">Change the order that categories appear for customers. Items within each category will stay grouped together.</p>
        </div>

        {menu.loading && <Loading>Fetching the menu.</Loading>}
        {menu.error && !menu.loading && <ErrorState error={menu.error} onRetry={menu.reload} />}
        {menu.data?.length === 0 && (
          <Empty title="No menu items yet">
            Add items before you can reorder categories.
          </Empty>
        )}

        {error && <ErrorState error={{ message: error }} />}

        {categories.length > 0 && (
          <div className="stack" style={{ '--stack': 'var(--s-4)' }}>
            <ul className="stack" style={{ '--stack': 'var(--s-3)' }}>
              {categories.map((category, indexInCategories) => {
                const count = categoryItems.get(category).length
                return (
                  <li
                    key={category}
                    style={{
                      display: 'grid',
                      gridTemplateColumns: 'auto 1fr auto',
                      gap: 'var(--s-3)',
                      alignItems: 'center',
                      padding: 'var(--s-2)',
                      backgroundColor: 'var(--bg-raised)',
                      borderRadius: 'var(--r)',
                      border: '1px solid var(--line)',
                    }}
                  >
                    <div style={{ fontSize: '0.95rem', fontWeight: '600', color: 'var(--fg-2)' }}>
                      #{indexInCategories + 1}
                    </div>
                    <div>
                      <div style={{ fontWeight: '600' }}>{category}</div>
                      <div style={{ fontSize: '0.9rem', color: 'var(--fg-2)' }}>
                        {count} {count === 1 ? 'item' : 'items'}
                      </div>
                    </div>
                    <div style={{ display: 'flex', gap: 'var(--s-2)' }}>
                      <button
                        type="button"
                        disabled={indexInCategories === 0 || busy}
                        onClick={() => moveUp(indexInCategories)}
                        title="Move up"
                        style={{
                          padding: 'var(--s-1) var(--s-2)',
                          fontSize: '0.9rem',
                          cursor: indexInCategories === 0 ? 'not-allowed' : 'pointer',
                          opacity: indexInCategories === 0 ? 0.5 : 1,
                        }}
                      >
                        ↑
                      </button>
                      <button
                        type="button"
                        disabled={indexInCategories === categories.length - 1 || busy}
                        onClick={() => moveDown(indexInCategories)}
                        title="Move down"
                        style={{
                          padding: 'var(--s-1) var(--s-2)',
                          fontSize: '0.9rem',
                          cursor: indexInCategories === categories.length - 1 ? 'not-allowed' : 'pointer',
                          opacity: indexInCategories === categories.length - 1 ? 0.5 : 1,
                        }}
                      >
                        ↓
                      </button>
                    </div>
                  </li>
                )
              })}
            </ul>

            <div className="btn-row">
              <button
                type="button"
                disabled={isSorted || busy}
                onClick={save}
                className="btn"
                style={{ opacity: isSorted ? 0.5 : 1, cursor: isSorted ? 'not-allowed' : 'pointer' }}
              >
                {busy ? 'Saving...' : 'Save order'}
              </button>
              <button
                type="button"
                disabled={busy}
                onClick={() => navigate('/owner/menu')}
                className="btn btn--ghost"
              >
                Cancel
              </button>
            </div>
          </div>
        )}
      </div>
    </section>
  )
}

export default function ReorderCategories() {
  return <ManagedRestaurant>{(r) => <ReorderCategoriesManager restaurant={r} />}</ManagedRestaurant>
}
