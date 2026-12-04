import { allPhotos } from '../foodImages'

const developers = [
  { name: 'Liam Aniceto', src: '/developers/liam-aniceto.jpg' },
  { name: 'Brady Bracken', src: '/developers/brady-bracken.jpg' },
  { name: 'Advaith Madhu', src: '/developers/advaith-madhu.jpg' },
  { name: 'Caden Chandra', src: '/developers/caden-chandra.jpg' },
]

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
            All the awesome stuff that helped make this project happen!
          </p>
        </div>
        <section className="stack" style={{ '--stack': 'var(--s-4)' }}>
          <h2 className="h3">Developers</h2>
          <ul className="credits-grid">
            {developers.map((dev) => (
              <li className="credits credits--centered" key={dev.name}>
                <img className="credits__thumbnail credits__thumbnail--circle" src={dev.src} alt={dev.name} loading="lazy" />
                <div className="credits__text">
                  <p>{dev.name}</p>
                </div>
              </li>
            ))}
          </ul>
        </section>
        <section className="stack" style={{ '--stack': 'var(--s-6)' }}>
          <h2 className="h3">Restaurant Images</h2>
          {[...photoGroups].map(([restaurant, photos]) => (
            <section className="stack" style={{ '--stack': 'var(--s-4)' }} key={restaurant}>
              <h3 className="h4">{restaurant}</h3>
              <ul className="credits-grid">
                {photos.map((p) => (
                  <li className="credits" key={p.src}>
                    <img className={`credits__thumbnail${p.src.startsWith('/logos/') ? ' credits__thumbnail--logo' : ''}`} src={p.src} alt="" loading="lazy" />
                    <div className="credits__text">
                      {p.page ? <a className="link" href={p.page} target="_blank" rel="noreferrer">{p.title}</a> : <span>{p.title}</span>}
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
        </section>
      </div>
    </section>
  )
}
