import type { OrthographyInfo } from '../../services/textProcessing'
import { humanize } from './labels'

export default function OrthographyPanel({
  orthography,
  summary,
}: {
  orthography: OrthographyInfo[]
  summary: Record<string, number>
}) {
  return (
    <section className="tp-section" aria-labelledby="tp-ortho-title">
      <h2 id="tp-ortho-title">Orthographic classification</h2>
      <p className="tp-note">
        The role of each character in the Arabic writing system. This is not
        morphology: an alif is labelled as an alif, nothing more.
      </p>

      <ul className="tp-chips" aria-label="Category counts">
        {Object.entries(summary).map(([category, count]) => (
          <li key={category} className="tp-chip">
            {humanize(category)}: <strong>{count}</strong>
          </li>
        ))}
      </ul>

      <div className="tp-scroll">
        <table className="tp-table">
          <thead>
            <tr>
              <th>#</th>
              <th>Char</th>
              <th>Category</th>
              <th>Family</th>
              <th>Notes</th>
            </tr>
          </thead>
          <tbody>
            {orthography.map((o) => (
              <tr key={o.position}>
                <td>{o.position}</td>
                <td>
                  <span className="ar-scholar tp-glyph" lang="ar">
                    {o.family === 'whitespace' ? '\u2423' : o.character}
                  </span>
                </td>
                <td>{humanize(o.category)}</td>
                <td>{humanize(o.family)}</td>
                <td>
                  {o.is_quranic_specific && (
                    <span className="tp-badge tp-badge-quranic">Quranic-specific</span>
                  )}
                  {o.is_ordinary_diacritic && (
                    <span className="tp-badge">Ordinary diacritic</span>
                  )}
                  {o.is_arabic_punctuation && (
                    <span className="tp-badge">Arabic punctuation</span>
                  )}
                </td>
              </tr>
            ))}
          </tbody>
        </table>
      </div>
    </section>
  )
}