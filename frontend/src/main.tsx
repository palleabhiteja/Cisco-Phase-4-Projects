import { useEffect, useState } from 'react'
import { createRoot } from 'react-dom/client'
import { Activity, ArrowDownRight, ArrowUpRight, Boxes, CircleAlert, Network, RefreshCw, Router, Server, Workflow } from 'lucide-react'
import './style.css'

type Device = {
  device_id: string
  name: string
  device_type: string
  ip_address: string
  status: 'online' | 'offline'
}

function App() {
  const [devices, setDevices] = useState<Device[]>([])
  const [loading, setLoading] = useState(true)
  const [error, setError] = useState('')
  const [updatedAt, setUpdatedAt] = useState<Date | null>(null)

  async function loadDevices(signal?: AbortSignal) {
    setLoading(true)
    setError('')
    try {
      const response = await fetch('/devices', { signal })
      if (!response.ok) throw new Error(`Request failed (${response.status})`)
      const data: Device[] = await response.json()
      if (!Array.isArray(data)) throw new Error('Unexpected response from the server')
      setDevices(data)
      setUpdatedAt(new Date())
    } catch (caught) {
      if (signal?.aborted) return
      setError(caught instanceof Error ? caught.message : 'Unable to load devices')
    } finally {
      if (!signal?.aborted) setLoading(false)
    }
  }

  useEffect(() => {
    const controller = new AbortController()
    void loadDevices(controller.signal)
    return () => controller.abort()
  }, [])

  const online = devices.filter((device) => device.status === 'online').length
  const offline = devices.filter((device) => device.status === 'offline').length
  const summary = [
    { label: 'Total devices', value: devices.length, icon: Boxes, tone: 'neutral', detail: 'In your inventory' },
    { label: 'Online devices', value: online, icon: ArrowUpRight, tone: 'online', detail: 'Reported online' },
    { label: 'Offline devices', value: offline, icon: ArrowDownRight, tone: 'offline', detail: 'Reported offline' },
  ]

  return (
    <div className="app-shell">
      <header className="topbar">
        <div className="topbar-inner">
          <div className="brand"><span className="brand-mark"><Activity size={21} strokeWidth={2.5} /></span><span>netpulse<span className="brand-dot">.</span></span></div>
          <div className="topbar-right"><span className="topbar-label">NETWORK OPERATIONS</span><span className="header-divider" /><span className="workspace-dot" /> Workspace</div>
        </div>
      </header>

      <main className="container">
        <div className="breadcrumb"><span>WORKSPACE</span><span>/</span><strong>OVERVIEW</strong></div>
        <section className="page-heading">
          <div><div className="eyebrow"><span className="eyebrow-line" /> NETWORK OVERVIEW</div><h1>Device inventory<span>.</span></h1><p>A clear view of the devices on your network.</p></div>
          <button className="refresh-button" type="button" onClick={() => void loadDevices()} disabled={loading} title="Refresh inventory"><RefreshCw size={16} className={loading ? 'spinning' : ''} /> Refresh</button>
        </section>

        <div className="section-heading"><div><span className="section-number">01</span><h2>At a glance</h2></div><span className="section-meta">INVENTORY SUMMARY</span></div>
        <section className="stats" aria-label="Device summary" aria-busy={loading}>
          {summary.map(({ label, value, icon: Icon, tone, detail }) => <article className={`stat ${tone}`} key={label}>
            <div className="stat-top"><span>{label}</span><span className="stat-icon"><Icon size={18} /></span></div>
            <div className="stat-value">{loading && !updatedAt ? '—' : error ? '—' : value.toString().padStart(2, '0')}</div>
            <div className="stat-detail"><span className="small-dot" />{detail}</div>
          </article>)}
        </section>

        <div className="section-heading inventory-heading"><div><span className="section-number">02</span><h2>All devices</h2><span className="count">{error ? '—' : devices.length}</span></div><span className="section-meta">{updatedAt ? `UPDATED ${updatedAt.toLocaleTimeString([], { hour: '2-digit', minute: '2-digit' })}` : 'DEVICE INVENTORY'}</span></div>
        <section className="inventory" aria-label="Device inventory" aria-busy={loading}>
          {error ? <div className="state" role="alert"><CircleAlert size={25} /><strong>Unable to load devices</strong><span>{error}. Check that the API is running, then try again.</span><button type="button" onClick={() => void loadDevices()}>Try again</button></div> : loading && !updatedAt ? <div className="state" role="status"><RefreshCw className="spinning" size={24} /><strong>Loading inventory</strong><span>Connecting to your devices...</span></div> : devices.length === 0 ? <div className="state"><Network size={25} /><strong>No devices found</strong><span>Your inventory is currently empty.</span></div> : <div className="table-scroll"><table>
            <thead><tr><th>DEVICE</th><th>TYPE</th><th>IP ADDRESS</th><th>DEVICE ID</th><th>STATUS</th></tr></thead>
            <tbody>{devices.map((device) => {
              const Icon = device.device_type.toLowerCase() === 'server' ? Server : device.device_type.toLowerCase() === 'switch' ? Workflow : Router
              return <tr key={device.device_id}><td><div className="device-name"><span className="device-icon"><Icon size={17} /></span><span>{device.name}</span></div></td><td className="device-type">{device.device_type}</td><td className="mono">{device.ip_address}</td><td className="mono device-id" title={device.device_id}>{device.device_id}</td><td><span className={`status ${device.status}`}><span />{device.status}</span></td></tr>
            })}</tbody>
          </table></div>}
          {!error && devices.length > 0 && <div className="table-footer"><span>Showing <strong>{devices.length}</strong> devices</span><span><span className="footer-dot" /> Inventory synced</span></div>}
        </section>
        <footer><span>NETPULSE <span className="brand-dot">/</span> NETWORK OPERATIONS</span><span>DEVICE INVENTORY</span></footer>
      </main>
    </div>
  )
}

createRoot(document.getElementById('root')!).render(<App />)