interface Props {
  text: string
  className?: string
}
export default function ArabicText({ text, className = '' }: Props) {
  return (
    <span className={`ar-scholar lx-arabic ${className}`.trim()} dir="rtl" lang="ar">
      {text}
    </span>
  )
}