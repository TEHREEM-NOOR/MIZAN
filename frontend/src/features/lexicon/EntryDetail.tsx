import type { ReactNode } from 'react'
import type { LexicalEntry, StoredStem } from '../../services/lexicon'
import ArabicText from './ArabicText'
import ProvenanceView from './ProvenanceView'
import {
  CATEGORY_LABEL,
  DECLENSION_LABEL,
  PLURAL_LABEL,
  POS_LABEL,
  RELATION_LABEL,
  ROLE_LABEL,
  STEM_STATUS_LABEL,
  TRANSITIVITY_LABEL,
} from './labels'
interface Props {
  entry: LexicalEntry
  entries: LexicalEntry[]
  onSelect: (entryId: string) => void
}
function yesNo(value: boolean): string {
  return value ? 'Yes' : 'No'
}
function Fact({ label, children }: { label: string; children: ReactNode }) {
  return (
    <div className="lx-fact">
      <dt>{label}</dt>
      <dd>{children}</dd>
    </div>
  )
}
function sortStems(stems: StoredStem[]): StoredStem[] {
  return [...stems].sort((a, b) => {
    if (a.stem_role !== b.stem_role) return a.stem_role.localeCompare(b.stem_role)
    return (a.preference_rank ?? 99) - (b.preference_rank ?? 99)
  })
}
export default function EntryDetail({ entry, entries, onSelect }: Props) {
  const nominal = entry.specifiers.nominal
  const verbal = entry.specifiers.verbal
  const stems = sortStems(entry.stems)
  const brokenPlurals = entry.stems.filter((s) => s.stem_role === 'broken_plural')
  return (
    <article className="lx-surface lx-surface--manuscript" aria-label="Lexical entry details">
      <header>
        <ArabicText text={entry.lemma} className="lx-lemma" />
        <p className="lx-unvocalized">
          Unvocalized: <ArabicText text={entry.unvocalized_lemma} />
        </p>
        <p className="lx-gloss">{entry.gloss ?? 'No gloss recorded.'}</p>
        <div>
          <span className="lx-tag">{POS_LABEL[entry.pos]}</span>{' '}
          <span className={`lx-tag ${entry.stem_category === 'type_2' ? 'lx-tag--rose' : 'lx-tag--jade'}`}>
            {CATEGORY_LABEL[entry.stem_category]}
          </span>{' '}
          <span className="lx-tag">
            {entry.entry_type === 'simple' ? 'Simple entry' : 'Morphological compound'}
          </span>{' '}
          <span className="lx-tag">{entry.profile.toUpperCase()}</span>
        </div>
        <p className="lx-muted lx-mono">{entry.entry_id}</p>
      </header>
      <section aria-label="Root and measure">
        <h3>Root and measure</h3>
        {entry.stem_category === 'type_1' ? (
          entry.root_letters ? (
            <p>
              Root: <ArabicText text={entry.root_letters.join(' ')} className="lx-root" />
              {entry.measure_id ? ` / measure ${entry.measure_id}` : ' / no measure asserted'}
            </p>
          ) : (
            <p className="lx-muted">Type 1 entry; no root recorded in this reference record.</p>
          )
        ) : (
          <p className="lx-muted">
            Type 2: stored as an independent lexical form. No root or measure is asserted.
          </p>
        )}
      </section>
      {entry.compound_info && (
        <section aria-label="Morphological compound">
          <h3>Morphological compound (lexical freezing)</h3>
          <dl className="lx-facts">
            <Fact label="Base stem">
              <ArabicText text={entry.compound_info.base_stem_form} />
            </Fact>
            <Fact label="Frozen extension">{entry.compound_info.frozen_extension_type}</Fact>
            <Fact label="Frozen morpheme">
              <ArabicText text={entry.compound_info.frozen_morpheme} />
            </Fact>
            <Fact label="Free stem available">{yesNo(entry.compound_info.free_stem_available)}</Fact>
          </dl>
          {entry.compound_info.lexical_notes && (
            <p className="lx-muted">{entry.compound_info.lexical_notes}</p>
          )}
        </section>
      )}
      <section aria-label="Stems">
        <h3>Stems ({stems.length})</h3>
        {brokenPlurals.length > 1 && (
          <p className="lx-note">
            {brokenPlurals.length} broken-plural alternatives are stored. They are ordered by
            their preference rank; none is discarded.
          </p>
        )}
        {stems.length === 0 ? (
          <p className="lx-muted">No stored stems.</p>
        ) : (
          <div className="lx-table-wrap">
            <table className="lx-table">
              <thead>
                <tr>
                  <th>Form</th>
                  <th>Role</th>
                  <th>Status</th>
                  <th>Rank</th>
                  <th>Class</th>
                  <th>Provenance</th>
                </tr>
              </thead>
              <tbody>
                {stems.map((stem) => (
                  <tr key={stem.stem_id}>
                    <td>
                      <ArabicText text={stem.form} />
                      <div className="lx-muted">
                        <ArabicText text={stem.unvocalized_form} />
                      </div>
                    </td>
                    <td>{ROLE_LABEL[stem.stem_role]}</td>
                    <td>
                      <span
                        className={`lx-tag ${
                          stem.stem_status === 'stored_stem'
                            ? 'lx-tag--teal'
                            : stem.stem_status === 'attested_variant'
                              ? 'lx-tag--rose'
                              : 'lx-tag--terracotta'
                        }`}
                      >
                        {STEM_STATUS_LABEL[stem.stem_status]}
                      </span>
                    </td>
                    <td>
                      {stem.preference_rank !== null ? (
                        <span className="lx-tag lx-tag--rose">Rank {stem.preference_rank}</span>
                      ) : (
                        <span className="lx-muted">-</span>
                      )}
                    </td>
                    <td>{stem.morphophonemic_class ?? '-'}</td>
                    <td>
                      <ProvenanceView provenance={stem.provenance} compact />
                    </td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
        )}
      </section>
      <section aria-label="Word specifiers">
        <h3>Word specifiers</h3>
        {nominal && (
          <dl className="lx-facts">
            <Fact label="Declension">{DECLENSION_LABEL[nominal.declension]}</Fact>
            <Fact label="Plural strategy">{PLURAL_LABEL[nominal.plural_strategy]}</Fact>
            <Fact label="Has broken plural">{yesNo(nominal.has_broken_plural)}</Fact>
            <Fact label="Admits sound plural">{yesNo(nominal.admits_sound_plural)}</Fact>
            <Fact label="Admits construct state">{yesNo(nominal.admits_construct_state)}</Fact>
            <Fact label="Animate">{yesNo(nominal.is_animate)}</Fact>
            <Fact label="Human">{yesNo(nominal.is_human)}</Fact>
            {nominal.requires_preposition && (
              <Fact label="Requires preposition">{nominal.requires_preposition}</Fact>
            )}
          </dl>
        )}
        {verbal && (
          <dl className="lx-facts">
            <Fact label="Transitivity">{TRANSITIVITY_LABEL[verbal.transitivity]}</Fact>
            <Fact label="Form I imperfective vowel (V2)">{verbal.form_1_vowel ?? '-'}</Fact>
            <Fact label="Hollow class">{verbal.hollow_class ?? '-'}</Fact>
            <Fact label="Admits passive">{yesNo(verbal.admits_passive)}</Fact>
            <Fact label="Admits imperative">{yesNo(verbal.admits_imperative)}</Fact>
            <Fact label="Human objects only">{yesNo(verbal.admits_human_object_only)}</Fact>
            <Fact label="Non-human objects only">{yesNo(verbal.admits_non_human_object_only)}</Fact>
            {verbal.preposition_subcategorization.length > 0 && (
              <Fact label="Prepositions">{verbal.preposition_subcategorization.join(', ')}</Fact>
            )}
          </dl>
        )}
        {!nominal && !verbal && <p className="lx-muted">No nominal or verbal specifiers.</p>}
        <p className="lx-muted">
          Borrowing: {yesNo(entry.specifiers.general.is_borrowing)}
          {entry.specifiers.general.notes ? `. ${entry.specifiers.general.notes}` : ''}
        </p>
      </section>
      {entry.relations.length > 0 && (
        <section aria-label="Lexical relations">
          <h3>Lexical relations</h3>
          <ul className="lx-relations">
            {entry.relations.map((relation) => {
              const target = entries.find((e) => e.entry_id === relation.target_entry_id)
              return (
                <li key={relation.target_entry_id}>
                  {RELATION_LABEL[relation.relation_type]}{' '}
                  {target ? (
                    <button
                      type="button"
                      className="lx-link"
                      onClick={() => onSelect(target.entry_id)}
                    >
                      <ArabicText text={target.lemma} /> ({POS_LABEL[target.pos]})
                    </button>
                  ) : (
                    <span className="lx-mono">{relation.target_entry_id}</span>
                  )}
                  {relation.notes && <span className="lx-muted"> {relation.notes}</span>}
                </li>
              )
            })}
          </ul>
        </section>
      )}
      <section aria-label="Provenance and verification">
        <h3>Provenance and verification</h3>
        <ProvenanceView provenance={entry.provenance} />
        <p className="lx-muted">
          Teacher verification: pending. It is not recorded in the lexical data model, so this
          page cannot show it as done.
        </p>
      </section>
    </article>
  )
}