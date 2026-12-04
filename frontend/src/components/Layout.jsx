import { useEffect, useRef, useState } from 'react'
import { Link, NavLink, Navigate, Outlet, useLocation, useNavigate } from 'react-router-dom'
import { ROLES, roleOf } from '../roles'
import {
  SESSION_EXPIRED_EVENT, clearAccessToken, expireAccessToken, getAccessToken, getAuthenticatedUserId, getUser,
} from '../api'
import { cartCount, refreshCart, useServerCart } from '../cartStore'
import { Loading } from './States'

export default function Layout() {
  const [open, setOpen] = useState(false)
  const [sessionExpired, setSessionExpired] = useState(false)
  const [profile, setProfile] = useState(null)
  const userRevision = useRef(0)
  const sessionDialog = useRef(null)
  const { pathname, state } = useLocation()
  const navigate = useNavigate()
  const { cart } = useServerCart()
  const count = cartCount(cart)
  const token = getAccessToken()
  const signedIn = Boolean(token)
  const userId = getAuthenticatedUserId()
  useEffect(() => {
    const onExpired = () => {
      setOpen(false)
      setSessionExpired(true)
      refreshCart().catch((error) => console.error('Unable to refresh cart:', error))
    }
    window.addEventListener(SESSION_EXPIRED_EVENT, onExpired)
    return () => window.removeEventListener(SESSION_EXPIRED_EVENT, onExpired)
  }, [])
  // Refetch on every page change so the badge follows login, logout and checkout.
  useEffect(() => {
    if (token && !userId) expireAccessToken(token)
    refreshCart().catch(() => {})
  }, [pathname, token, userId])
  useEffect(() => {
    const dialog = sessionDialog.current
    if (sessionExpired && !dialog.open) dialog.showModal()
    if (!sessionExpired && dialog.open) dialog.close()
  }, [sessionExpired])
  useEffect(() => {
    let active = true
    const revision = userRevision.current
    if (!token || !userId) return () => { active = false }
    getUser(userId).then(
      (data) => { if (active && revision === userRevision.current) setProfile({ token, user: data }) },
      () => { if (active && revision === userRevision.current) setProfile({ token, error: 'Unable to load account name.' }) },
    )
    return () => { active = false }
  }, [token, userId])
  const user = profile?.token === token ? profile.user : null
  const userError = signedIn && !userId ? 'Unable to load account name.' : profile?.token === token ? profile.error : ''
  const accountName = user?.id === userId ? `${user.firstname} ${user.lastname}`.trim() : ''
  const isRestaurantOwner = Boolean(signedIn && user?.role === 'restaurant')
  const isAdmin = Boolean(signedIn && user?.role === 'admin')
  const isDriver = Boolean(signedIn && user?.role === 'driver')
  const homePath = isAdmin ? '/admin' : isRestaurantOwner ? '/owner' : isDriver ? '/driver' : '/'
  const isOwnerRoute = pathname === '/owner' || pathname.startsWith('/owner/')
  const ownerAllowed = user?.role === 'restaurant' || user?.role === 'admin'
  const role = isAdmin
    ? 'admin'
    : isRestaurantOwner
    ? 'owner'
    : isDriver
    ? 'driver'
    : pathname.replace(/\/+$/, '') === '/credits'
      ? (state?.creditsRole === 'owner' ? 'owner' : 'customer')
      : (roleOf(pathname) ?? 'customer')

  useEffect(() => {
    if (isAdmin) {
      document.documentElement.dataset.hue = 'gold'
    } else if (isRestaurantOwner) {
      document.documentElement.dataset.hue = 'cobalt'
    } else if (isDriver) {
      document.documentElement.dataset.hue = 'pine'
    } else {
      document.documentElement.dataset.hue = 'rubric'
    }
  }, [isAdmin, isRestaurantOwner, isDriver])
  function onUserUpdated(updated) {
    userRevision.current += 1
    setProfile({ token, user: updated })
  }
  const links = (role ? ROLES[role].nav : []).map((l) => ({
    ...l, label: l.to === '/customer/cart' && count ? `Cart (${count})` : l.label,
  }))

  // Keep the page behind the open panel inert. Links inside the panel close it.
  useEffect(() => {
    document.body.classList.toggle('menu-open', open)
    document.querySelectorAll('main, footer, .skip').forEach((el) => { el.inert = open })
    if (!open) return
    const onKey = (e) => e.key === 'Escape' && setOpen(false)
    const wide = matchMedia('(min-width: 1024px)')
    const onWide = (m) => m.matches && setOpen(false)
    document.addEventListener('keydown', onKey)
    wide.addEventListener('change', onWide)
    return () => {
      document.removeEventListener('keydown', onKey)
      wide.removeEventListener('change', onWide)
    }
  }, [open])

  useEffect(() => {
    if (isRestaurantOwner && pathname.startsWith('/customer')) {
      navigate(pathname === '/customer/account' ? '/owner/account' : '/owner', { replace: true })
    }
    // Admins only see admin pages: send customer and owner URLs to the admin equivalent.
    if (isAdmin && (pathname.startsWith('/customer') || pathname.startsWith('/owner'))) {
      navigate(pathname.endsWith('/account') ? '/admin/account' : '/admin', { replace: true })
    }
        // Drivers only see driver pages.
    if (isDriver && (pathname.startsWith('/customer') || pathname.startsWith('/owner') || pathname.startsWith('/admin'))) {
      navigate(pathname.endsWith('/account') ? '/driver/account' : '/driver', { replace: true })
    }
  }, [isAdmin, isDriver, isRestaurantOwner, pathname, navigate])
 

  // New route starts at the top.
  useEffect(() => { if (!window.location.hash) window.scrollTo(0, 0) }, [pathname])

  const accountLink = signedIn
    ? { to: isAdmin ? '/admin/account' : isRestaurantOwner ? '/owner/account' : isDriver ? '/driver/account' : '/customer/account', label: 'My account' }
    : { to: '/login', label: 'Sign in' }

  function signOut() {
    if (!window.confirm('Are you sure you want to sign out?')) return
    clearAccessToken()
    setOpen(false)
    navigate('/login')
  }

  function finishExpiredSession(destination) {
    setSessionExpired(false)
    navigate(destination)
  }

  return (
    <>
      <a className="skip" href="#main">Skip to content</a>

      <header className="header mode-field">
        <div className="wrap header__bar">
          <div className="header__brand">
            <Link className="wordmark" to={homePath} aria-label="Double Double, home">Double Double</Link>
            {role && <span className="micro">//{ROLES[role].label}</span>}
          </div>
          <nav aria-label="Primary">
            <div className="nav-links">
              {links.map((l) => (
                <NavLink key={l.to} to={l.to} end={l.end}>{l.label}</NavLink>
              ))}
              {signedIn && <NavLink to={accountLink.to}>{accountLink.label}</NavLink>}
            </div>
          </nav>
          {signedIn ? (
            <div className="nav-links header__session">
              <button className="btn btn--sm" type="button" onClick={signOut}>Sign out</button>
              {accountName && <span className="header__user">Logged in as: {accountName}</span>}
              {userError && <span className="header__user" role="alert">{userError}</span>}
            </div>
          ) : (
            <Link className="btn btn--sm nav-links" to={accountLink.to}>{accountLink.label}</Link>
          )}
          <button
            className="btn btn--ghost menu-toggle" type="button"
            aria-expanded={open} aria-controls="menu" onClick={() => setOpen(!open)}
          >
            <span className="menu-toggle__open">Menu</span>
            <span className="menu-toggle__close">Close</span>
          </button>
        </div>
        <div className="menu-panel" id="menu" hidden={!open}>
          {links.map((l, i) => (
            <Link key={l.to} className="menu-link" to={l.to} onClick={() => setOpen(false)}>{l.label} <span>0{i + 1}</span></Link>
          ))}
          <Link className="menu-link" to={accountLink.to} onClick={() => setOpen(false)}>{accountLink.label} <span>0{links.length + 1}</span></Link>
          {signedIn && (
            <>
              {accountName && <p className="small">Logged in as: {accountName}</p>}
              {userError && <p className="small" role="alert">{userError}</p>}
              <button className="menu-link" type="button" onClick={signOut}>Sign out <span>0{links.length + 2}</span></button>
            </>
          )}
        </div>
      </header>

      <main id="main" tabIndex={-1}>
        {isOwnerRoute && (!signedIn || !userId) ? (
          <Navigate to="/login" replace />
        ) : isOwnerRoute && !user && !userError ? (
          <section className="section mode-paper"><div className="wrap"><Loading>Checking access.</Loading></div></section>
        ) : isOwnerRoute && (!ownerAllowed || userError) ? (
          <Navigate to="/customer" replace />
        ) : (
          <Outlet context={{ onUserUpdated, sessionExpired, user }} />
        )}
      </main>

      <dialog className="session-dialog mode-paper" ref={sessionDialog} aria-labelledby="session-expired-title" onCancel={(event) => event.preventDefault()}>
        <div className="stack" style={{ '--stack': 'var(--s-5)' }}>
          <h2 className="h3" id="session-expired-title">You&apos;ve been inactive too long. Please sign in again.</h2>
          <div className="btn-row">
            <button className="btn" type="button" onClick={() => finishExpiredSession('/login')}>Sign In Again</button>
            <button className="btn btn--ghost" type="button" onClick={() => finishExpiredSession('/customer')}>Stay signed out</button>
          </div>
        </div>
      </dialog>

      <footer>
        <div className="section mode-paper footer-solid">
          <div className="wrap">
            <div className="footer-row">
              <span className="eyebrow">Double Double / Kelowna, BC / 2026</span>
              <nav aria-label="Footer" className="footer-row" style={{ gap: 'var(--s-1) var(--s-5)' }}>
                {links.map((l) => (
                  <Link key={l.to} className="eyebrow" to={l.to}>{l.label}</Link>
                ))}
                <Link className="eyebrow" to="/credits" state={{ creditsRole: role }}>Credits</Link>
              </nav>
            </div>
          </div>
        </div>
      </footer>
    </>
  )
}
