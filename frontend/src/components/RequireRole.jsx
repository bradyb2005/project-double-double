import { getAuthenticatedUserId, getUser } from '../api'
import { useFetch } from '../useFetch'
import { Empty, ErrorState, Loading } from './States'

function Shell({ children }) {
  return <section className="section mode-paper"><div className="wrap">{children}</div></section>
}

export default function RequireRole({ role, label, children }) {
  const id = getAuthenticatedUserId()
  const user = useFetch(() => (id ? getUser(id) : Promise.resolve(null)), [id])

  if (!id) {
    return <Shell><Empty title="Sign in to continue" to="/login" action="Sign in">This page is for {label} accounts.</Empty></Shell>
  }
  if (user.loading) return <Shell><Loading>Checking your account.</Loading></Shell>
  if (user.error) return <Shell><ErrorState error={user.error} onRetry={user.reload} /></Shell>
  if (user.data?.role !== role) {
    return <Shell><Empty title="Not available for this account" to="/login" action="Switch account">This page is for {label} accounts.</Empty></Shell>
  }
  return children(user.data)
}
