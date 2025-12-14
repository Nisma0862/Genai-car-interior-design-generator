
import React, { useEffect, useState } from 'react'
import { generateDesign, fetchGallery, health } from './api'

const DEFAULT_FORM = {
  brand: '',
  model: '',
  style: 'luxury',
  colors: ['#111111', '#c0a080', '#202020'],
  materials: ['leather', 'wood'],
  lighting: 'warm ambient',
  layout: 'two-tone seats, cockpit dashboard',
  prompt: 'premium car interior with elegant stitching and ambient LED strips'
}

export default function App() {
  const [form, setForm] = useState(DEFAULT_FORM)
  const [loading, setLoading] = useState(false)
  const [image, setImage] = useState(null)
  const [gallery, setGallery] = useState([])
  const [status, setStatus] = useState('')

  useEffect(() => {
    health().then(h => setStatus(`${h.status} (engine: ${h.engine})`)).catch(()=>setStatus('backend offline'))
    loadGallery()
  }, [])

  async function loadGallery() {
    try { setGallery(await fetchGallery()) } catch {}
  }

  function updateField(key, value) {
    setForm(prev => ({ ...prev, [key]: value }))
  }

  function updateListField(key, value) {
    const items = value.split(',').map(v => v.trim()).filter(Boolean)
    setForm(prev => ({ ...prev, [key]: items }))
  }

  async function onGenerate() {
    setLoading(true)
    setImage(null)
    try {
      const res = await generateDesign(form)
      setImage(res.image_url)
      await loadGallery()
    } catch (e) {
      alert(e?.response?.data?.detail || e.message)
    } finally {
      setLoading(false)
    }
  }

  return (
    <div className="container">
      <h1>GenAI Car Interior Design Generator</h1>
      <p className="footer">Status: {status}</p>
      <div className="row">
        <div className="col card">
          <h3>Design Inputs</h3>
          <div className="row">
            <div className="col">
              <label>Brand</label>
              <input value={form.brand} onChange={e=>updateField('brand', e.target.value)} placeholder="e.g., Tesla" />
            </div>
            <div className="col">
              <label>Model</label>
              <input value={form.model} onChange={e=>updateField('model', e.target.value)} placeholder="e.g., Model S" />
            </div>
          </div>
          <div className="row">
            <div className="col">
              <label>Style</label>
              <select value={form.style} onChange={e=>updateField('style', e.target.value)}>
                <option>luxury</option>
                <option>sporty</option>
                <option>minimalist</option>
                <option>futuristic</option>
              </select>
            </div>
            <div className="col">
              <label>Colors (comma-separated)</label>
              <input value={form.colors.join(', ')} onChange={e=>updateListField('colors', e.target.value)} />
            </div>
          </div>
          <div className="row">
            <div className="col">
              <label>Materials (comma-separated)</label>
              <input value={form.materials.join(', ')} onChange={e=>updateListField('materials', e.target.value)} />
            </div>
            <div className="col">
              <label>Lighting</label>
              <input value={form.lighting} onChange={e=>updateField('lighting', e.target.value)} placeholder="e.g., warm ambient" />
            </div>
          </div>
          <div className="row">
            <div className="col">
              <label>Layout</label>
              <input value={form.layout} onChange={e=>updateField('layout', e.target.value)} placeholder="e.g., two-tone seats" />
            </div>
          </div>
          <div>
            <label>Creative Prompt</label>
            <textarea rows={4} value={form.prompt} onChange={e=>updateField('prompt', e.target.value)} />
          </div>
          <div style={{marginTop: 12}}>
            <button onClick={onGenerate} disabled={loading}>{loading ? 'Generating...' : 'Generate Design'}</button>
          </div>
        </div>
        <div className="col card">
          <h3>Preview</h3>
          {image ? (
            <div>
              <img src={`http://localhost:8000${image}`} alt="generated" />
              <div className="footer">Right-click and save to download.</div>
            </div>
          ) : (
            <div className="footer">No image yet. Fill inputs and click Generate.</div>
          )}
        </div>
      </div>

      <div className="card" style={{marginTop:16}}>
        <h3>Gallery</h3>
        <div className="row" style={{flexWrap:'wrap'}}>
          {gallery.map(item => (
            <div key={item.id} className="col" style={{minWidth: '280px', maxWidth: '320px'}}>
              <img src={`http://localhost:8000${item.image_url}`} alt={item.prompt} />
              <div className="footer">
                <div className="badge">{item.style}</div>
                {(item.colors || []).slice(0,3).map(c => (<span key={c} className="badge" style={{borderColor:c,color:c}}>{c}</span>))}
              </div>
            </div>
          ))}
        </div>
      </div>
    </div>
  )
}
