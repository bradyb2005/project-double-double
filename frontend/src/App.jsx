import { Navigate, Route, Routes } from 'react-router-dom'
import Layout from './components/Layout'
import Redirect from './components/Redirect'
import Credits from './pages/Credits'
import NotFound from './pages/NotFound'
import Browse from './pages/customer/Browse'
import RestaurantDetail from './pages/customer/RestaurantDetail'
import Cart from './pages/customer/Cart'
import Orders from './pages/customer/Orders'
import OrderTracker from './pages/customer/OrderTracker'
import OrderConfirmation from './pages/customer/OrderConfirmation'
import Deliveries from './pages/driver/Deliveries'
import Dashboard from './pages/owner/Dashboard'
import OwnerMenu from './pages/owner/OwnerMenu'
import ReorderMenu from './pages/owner/ReorderMenu'
import ReorderCategories from './pages/owner/ReorderCategories'
import AddRestaurant from './pages/owner/AddRestaurant'
import EditRestaurant from './pages/owner/EditRestaurant'
import AddMenuItem from './pages/owner/AddMenuItem'
import EditMenuItem from './pages/owner/EditMenuItem'
import OwnerReports from './pages/owner/OwnerReports'
import AdminReports from './pages/admin/AdminReports'
import AdminOrders from './pages/admin/AdminOrders'
import AdminUsers from './pages/admin/AdminUsers'
import AdminRestaurants from './pages/admin/AdminRestaurants'
import Login from './pages/Login'
import Register from './pages/Register'
import Account from './pages/customer/Account'

export default function App() {
  return (
    <Routes>
      <Route element={<Layout />}>
        <Route index element={<Navigate to="/customer" replace />} />
        <Route path="login" element={<Login />} />
        <Route path="register" element={<Register />} />

        <Route path="customer" element={<Browse />} />
        <Route path="customer/account" element={<Account />} />
        <Route path="customer/restaurants/:id" element={<RestaurantDetail />} />
        <Route path="customer/cart" element={<Cart />} />
        <Route path="customer/orders" element={<Orders />} />
        <Route path="customer/orders/:orderId" element={<OrderTracker />} />
        <Route path="customer/orders/confirmation/:orderId" element={<OrderConfirmation />} />
        <Route path="driver" element={<Deliveries />} />
        <Route path="driver/account" element={<Account />} />
        
        <Route path="owner" element={<Dashboard />} />
        <Route path="owner/account" element={<Account />} />
        <Route path="owner/menu" element={<OwnerMenu />} />
        <Route path="owner/menu/reorder" element={<ReorderMenu />} />
        <Route path="owner/menu/reorder-categories" element={<ReorderCategories />} />
        <Route path="owner/restaurants/new" element={<AddRestaurant />} />
        <Route path="owner/restaurant/edit" element={<EditRestaurant />} />
        <Route path="owner/restaurants/:id/menu/new" element={<AddMenuItem />} />
        <Route path="owner/restaurants/:id/menu/:itemId/edit" element={<EditMenuItem />} />
        <Route path="owner/reports" element={<OwnerReports />} />

        <Route path="admin" element={<AdminReports />} />
        <Route path="admin/orders" element={<AdminOrders />} />
        <Route path="admin/users" element={<AdminUsers />} />
        <Route path="admin/restaurants" element={<AdminRestaurants />} />
        <Route path="admin/account" element={<Account />} />




        <Route path="credits" element={<Credits />} />

        {/* URLs from before roles existed */}
        <Route path="restaurants/new" element={<Redirect to="/owner/restaurants/new" />} />
        <Route path="restaurants/:id" element={<Redirect to="/customer/restaurants/:id" />} />
        <Route path="restaurants/:id/menu/new" element={<Redirect to="/owner/restaurants/:id/menu/new" />} />
        <Route path="restaurants/:id/menu/:itemId/edit" element={<Redirect to="/owner/restaurants/:id/menu/:itemId/edit" />} />

        <Route path="*" element={<NotFound />} />
      </Route>
    </Routes>
  )
}
