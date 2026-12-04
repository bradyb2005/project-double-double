import { useMemo, useState } from 'react'
import { getRestaurants } from '../../api'
import { useFetch } from '../../useFetch'
import RestaurantCard from '../../components/RestaurantCard'
import { Empty, ErrorState, Loading } from '../../components/States'

const byRating = (a, b) => Number(b.rating ?? 0) - Number(a.rating ?? 0)
const byName = (a, b) => a.name.localeCompare(b.name)

export default function Browse() {
  const { data, error, loading, reload } = useFetch(getRestaurants, [])
  const [query, setQuery] = useState('')
  const [cuisine, setCuisine] = useState('')
  const [sort, setSort] = useState('name')

  const activeRestaurants = useMemo(() => (data ?? []).filter((r) => r.is_active !== false), [data])
  const cuisines = useMemo(
    () => [...new Set(activeRestaurants.map((r) => r.cuisine).filter(Boolean))].sort(),
    [activeRestaurants],
  )
  const shown = useMemo(() => {
    const q = query.trim().toLowerCase()
    return activeRestaurants
      .filter((r) => !cuisine || r.cuisine === cuisine)
      .filter((r) => !q || [r.name, r.cuisine, r.location.city].some((s) => s?.toLowerCase().includes(q)))
      .sort(sort === 'rating' ? byRating : byName)
  }, [activeRestaurants, query, cuisine, sort])

  return (
    <>
      <title>Restaurants | Double Double</title>
      <section className="section mode-paper browse-section" id="restaurants">
        <div className="wrap stack" style={{ '--stack': 'var(--s-5)' }}>
          <div className="stack" style={{ '--stack': 'var(--s-2)' }}>
            <span className="eyebrow">Restaurants</span>
            <h1 className="h3">What are you craving?</h1>
          </div>

          {loading && <Loading>Fetching restaurants.</Loading>}
          {error && <ErrorState error={error} onRetry={reload} />}

          {data && (
            <>
              <form className="filters" role="search" onSubmit={(e) => e.preventDefault()}>
                <div className="field">
                  <label className="label" htmlFor="q">Search</label>
                  <input
                    className="input" id="q" type="search" value={query}
                    placeholder="Name, cuisine or city" onChange={(e) => setQuery(e.target.value)}
                  />
                </div>
                <div className="field">
                  <label className="label" htmlFor="cuisine">Cuisine</label>
                  <select className="input" id="cuisine" value={cuisine} onChange={(e) => setCuisine(e.target.value)}>
                    <option value="">All cuisines</option>
                    {cuisines.map((c) => <option key={c}>{c}</option>)}
                  </select>
                </div>
                <div className="field">
                  <label className="label" htmlFor="sort">Sort by</label>
                  <select className="input" id="sort" value={sort} onChange={(e) => setSort(e.target.value)}>
                    <option value="name">Name</option>
                    <option value="rating">Rating</option>
                  </select>
                </div>
              </form>

              <p className="small muted" role="status" aria-live="polite">
                Showing <span className="num">{shown.length}</span> of <span className="num">{activeRestaurants.length}</span>
              </p>

              {activeRestaurants.length === 0 ? (
                <Empty title="No restaurants yet">
                  Nobody is on the list yet. Restaurant owners can add one from their dashboard.
                </Empty>
              ) : shown.length === 0 ? (
                <Empty title="Nothing matches">Try a different search or clear the cuisine filter.</Empty>
              ) : (
                <div className="grid grid--3">
                  {shown.map((r) => <RestaurantCard key={r.id} restaurant={r} />)}
                </div>
              )}
            </>
          )}
        </div>
      </section>
    </>
  )
}
