// Which pages belong to which role. The first URL segment picks the role.
export const ROLES = {
  customer: {
    label: 'Customer',
    nav: [
      { to: '/customer', label: 'Restaurants', end: true },
      { to: '/customer/cart', label: 'Cart' },
      { to: '/customer/orders', label: 'Orders' },
    ],
  },
  owner: {
    label: 'Restaurant owner',
    nav: [
      { to: '/owner', label: 'My Restaurant', end: true },
      { to: '/owner/restaurants/new', label: 'Add restaurant' },
      { to: '/owner/reports', label: 'Reports' },
    ],
  },
    driver: {
    label: 'Driver',
    nav: [{ to: '/driver', label: 'Deliveries', end: true }],
  },
  admin: {
    label: 'Admin',
    nav: [
      { to: '/admin', label: 'Reports', end: true },
      { to: '/admin/orders', label: 'All orders' },
      { to: '/admin/restaurants', label: 'Restaurants' },
      { to: '/admin/users', label: 'Users' },
    ],
  },
}

export const roleOf = (pathname) => {
  const first = pathname.split('/')[1]
  return ROLES[first] ? first : null
}
