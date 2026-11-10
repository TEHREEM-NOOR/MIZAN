import { useApi } from '../../hooks/useApi'
import ErrorState from '../../components/ErrorState'
import LoadingState from '../../components/LoadingState'
import { getWfgRules } from '../../services/lexicon'
import ProvenanceView from './ProvenanceView'
import { OPERATOR_LABEL } from './labels'
export default function WfgRulesPanel() {
  const { state, reload } = useApi(getWfgRules)
  return (
    <section className="lx-surface lx-surface--research" aria-label="Word-Formatives Grammar rules">
      <h2>Word-Formatives Grammar rules</h2>
      <p className="lx-muted">
        Declarative grammar-lexis relations between lexical nuclei and extension formatives
        (entails, excludes, is compatible with).
      </p>
      {state.status === 'loading' && <LoadingState message="Loading WFG rules..." />}
      {state.status === 'error' && <ErrorState message={state.error.message} onRetry={reload} />}
      {state.status === 'success' &&
        (state.data.length === 0 ? (
          <p className="lx-muted">No WFG rules are registered.</p>
        ) : (
          <div className="lx-table-wrap">
            <table className="lx-table">
              <thead>
                <tr>
                  <th>Rule</th>
                  <th>Relation</th>
                  <th>Description</th>
                  <th>Provenance</th>
                </tr>
              </thead>
              <tbody>
                {state.data.map((rule) => (
                  <tr key={rule.rule_id}>
                    <td className="lx-mono">{rule.rule_id}</td>
                    <td>
                      {rule.source_context} <strong>{OPERATOR_LABEL[rule.operator]}</strong>{' '}
                      {rule.target_constraint}
                    </td>
                    <td>{rule.description}</td>
                    <td>
                      <ProvenanceView provenance={rule.provenance} />
                    </td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
        ))}
    </section>
  )
}