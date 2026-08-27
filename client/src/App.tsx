import { Bell, HelpCircle, Search } from 'lucide-react'
import { useState } from 'react'
import { DashboardPage } from './pages/DashboardPage'
import { ProductPage } from './pages/ProductPage'
import { NetworkPage } from './pages/NetworkPage'
import { ScenariosPage } from './pages/ScenariosPage'
import { LoginPage } from './pages/LoginPage'
import { endReviewerSession, hasReviewerSession } from './auth'

type View = 'overview' | 'network' | 'scenarios'

export default function App() {
  const [selectedProduct, setSelectedProduct] = useState<string | null>(null)
  const [view, setView] = useState<View>('overview')
  const [authenticated, setAuthenticated] = useState(hasReviewerSession)
  const navigate = (next: View) => { setSelectedProduct(null); setView(next) }
  if (!authenticated) return <div className="app-shell"><LoginPage onAuthenticated={() => setAuthenticated(true)} /></div>
  const signOut = () => { endReviewerSession(); setAuthenticated(false) }
  return <div className="app-shell">
    <header className="topbar"><button className="brand" onClick={() => navigate('overview')} aria-label="SupplyLens home"><span className="brand-mark"><i /><i /><i /></span><span>Supply<strong>Lens</strong></span></button><nav aria-label="Primary navigation"><button className={view === 'overview' ? 'active' : ''} onClick={() => navigate('overview')}>Overview</button><button className={view === 'network' ? 'active' : ''} onClick={() => navigate('network')}>Network</button><button className={view === 'scenarios' ? 'active' : ''} onClick={() => navigate('scenarios')}>Scenarios</button></nav><div className="topbar-actions"><button aria-label="Search"><Search size={18} /></button><button aria-label="Help"><HelpCircle size={18} /></button><button aria-label="Notifications"><Bell size={18} /><i /></button><button className="avatar-button" onClick={signOut} title="Sign out reviewer" aria-label="Sign out"><span className="avatar">SL</span></button></div></header>
    <main>{selectedProduct ? <ProductPage productId={selectedProduct} onBack={() => setSelectedProduct(null)} /> : view === 'network' ? <NetworkPage /> : view === 'scenarios' ? <ScenariosPage /> : <DashboardPage onSelectProduct={setSelectedProduct} />}</main>
    <footer><span>SupplyLens</span><p>Graph-powered clarity for resilient supply chains.</p><span>Data refreshed from CognoDB</span></footer>
  </div>
}
