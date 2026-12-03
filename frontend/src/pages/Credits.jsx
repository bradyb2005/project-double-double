import { allPhotos } from '../foodImages'

const photoGroups = allPhotos.reduce((groups, photo) => {
  const group = groups.get(photo.restaurant) ?? []
  group.push(photo)
  groups.set(photo.restaurant, group)
  return groups
}, new Map())

export default function Credits() {
  return (
    <section className="section mode-paper credits-section">
      <title>Credits | Double Double</title>
      <div className="wrap stack" style={{ '--stack': 'var(--s-7)' }}>
        <div className="stack" style={{ '--stack': 'var(--s-4)' }}>
          <h1 className="h3">Credits</h1>
          <p className="measure muted">
            Restaurant logos and food photos are credited below.
          </p>
        </div>
        {[...photoGroups].map(([restaurant, photos]) => (
          <section className="stack" style={{ '--stack': 'var(--s-4)' }} key={restaurant}>
            <h2 className="h3">{restaurant}</h2>
            <ul className="credits-grid">
              {photos.map((p) => (
                <li className="credits" key={p.src}>
                  <img className={`credits__thumbnail${p.src.startsWith('/logos/') ? ' credits__thumbnail--logo' : ''}`} src={p.src} alt="" loading="lazy" />
                  <div className="credits__text">
                    <a className="link" href={p.page} target="_blank" rel="noreferrer">{p.title}</a>
                    <p className="small muted">
                      {p.author} / {p.licenseUrl ? <a href={p.licenseUrl} target="_blank" rel="noreferrer">{p.license}</a> : p.license}
                      {p.changes && ` / ${p.changes}`}
                    </p>
                  </div>
                </li>
              ))}
            </ul>
          </section>
        ))}
      </div>
    </section>
  )
}
