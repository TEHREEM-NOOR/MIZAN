import type { CharacterInfo } from '../../services/textProcessing'
import { humanize } from './labels'

// Marks are shown on a dotted circle so they are visible on their own.
function glyph(c: CharacterInfo): string {
  if (c.character_type === 'whitespace') return '\u2423'
  if (c.character_type === 'control' || c.character_type === 'formatting') {
    return '\u00b7'
  }
  if (c.is_combining_mark) return '\u25cc' + c.character
  return c.character
}

export default function CharacterInspector({
  characters,
}: {
  characters: CharacterInfo[]
}) {
  return (
    <section className="tp-section" aria-labelledby="tp-chars-title">
      <h2 id="tp-chars-title">Character inspection</h2>
      <p className="tp-note">
        One row per Unicode code point, in the original order. Positions are
        code point offsets.
      </p>
      <div className="tp-scroll">
        <table className="tp-table">
          <thead>
            <tr>
              <th>#</th>
              <th>Char</th>
              <th>Code point</th>
              <th>Unicode name</th>
              <th>Category</th>
              <th>Type</th>
              <th>Combining class</th>
            </tr>
          </thead>
          <tbody>
            {characters.map((c) => (
              <tr key={c.position}>
                <td>{c.position}</td>
                <td>
                  <span className="ar-scholar tp-glyph" lang="ar">
                    {glyph(c)}
                  </span>
                </td>
                <td className="tp-mono">{c.code_point}</td>
                <td className="tp-mono">{c.unicode_name ?? '(unnamed)'}</td>
                <td className="tp-mono">{c.unicode_category}</td>
                <td>
                  {humanize(c.character_type)}
                  {c.diacritic_name ? ` (${c.diacritic_name})` : ''}
                </td>
                <td>{c.combining_class}</td>
              </tr>
            ))}
          </tbody>
        </table>
      </div>
    </section>
  )
}