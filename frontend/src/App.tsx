import { FormEvent, useEffect, useState } from 'react'
import { Activity, Plus, RefreshCw, Search, Server, Signal, WifiOff, X } from 'lucide-react'

type Device = {
  device_id: string
  name: string
  device_type: 'router' | 'switch' | 'server'
  ip_address: string
  status: 'online' | 'offline'
  location?: string | null
}

type Analytics = {
  devices: { total: number; online: number; offline: number }
  by_type_status: { device_type: string; status: string; count: number }[]
  total_alerts: number
  devices_needing_attention: number
  alerts_per_device: { device_id: string; name: string; alert_count: number }[]
  repeated_alert_devices: { device_id: string; name: string; alert_count: number }[]
  latest_alerts: { id: string; device_id: string; name: string; severity: string; message: string; created_at: string }[]
}

const API_URL = '/devices'

const emptyForm = {
  device_id: '',
  name: '',
  device_type: 'router' as Device['device_type'],
  ip_address: '',
  status: 'online' as Device['status'],
  location: '',
}

async function getDevices(params = ''): Promise<Device[]> {
  const response = await fetch(`${API_URL}${params}`)
  if (!response.ok) throw new Error(`Unable to load devices (${response.status})`)
  return response.json()
}

function isValidIPv4(value: string) {
  const parts = value.trim().split('.')
  return parts.length === 4 && parts.every((part) => /^\d{1,3}$/.test(part) && Number(part) <= 255)
}

