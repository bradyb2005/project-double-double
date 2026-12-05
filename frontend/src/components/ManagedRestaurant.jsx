import { Link, useOutletContext } from 'react-router-dom'
import { getRestaurant, ownedRestaurantIds } from '../api'
import { useDemo } from '../demoStore'
import { useFetch } from '../useFetch'
import { Empty, ErrorState, Loading } from './States'
import RestaurantPicker from './RestaurantPicker'

function Shell({ children }) {
  return <section className="section mode-paper"><div className="wrap stack" style={{ '--stack': 'var(--s-8)' }}>{children}</div></section>
}

// Gate for owner pages. Restaurant owners only ever see restaurants they own (ones they created or an
// admin assigned them); admins can pick any restaurant. Renders children(restaurant) once one is chosen.
export default function ManagedRestaurant({ children }) {
  const outlet = useOutletContext() ?? {}
  const isOwner = outlet.user?.role === 'restaurant'
  const owned = isOwner ? ownedRestaurantIds(outlet.user) : []
  const { managedId } = useDemo()
  const activeId = isOwner ? (owned.length === 1 ? owned[0] : owned.includes(managedId) ? managedId : null) : managedId
  const { data, error, loading, reload } = useFetch(
    () => (activeId ? getRestaurant(activeId) : Promise.resolve(null)), [activeId],
  )

  if (isOwner && owned.length === 0) {
    return (
      <Shell>
        <Empty title="You don't have a restaurant yet" to="/owner/restaurants/new" action="Add your restaurant">
          Add your restaurant to start managing it. To take over a restaurant that is already listed, ask an admin to assign it to you.
        </Empty>
      </Shell>
    )
  }
  if (!activeId || error?.status === 404 || (!isOwner && data?.is_active === false)) {
    return (
      <Shell>
        <span className="eyebrow">{isOwner ? 'Restaurant owner' : 'Admin'}</span>
        <h1 className="h2">{isOwner ? 'Choose your restaurant' : 'Choose a restaurant to manage'}</h1>
        <RestaurantPicker
          onlyIds={isOwner ? owned : null}
          title={isOwner ? 'Which of your restaurants?' : 'Which restaurant?'}
        />
        {!isOwner && <Link className="btn btn--ghost" to="/admin/restaurants">Back to all restaurants</Link>}
      </Shell>
    )
  }
  if (loading) return <Shell><Loading>Fetching your restaurant.</Loading></Shell>
  if (error) return <Shell><ErrorState error={error} onRetry={reload} /></Shell>
  return data ? children(data, { canSwitch: !isOwner || owned.length > 1 }) : null
}
