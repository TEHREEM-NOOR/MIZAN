import type { NormalizationInfo } from '../../services/textProcessing'

export default function NormalizationPanel({
  normalization,
}: {
  normalization: NormalizationInfo
}) {
  const applied = normalization.policy !== 'none'

  return (
    <section className="tp-section" aria-labelledby="tp-norm-title">
      <h2 id="tp-norm-title">Normalization</h2>
      <p className="tp-note">
        Policy: <strong className="tp-mono">{normalization.policy}</strong>
        {' '}
        ({normalization.profile} profile).{' '}
        {applied
          ? normalization.changed
            ? 'The text was changed. The original is kept unchanged.'
            : 'The policy was applied but the text did not change.'
          : 'No normalization was applied. The text is exactly as entered.'}
      </p>

      <div className="tp-compare">
        <div>
          <h3>Original</h3>
          <p className="ar-scholar tp-compare-text" lang="ar" dir="rtl">
            {normalization.original_text}
          </p>
          <p className="tp-note">{normalization.length_before} characters</p>
        </div>
        <div>
          <h3>Result</h3>
          <p className="ar-scholar tp-compare-text" lang="ar" dir="rtl">
            {normalization.normalized_text}
          </p>
          <p className="tp-note">{normalization.length_after} characters</p>
        </div>
      </div>

      {normalization.warnings.length > 0 && (
        <ul className="tp-warnings" aria-label="Normalization warnings">
          {normalization.warnings.map((w) => (
            <li key={w}>{w}</li>
          ))}
        </ul>
      )}
    </section>
  )
}