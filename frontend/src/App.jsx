import { useEffect, useState } from 'react'
import { MapPin, CalendarDays, Wallet, Users, Sparkles, Compass, Trash2, ArrowUpRight, Plane } from 'lucide-react'

const API_URL = import.meta.env.VITE_API_URL || 'http://127.0.0.1:8000'

export default function App() {
  const [form, setForm] = useState({ destination: '', days: 3, budget: '₹25,000', travelers: 2, interests: 'Nature, food and sightseeing' })
  const [trips, setTrips] = useState([])
  const [activeTrip, setActiveTrip] = useState(null)
  const [loading, setLoading] = useState(false)
  const [error, setError] = useState('')

  async function loadTrips() {
    try {
      const response = await fetch(`${API_URL}/api/trips`)
      if (response.ok) setTrips(await response.json())
    } catch { /* Backend may not be running yet. */ }
  }

  useEffect(() => { loadTrips() }, [])

  function update(field, value) {
    setForm(current => ({ ...current, [field]: value }))
  }

  async function generateTrip(event) {
    event.preventDefault()
    setLoading(true)
    setError('')
    setActiveTrip(null)
    try {
      const response = await fetch(`${API_URL}/api/trips/generate`, {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ ...form, days: Number(form.days), travelers: Number(form.travelers) })
      })
      const data = await response.json()
      if (!response.ok) throw new Error(data.detail || 'Could not generate your trip.')
      setActiveTrip(data)
      await loadTrips()
    } catch (err) {
      setError(err.message || 'Unable to connect to the backend.')
    } finally {
      setLoading(false)
    }
  }

  async function openTrip(id) {
    setError('')
    try {
      const response = await fetch(`${API_URL}/api/trips/${id}`)
      const data = await response.json()
      if (!response.ok) throw new Error(data.detail || 'Trip could not be opened.')
      setActiveTrip(data)
    } catch (err) { setError(err.message) }
  }

  async function removeTrip(id) {
    if (!window.confirm('Delete this saved trip?')) return
    try {
      const response = await fetch(`${API_URL}/api/trips/${id}`, { method: 'DELETE' })
      if (!response.ok) throw new Error('Could not delete trip.')
      if (activeTrip?.id === id) setActiveTrip(null)
      await loadTrips()
    } catch (err) { setError(err.message) }
  }

  return (
    <div className="app-shell">
      <header className="topbar">
        <a className="brand" href="#"><span className="brand-mark"><Plane size={19} /></span>tripgenie<span className="brand-dot">.</span></a>
        <div className="top-note"><span className="status-dot" /> Your AI travel companion</div>
      </header>

      <main>
        <section className="hero">
          <div className="hero-copy">
            <div className="eyebrow"><Sparkles size={15} /> TRAVEL PLANNING, REIMAGINED</div>
            <h1>Your next adventure<br /><em>starts here.</em></h1>
            <p>Tell us where you want to go. TripGenie will turn your ideas, budget and travel style into a thoughtful itinerary.</p>
            <div className="hero-tags"><span><Compass size={14} /> Personalised plans</span><span><Wallet size={14} /> Budget-aware</span></div>
          </div>
          <div className="hero-art"><div className="sun" /><div className="mountain mountain-back" /><div className="mountain mountain-front" /><div className="art-label"><MapPin size={15} /> THE WORLD IS YOURS</div></div>
        </section>

        <div className="content-grid">
          <section className="planner-card">
            <div className="section-heading"><div><span className="step-label">LET'S PLAN</span><h2>Design your getaway</h2></div><span className="sparkle-badge"><Sparkles size={17} /></span></div>
            <form onSubmit={generateTrip}>
              <label className="field-label">Where do you want to go?</label>
              <div className="input-wrap"><MapPin size={18} /><input required minLength="2" placeholder="e.g. Manali, Goa, Japan..." value={form.destination} onChange={e => update('destination', e.target.value)} /></div>
              <div className="two-col">
                <div><label className="field-label">Duration (days)</label><div className="input-wrap"><CalendarDays size={18} /><input type="number" min="1" max="30" required value={form.days} onChange={e => update('days', e.target.value)} /></div></div>
                <div><label className="field-label">Travellers</label><div className="input-wrap"><Users size={18} /><input type="number" min="1" max="20" required value={form.travelers} onChange={e => update('travelers', e.target.value)} /></div></div>
              </div>
              <label className="field-label">Your total budget</label>
              <div className="input-wrap"><Wallet size={18} /><input required placeholder="e.g. ₹25,000" value={form.budget} onChange={e => update('budget', e.target.value)} /></div>
              <label className="field-label">What do you enjoy?</label>
              <textarea rows="3" value={form.interests} onChange={e => update('interests', e.target.value)} placeholder="Beaches, food, adventure, culture..." />
              {error && <div className="error-box">{error}</div>}
              <button className="generate-btn" disabled={loading}>{loading ? <><span className="spinner" /> Creating your itinerary...</> : <><Sparkles size={18} /> Generate my itinerary <ArrowUpRight size={17} /></>}</button>
              <p className="privacy-note">AI-generated suggestions. Always verify travel details before booking.</p>
            </form>
          </section>

          <section className="result-area">
            {activeTrip ? <article className="result-card">
              <div className="result-top"><div><span className="step-label">YOUR TRIP PLAN</span><h2>{activeTrip.destination}</h2><p>{activeTrip.days} days · {activeTrip.travelers} travellers · {activeTrip.budget}</p></div><button className="clear-btn" onClick={() => setActiveTrip(null)}>Close</button></div>
              <div className="itinerary">{activeTrip.itinerary}</div>
            </article> : <div className="empty-state"><div className="empty-icon"><Compass size={34} /></div><span className="step-label">A LITTLE INSPIRATION</span><h2>Your itinerary will appear here</h2><p>Fill in your travel details and let AI craft a trip that feels like yours.</p><div className="mini-route"><span /><i /><span /></div></div>}

            <div className="history-card"><div className="history-heading"><div><span className="step-label">YOUR COLLECTION</span><h3>Saved journeys</h3></div><span className="count-pill">{trips.length}</span></div>
              {trips.length === 0 ? <p className="no-trips">Your generated trips will be saved here.</p> : <div className="trip-list">{trips.map(trip => <div className="trip-row" key={trip.id}><button className="trip-open" onClick={() => openTrip(trip.id)}><span className="trip-pin"><MapPin size={16} /></span><span><b>{trip.destination}</b><small>{trip.days} days · {trip.budget}</small></span></button><button className="delete-btn" aria-label="Delete trip" onClick={() => removeTrip(trip.id)}><Trash2 size={16} /></button></div>)}</div>}
            </div>
          </section>
        </div>
      </main>
      <footer>Made for curious minds and open roads. <span>TripGenie © 2026</span></footer>
    </div>
  )
}
