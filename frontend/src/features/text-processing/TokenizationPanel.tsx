import type { TokenInfo } from '../../services/textProcessing'
import { humanize } from './labels'

export default function TokenizationPanel({ tokens }: { tokens: TokenInfo[] }) {
  return (
    <section className="tp-section" aria-labelledby="tp-tokens-title">
      <h2 id="tp-tokens-title">Tokenization</h2>
      <p className="tp-note">
        Written tokens only. Attached conjunctions, articles and pronouns are
        NOT split off: that is morphological analysis, which comes later.
      </p>

      {tokens.length === 0 ? (
        <p>No tokens were found.</p>
      ) : (
        <div className="tp-scroll">
          <table className="tp-table">
            <thead>
              <tr>
                <th>#</th>
                <th>Token</th>
                <th>Span (start to end)</th>
                <th>Type</th>
              </tr>
            </thead>
            <tbody>
              {tokens.map((t) => (
                <tr key={t.index}>
                  <td>{t.index}</td>
                  <td>
                    <span className="ar-scholar tp-token" lang="ar" dir="auto">
                      {t.text}
                    </span>
                  </td>
                  <td className="tp-mono">
                    {t.start} to {t.end}
                  </td>
                  <td>{humanize(t.token_type)}</td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      )}
    </section>
  )
}