export default function App() {
  const [analytics, setAnalytics] = useState<Analytics | null>(null)
  const [analyticsLoading, setAnalyticsLoading] = useState(true)
  const [analyticsError, setAnalyticsError] = useState('')
  const [devices, setDevices] = useState<Device[]>([])
  const [search, setSearch] = useState('')
  const [status, setStatus] = useState('')
  const [deviceType, setDeviceType] = useState('')
  const [loading, setLoading] = useState(true)
  const [error, setError] = useState('')
  const [success, setSuccess] = useState('')
  const [showForm, setShowForm] = useState(false)
  const [submitting, setSubmitting] = useState(false)
  const [form, setForm] = useState(emptyForm)
  const [formError, setFormError] = useState('')
  const [refreshKey, setRefreshKey] = useState(0)

  const loadSummary = async () => {
    setAnalyticsLoading(true)
    setAnalyticsError('')
    try {
      const response = await fetch('/analytics/devices')
      if (!response.ok) throw new Error(`Unable to load analytics (${response.status})`)
      setAnalytics(await response.json() as Analytics)
    } catch (cause) {
      setAnalytics(null)
      setAnalyticsError(cause instanceof Error ? cause.message : 'Unable to load analytics')
    } finally {
      setAnalyticsLoading(false)
    }
  }

  useEffect(() => {
    loadSummary()
  }, [])

  useEffect(() => {
    const controller = new AbortController()
    const params = new URLSearchParams()
    if (search.trim()) params.set('search', search.trim())
    if (status) params.set('status', status)
    if (deviceType) params.set('device_type', deviceType)

    setLoading(true)
    setError('')
    fetch(`${API_URL}${params.toString() ? `?${params}` : ''}`, { signal: controller.signal })
      .then(async (response) => {
        if (!response.ok) throw new Error(`Unable to load devices (${response.status})`)
        return response.json() as Promise<Device[]>
      })
      .then(setDevices)
      .catch((cause) => {
        if (cause.name !== 'AbortError') setError(cause instanceof Error ? cause.message : 'Unable to load devices')
      })
      .finally(() => { if (!controller.signal.aborted) setLoading(false) })

    return () => controller.abort()
  }, [search, status, deviceType, refreshKey])

  const clearFilters = () => {
    setSearch('')
    setStatus('')
    setDeviceType('')
  }

  const closeForm = () => {
    if (!submitting) {
      setShowForm(false)
      setFormError('')
    }
  }

  const submitDevice = async (event: FormEvent) => {
    event.preventDefault()
    setFormError('')

    if (!form.device_id.trim() || !form.name.trim() || !form.ip_address.trim()) {
      setFormError('Device ID, device name and IP address are required.')
      return
    }
    if (!isValidIPv4(form.ip_address)) {
      setFormError('Enter a valid IPv4 address.')
      return
    }

    setSubmitting(true)
    try {
      const response = await fetch(API_URL, {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({
          ...form,
          device_id: form.device_id.trim().toUpperCase(),
          name: form.name.trim(),
          ip_address: form.ip_address.trim(),
          location: form.location.trim() || null,
        }),
      })

      if (!response.ok) {
        const body = await response.json().catch(() => null)
        throw new Error(body?.detail || `Registration failed (${response.status})`)
      }

      setSuccess(`${form.device_id.trim().toUpperCase()} was registered successfully.`)
      setForm(emptyForm)
      setShowForm(false)
      const params = new URLSearchParams()
      if (search.trim()) params.set('search', search.trim())
      if (status) params.set('status', status)
      if (deviceType) params.set('device_type', deviceType)
      await Promise.all([loadSummary(), getDevices(params.toString() ? `?${params}` : '')])
        .then(([, refreshed]) => setDevices(refreshed))
    } catch (cause) {
      setFormError(cause instanceof Error ? cause.message : 'Unable to connect to NetPulse')
    } finally {
      setSubmitting(false)
    }
  }

  const total = analytics?.devices.total ?? '—'
  const online = analytics?.devices.online ?? '—'
  const offline = analytics?.devices.offline ?? '—'

  return (
    <main className="shell">
      <header className="topbar">
        <div className="brand"><Activity size={22} /><span>NetPulse</span></div>
        <button className="primary-button" onClick={() => { setForm(emptyForm); setFormError(''); setShowForm(true) }}>
          <Plus size={18} /> Add Device
        </button>
      </header>

      <section className="content">
        <div className="page-heading">
          <div>
            <p className="eyebrow">Network operations</p>
            <h1>Device Inventory</h1>
          </div>
          <button className="icon-button" aria-label="Refresh inventory" title="Refresh inventory" onClick={() => { loadSummary(); clearFilters(); setRefreshKey((key) => key + 1) }}>
            <RefreshCw size={18} />
          </button>
        </div>

        {success && <div className="notice success-notice" role="status">{success}<button aria-label="Dismiss" onClick={() => setSuccess('')}><X size={16} /></button></div>}
        {error && <div className="notice error-notice" role="alert">{error}</div>}

        <section className="summary-grid" aria-label="Inventory summary">
          <article className="summary-card"><div className="summary-icon neutral"><Server size={20} /></div><div><span>Total devices</span><strong>{total}</strong></div></article>
          <article className="summary-card"><div className="summary-icon online"><Signal size={20} /></div><div><span>Online</span><strong>{online}</strong></div></article>
          <article className="summary-card"><div className="summary-icon offline"><WifiOff size={20} /></div><div><span>Offline</span><strong>{offline}</strong></div></article>
        </section>

        <section className="analytics" aria-label="Analytics">
          {analyticsLoading ? <div className="analytics-state">Loading analytics...</div> : analyticsError ? (
            <div className="notice error-notice" role="alert">{analyticsError}</div>
          ) : analytics && (
            <>
              <div className="analytics-heading"><div><p className="eyebrow">Overview</p><h2>Device Analytics</h2></div><div className="legend"><span><i className="online-dot" />Online</span><span><i className="offline-dot" />Offline</span></div></div>
              <div className="distribution">
                {(['router', 'switch', 'server'] as const).map((type) => {
                  const rows = analytics.by_type_status.filter((row) => row.device_type === type)
                  const onlineCount = rows.find((row) => row.status === 'online')?.count ?? 0
                  const offlineCount = rows.find((row) => row.status === 'offline')?.count ?? 0
                  const count = onlineCount + offlineCount
                  return <div className="distribution-row" key={type}>
                    <strong>{type}</strong><div className="bar" aria-label={`${type}: ${onlineCount} online, ${offlineCount} offline`}><span className="bar-online" style={{ width: `${count ? onlineCount / count * 100 : 0}%` }} /><span className="bar-offline" style={{ width: `${count ? offlineCount / count * 100 : 0}%` }} /></div><span className="bar-count">{onlineCount} / {offlineCount}</span>
                  </div>
                })}
              </div>
              <div className="analytics-heading alert-heading"><div><p className="eyebrow">Network health</p><h2>Alert Analytics</h2></div><div className="alert-totals"><span><strong>{analytics.total_alerts}</strong> alerts</span><span><strong>{analytics.repeated_alert_devices.length}</strong> repeated devices</span></div></div>
              <div className="alert-layout">
                <div className="alert-section"><h3>Repeated alerts</h3>{analytics.repeated_alert_devices.length ? <div className="alert-table-wrap"><table><thead><tr><th>Device</th><th>Alerts</th></tr></thead><tbody>{analytics.repeated_alert_devices.map((device) => <tr key={device.device_id}><td><div className="device-name"><strong>{device.name}</strong><span>{device.device_id}</span></div></td><td>{device.alert_count}</td></tr>)}</tbody></table></div> : <p className="empty-analytics">No repeated alerts.</p>}</div>
                <div className="alert-section"><h3>Latest alerts</h3>{analytics.latest_alerts.length ? <div className="latest-alerts">{analytics.latest_alerts.map((alert) => <article className="alert-item" key={alert.id}><div><strong>{alert.name}</strong><span className="alert-severity">{alert.severity}</span></div><p>{alert.message}</p><small>{alert.device_id} · {new Date(alert.created_at).toLocaleString()}</small></article>)}</div> : <p className="empty-analytics">No alerts yet.</p>}</div>
              </div>
            </>
          )}
        </section>

        <section className="inventory">
          <div className="toolbar">
            <label className="search-field"><Search size={18} /><input value={search} onChange={(event) => setSearch(event.target.value)} placeholder="Search name or IP" /></label>
            <select aria-label="Status filter" value={status} onChange={(event) => setStatus(event.target.value)}>
              <option value="">All statuses</option><option value="online">Online</option><option value="offline">Offline</option>
            </select>
            <select aria-label="Device type filter" value={deviceType} onChange={(event) => setDeviceType(event.target.value)}>
              <option value="">All types</option><option value="router">Router</option><option value="switch">Switch</option><option value="server">Server</option>
            </select>
            <button className="text-button" onClick={clearFilters}>Clear Filters</button>
          </div>

          <div className="table-wrap">
            {loading ? <div className="state">Loading inventory...</div> : devices.length === 0 ? (
              <div className="state"><Server size={26} /><strong>No devices found</strong><span>Try changing or clearing your filters.</span></div>
            ) : (
              <table>
                <thead><tr><th>Device</th><th>Type</th><th>IP address</th><th>Status</th><th>Location</th></tr></thead>
                <tbody>{devices.map((device) => (
                  <tr key={device.device_id}>
                    <td><div className="device-name"><strong>{device.name}</strong><span>{device.device_id}</span></div></td>
                    <td><span className="type-label">{device.device_type}</span></td>
                    <td className="mono">{device.ip_address}</td>
                    <td><span className={`status ${device.status}`}><i />{device.status}</span></td>
                    <td>{device.location || '—'}</td>
                  </tr>
                ))}</tbody>
              </table>
            )}
          </div>
        </section>
      </section>

      {showForm && (
        <div className="modal-backdrop" role="presentation" onMouseDown={(event) => { if (event.target === event.currentTarget) closeForm() }}>
          <section className="modal" role="dialog" aria-modal="true" aria-labelledby="add-device-title">
            <div className="modal-header"><div><p className="eyebrow">Inventory</p><h2 id="add-device-title">Add Device</h2></div><button className="icon-button" aria-label="Close" onClick={closeForm}><X size={18} /></button></div>
            <form onSubmit={submitDevice}>
              {formError && <div className="notice error-notice" role="alert">{formError}</div>}
              <div className="form-grid">
                <label>Device ID<input value={form.device_id} onChange={(event) => setForm({ ...form, device_id: event.target.value })} placeholder="RTR-106" required /></label>
                <label>Device name<input value={form.name} onChange={(event) => setForm({ ...form, name: event.target.value })} placeholder="Chennai-Edge-Router" required /></label>
                <label>Device type<select value={form.device_type} onChange={(event) => setForm({ ...form, device_type: event.target.value as Device['device_type'] })}><option value="router">Router</option><option value="switch">Switch</option><option value="server">Server</option></select></label>
                <label>IP address<input value={form.ip_address} onChange={(event) => setForm({ ...form, ip_address: event.target.value })} placeholder="192.168.80.10" required /></label>
                <label>Status<select value={form.status} onChange={(event) => setForm({ ...form, status: event.target.value as Device['status'] })}><option value="online">Online</option><option value="offline">Offline</option></select></label>
                <label>Location<input value={form.location} onChange={(event) => setForm({ ...form, location: event.target.value })} placeholder="Chennai" /></label>
              </div>
              <div className="modal-actions"><button type="button" className="secondary-button" onClick={closeForm}>Cancel</button><button type="submit" className="primary-button" disabled={submitting}>{submitting ? 'Adding...' : 'Add Device'}</button></div>
            </form>
          </section>
        </div>
      )}
    </main>
  )
}
