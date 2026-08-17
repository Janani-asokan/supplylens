import { AlertTriangle, RefreshCw } from 'lucide-react'

export function LoadingState({ label = 'Mapping your supply network' }: { label?: string }) {
  return <div className="status-card" role="status"><span className="loader" /><div><strong>{label}</strong><p>Following connections across the graph...</p></div></div>
}

export function ErrorState({ message, onRetry }: { message: string; onRetry: () => void }) {
  return <div className="status-card error-state" role="alert"><AlertTriangle size={22} /><div><strong>We hit a roadblock</strong><p>{message}</p><button className="text-button" onClick={onRetry}><RefreshCw size={15} /> Try again</button></div></div>
}

export function EmptyState({ title, message }: { title: string; message: string }) {
  return <div className="empty-state"><div className="empty-orbit" /><strong>{title}</strong><p>{message}</p></div>
}

