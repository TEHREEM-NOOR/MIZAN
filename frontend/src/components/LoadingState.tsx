import './feedback.css'

export default function LoadingState({ message = 'Loading…' }: { message?: string }) {
  return (
    <div className="feedback feedback-loading" role="status">
      <span className="spinner" aria-hidden="true" />
      {message}
    </div>
  )
}