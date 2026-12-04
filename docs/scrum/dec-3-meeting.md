# Scrum Logs for December 3 Meeting

**Attendees:**
Brady, Advaith, Liam, Caden

---

### Discussion

* Went around on what everyone finished since the M2 submission (Nov 20)
  * Brady: restaurant hours validation at checkout (UTC intervals, overnight hours) (#98), order retrieval for admins and restaurant owners (#105), menu grouping by category and menu/category reordering pages (#101), restaurant logos, the menu item photo upload, admin pages for all orders and users, and the M3 README update (#108)
  * Advaith: linked restaurant accounts to their restaurant (#100), `require_any_role` for multi-role access, the report service and routes for revenue, popular items and order status (#102), and the frontend report views for owners and admins (#103)
  * Caden: order status updates and the order lifecycle tests (#99)
  * Liam: driver role and `DriverService` for accepting and completing deliveries, the delivery endpoints and history, and a driver test account (PR #109, open)
* Reviewed PR #109 (driver role)
  * `require_driver_self` is defined in `routes/deliveries.py`; every other access check lives in `core/dependencies.py`, so it should move there
  * Check the role before the user ID, so non-drivers get "Only drivers can access deliveries" instead of the "own deliveries" message
  * Liam to make the changes, then merge after one more review
* Went through what is still missing for M3, mostly on the frontend
  * The order lifecycle (`update_order_status`) exists in the service but has no route, so restaurant owners can see orders on the dashboard but can't move them along (pending → in progress → ready for delivery), and customers can't cancel a pending order
  * The driver role has no frontend yet: drivers need a page to see available deliveries, accept one and mark it delivered
  * Restaurant hours are validated at checkout but can't be set or edited from the restaurant form, so owners can only change them by hand in the JSON
  * Accounts: no way to deactivate your own account from the account page (the endpoint exists), and no forgot-password flow
  * Leftover demo code: `DemoNote.jsx` is unused and still says the backend has no orders API, `demoStore.js` only keeps the managed restaurant and a few helpers, and the old `/restaurants/...` redirect routes are no longer linked from anywhere
  * `npm run lint` still shows warnings in `ReorderMenu.jsx` and `ReorderCategories.jsx` (unused variables, setState in an effect)
* M3 submission
  * Need `docs/submissions/m3-release.md` like the M0 to M2 ones
  * Everyone to add PROVENANCE entries for their M3 work before the final PRs merge
  * Plan a full run-through of every role (customer, owner, admin, driver) on a fresh clone with `./start.sh` before submitting

---

### Tasks

- [ ] **Caden:** add a route for order status updates (owner/admin only) and status buttons on the owner dashboard; let customers cancel a pending order from the order tracker
- [ ] **Liam:** move `require_driver_self` into `core/dependencies.py` and finish PR #109; build the driver deliveries page (available deliveries, accept, mark delivered)
- [ ] **Brady:** forgot password with an emailed reset code; a "Deactivate account" button on the account page with a confirmation; a restaurant hours editor on the restaurant form
- [ ] **Advaith:** remove `DemoNote.jsx`, the unused demo store code and the old redirect routes; fix the lint warnings in the reorder pages; start the M3 submission doc
- [ ] **Everyone:** PROVENANCE entries for M3 work, and review each other's PRs before merging
- [ ] **Everyone:** full run-through of all four roles on a fresh clone before submission
