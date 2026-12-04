import { formatPrice, getOrderStatusReport, getPopularItemsReport, getRevenueReport, orderStatusLabel } from '../api'
import { useFetch } from '../useFetch'
import { Empty, ErrorState, Loading } from './States'

function ReportSection({ index, title, report, children }) {
  return (
    <div className="stack" style={{ '--stack': 'var(--s-5)' }}>
      <div className="stack" style={{ '--stack': 'var(--s-3)' }}>
        <span className="eyebrow"><b>#{index}</b>Report</span>
        <h2 className="h3">{title}</h2>
      </div>
      {report.loading && <Loading>Crunching the numbers.</Loading>}
      {report.error && <ErrorState error={report.error} onRetry={report.reload} />}
      {report.data && children(report.data)}
    </div>
  )
}

function Revenue({ rows }) {
  if (!rows.length) return <Empty title="No restaurants">There is nothing to report yet.</Empty>
  const total = rows.reduce((sum, row) => sum + row.revenue, 0)
  return (
    <>
      {rows.length > 1 && (
        <dl className="grid grid--3" style={{ gap: 'var(--s-4) var(--s-5)' }}>
          <div className="fact"><dt className="micro">Total revenue</dt><dd className="h3 num">{formatPrice(total)}</dd></div>
          <div className="fact"><dt className="micro">Orders</dt><dd className="h3 num">{rows.reduce((sum, row) => sum + row.order_count, 0)}</dd></div>
        </dl>
      )}
      <ul className="work-list">
        {rows.map((row) => (
          <li key={row.restaurant_id}>
            <div className="work work--text">
              <span className="work__idx eyebrow">{row.restaurant_id}</span>
              <div className="work__body">
                <h3 className="h3 work__title">{row.restaurant_name ?? `Restaurant ${row.restaurant_id}`}</h3>
                <p className="small muted">{row.order_count} {row.order_count === 1 ? 'order' : 'orders'}</p>
              </div>
              <div className="work__meta"><p className="work__price num">{formatPrice(row.revenue)}</p></div>
            </div>
          </li>
        ))}
      </ul>
    </>
  )
}

function PopularItems({ rows, showRestaurant }) {
  if (!rows.length) return <Empty title="No orders yet">Items show up here once customers start ordering.</Empty>
  return (
    <ul className="work-list">
      {rows.map((row, i) => (
        <li key={`${row.restaurant_id}-${row.item_id}`}>
          <div className="work work--text">
            <span className="work__idx eyebrow">{i + 1}</span>
            <div className="work__body">
              <h3 className="h3 work__title">{row.item_name}</h3>
              {showRestaurant && <p className="small muted">{row.restaurant_name ?? `Restaurant ${row.restaurant_id}`}</p>}
            </div>
            <div className="work__meta"><p className="work__price num">{row.quantity_ordered} ordered</p></div>
          </div>
        </li>
      ))}
    </ul>
  )
}

function OrderStatus({ rows }) {
  return (
    <dl className="grid grid--3" style={{ gap: 'var(--s-4) var(--s-5)' }}>
      {rows.map((row) => (
        <div className="fact" key={row.status}>
          <dt className="micro">{orderStatusLabel(row.status)}</dt>
          <dd className="h3 num">{row.count}</dd>
        </div>
      ))}
    </dl>
  )
}

export default function Reports({ restaurantId = null, showRestaurant = false }) {
  const revenue = useFetch(() => getRevenueReport(restaurantId), [restaurantId])
  const popular = useFetch(() => getPopularItemsReport(restaurantId), [restaurantId])
  const status = useFetch(() => getOrderStatusReport(restaurantId), [restaurantId])

  return (
    <div className="stack" style={{ '--stack': 'var(--s-9)' }}>
      <p className="small muted measure">Read-only. Cancelled orders are not counted. Revenue is food sales before taxes and the service charge.</p>
      <ReportSection index={1} title="Revenue" report={revenue}>
        {(rows) => <Revenue rows={rows} />}
      </ReportSection>
      <ReportSection index={2} title="Most-ordered items" report={popular}>
        {(rows) => <PopularItems rows={rows} showRestaurant={showRestaurant} />}
      </ReportSection>
      <ReportSection index={3} title="Orders by status" report={status}>
        {(rows) => <OrderStatus rows={rows} />}
      </ReportSection>
    </div>
  )
}
