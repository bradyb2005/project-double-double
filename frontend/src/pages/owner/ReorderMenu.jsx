import { useEffect, useMemo, useState } from 'react'
import { useNavigate, useParams } from 'react-router-dom'
import { getMenu, reorderMenu } from '../../api'
import { useFetch } from '../../useFetch'
import ManagedRestaurant from '../../components/ManagedRestaurant'
import { Empty, ErrorState, Loading } from '../../components/States'

function ReorderMenuManager({ restaurant }) {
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

  const groups = useMemo(() => {
    const map = new Map()
    for (const item of items) {
      if (!map.has(item.category)) map.set(item.category, [])
      map.get(item.category).push(item)
    }
    return [...map]
  }, [items])

  const moveUp = (categoryName, indexInCategory) => {
    if (indexInCategory === 0) return
    const newItems = [...items]
    const categoryItems = groups.find(([cat]) => cat === categoryName)[1]
    const firstItemIndex = newItems.findIndex(item => item.id === categoryItems[0].id)
    
    const idx = firstItemIndex + indexInCategory
    ;[newItems[idx - 1], newItems[idx]] = [newItems[idx], newItems[idx - 1]]
    setItems(newItems)
  }

  const moveDown = (categoryName, indexInCategory) => {
    const categoryItems = groups.find(([cat]) => cat === categoryName)[1]
    if (indexInCategory === categoryItems.length - 1) return
    
    const newItems = [...items]
    const firstItemIndex = newItems.findIndex(item => item.id === categoryItems[0].id)
    
    const idx = firstItemIndex + indexInCategory
    ;[newItems[idx], newItems[idx + 1]] = [newItems[idx + 1], newItems[idx]]
    setItems(newItems)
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
      <title>Reorder Menu | Double Double</title>
      <div className="wrap stack" style={{ '--stack': 'var(--s-8)' }}>
        <div className="stack" style={{ '--stack': 'var(--s-4)' }}>
          <span className="eyebrow">{restaurant.name}</span>
          <h1 className="h2">Reorder menu</h1>
          <p className="measure muted">Reorder items within each category. Items will appear in this order for customers.</p>
        </div>

        {menu.loading && <Loading>Fetching the menu.</Loading>}
        {menu.error && !menu.loading && <ErrorState error={menu.error} onRetry={menu.reload} />}
        {menu.data?.length === 0 && (
          <Empty title="No menu items yet">
            Add items before you can reorder them.
          </Empty>
        )}

        {error && <ErrorState error={{ message: error }} />}

        {items.length > 0 && (
          <div className="stack" style={{ '--stack': 'var(--s-6)' }}>
            {groups.map(([categoryName, categoryItems]) => (
              <div className="stack" key={categoryName} style={{ '--stack': 'var(--s-4)' }}>
                <h2 className="eyebrow">{categoryName}</h2>
                <ul className="stack" style={{ '--stack': 'var(--s-3)' }}>
                  {categoryItems.map((item, indexInCategory) => (
                    <li
                      key={item.id}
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
                        #{indexInCategory + 1}
                      </div>
                      <div>
                        <div style={{ fontWeight: '600' }}>{item.name}</div>
                        <div style={{ fontSize: '0.9rem', color: 'var(--fg-2)' }}>
                          ${item.price.toFixed(2)}
                        </div>
                      </div>
                      <div style={{ display: 'flex', gap: 'var(--s-2)' }}>
                        <button
                          type="button"
                          disabled={indexInCategory === 0 || busy}
                          onClick={() => moveUp(categoryName, indexInCategory)}
                          title="Move up"
                          style={{
                            padding: 'var(--s-1) var(--s-2)',
                            fontSize: '0.9rem',
                            cursor: indexInCategory === 0 ? 'not-allowed' : 'pointer',
                            opacity: indexInCategory === 0 ? 0.5 : 1,
                          }}
                        >
                          ↑
                        </button>
                        <button
                          type="button"
                          disabled={indexInCategory === categoryItems.length - 1 || busy}
                          onClick={() => moveDown(categoryName, indexInCategory)}
                          title="Move down"
                          style={{
                            padding: 'var(--s-1) var(--s-2)',
                            fontSize: '0.9rem',
                            cursor: indexInCategory === categoryItems.length - 1 ? 'not-allowed' : 'pointer',
                            opacity: indexInCategory === categoryItems.length - 1 ? 0.5 : 1,
                          }}
                        >
                          ↓
                        </button>
                      </div>
                    </li>
                  ))}
                </ul>
              </div>
            ))}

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

export default function ReorderMenu() {
  return <ManagedRestaurant>{(r) => <ReorderMenuManager restaurant={r} />}</ManagedRestaurant>
}
