const state = { data: null, activeDetail: 'suscripcion' };

const $ = (s) => document.querySelector(s);
const $$ = (s) => [...document.querySelectorAll(s)];
const fmt = (v) => {
  if (v === null || v === undefined) return 'N/A';
  if (typeof v === 'number') return v.toLocaleString('es-ES', { maximumFractionDigits: 2 });
  return String(v);
};
const money = (v) => (typeof v === 'number' ? `${fmt(v)} €` : fmt(v));

function toast(msg, type = 'success') {
  const t = $('#toast');
  t.textContent = msg;
  t.className = `toast ${type}`;
  setTimeout(() => t.classList.add('hidden'), 3500);
}

async function api(url, opts = {}) {
  const res = await fetch(url, { headers: { 'Content-Type': 'application/json' }, ...opts });
  const data = await res.json().catch(() => ({}));
  if (!res.ok || data.ok === false) throw new Error(data.error || 'Error en la solicitud');
  return data;
}

function setPage(page) {
  $$('.nav-item').forEach(b => b.classList.toggle('active', b.dataset.page === page));
  $$('.page').forEach(p => p.classList.toggle('active', p.id === `page-${page}`));
  if (page === 'traces') loadTraces();
}

function renderStatus() {
  const d = state.data;
  const llm = d.llm_status || {};
  $('#llmBadge').className = `badge ${llm.available ? 'ok' : 'warn'}`;
  $('#llmBadge').textContent = llm.available ? 'API gratuita disponible' : 'Modo fallback local';
  $('#llmModel').textContent = `Modelo: ${llm.model || '-'}`;
  $('#llmMode').textContent = `Modo: ${llm.available ? 'LLM free' : 'Fallback local'}`;
  $('#kpiStartup').textContent = d.app_input?.product?.startup_name || 'Sin definir';
  $('#kpiMode').textContent = llm.available ? 'LLM free' : 'Fallback local';
  $('#statusList').innerHTML = `
    <li>LLM gratuito: <span class="badge ${llm.available ? 'ok' : 'warn'}">${llm.available ? 'Disponible' : 'No disponible / fallback'}</span></li>
    <li>Modelo configurado: <code>${llm.model || '-'}</code></li>
    <li>API key: ${llm.has_api_key ? 'Configurada' : 'No configurada'}</li>
    <li>Modelo :free: ${llm.model_is_free ? 'Sí' : 'No (se usará fallback)'}</li>
    <li>Cálculos deterministas: <span class="badge ok">Activos</span></li>
    <li>Human Checkpoint: <span class="badge info">Obligatorio</span></li>`;
}

function fillConfig() {
  const p = state.data.app_input?.product || {};
  const f = state.data.app_input?.financial || {};
  const form = $('#configForm');
  Object.entries({ ...p, ...f }).forEach(([k, v]) => { if (form.elements[k]) form.elements[k].value = v ?? ''; });
  $('#convValue').textContent = form.elements.freemium_conversion_rate.value;
  const warns = state.data.warnings || [];
  $('#configWarnings').innerHTML = warns.map(w => `<div class="notice warn">${w}</div>`).join('');
}

function renderPricing() {
  const results = state.data.results || {};
  const keys = ['suscripcion', 'pago_por_uso', 'freemium'];
  const rows = keys.map(k => results[k]).filter(Boolean);
  $('#pricingTable tbody').innerHTML = rows.map(r => `<tr>
    <td><strong>${r.label}</strong></td><td>${money(r.revenue)}</td><td>${money(r.variable_costs)}</td><td>${money(r.fixed_costs)}</td>
    <td>${money(r.total_costs)}</td><td>${money(r.profit)}</td><td>${fmt(r.margin_pct)}</td><td>${fmt(r.break_even)} ${r.break_even_unit || ''}</td></tr>`).join('');

  $('#pricingKpis').innerHTML = rows.map(r => `<div class="card kpi">
    <div class="kpi-label">${r.label}</div><div class="kpi-value">${money(r.profit)}</div>
    <div class="kpi-sub">Margen: ${fmt(r.margin_pct)}% | Break-even: ${fmt(r.break_even)} ${r.break_even_unit || ''}</div>
    ${(r.warnings||[]).map(w=>`<div class="notice warn" style="margin-top:10px">${w}</div>`).join('')}
  </div>`).join('');

  const models = rows.map(r => r.label);
  const num = (v) => typeof v === 'number' ? v : null;
  Plotly.react('chartCompare', [
    { x: models, y: rows.map(r => num(r.revenue)), name: 'Ingresos', type: 'bar', marker: {color:'#60a5fa'} },
    { x: models, y: rows.map(r => num(r.total_costs)), name: 'Costes totales', type: 'bar', marker: {color:'#f59e0b'} },
    { x: models, y: rows.map(r => num(r.profit)), name: 'Beneficio', type: 'bar', marker: {color:'#16a34a'} },
  ], { barmode: 'group', title: 'Comparativa ingresos, costes y beneficio', margin: {t:40,r:10,l:40,b:40}, paper_bgcolor:'rgba(0,0,0,0)', plot_bgcolor:'rgba(0,0,0,0)' }, {responsive:true});

  Plotly.react('chartMargin', [{ x: models, y: rows.map(r => num(r.margin_pct)), type: 'bar', marker:{color:['#2563eb','#7c3aed','#0ea5e9']} }],
    { title: 'Margen estimado (%)', margin:{t:40,r:10,l:40,b:40}, paper_bgcolor:'rgba(0,0,0,0)', plot_bgcolor:'rgba(0,0,0,0)' }, {responsive:true});

  renderDetail();
}

function renderDetail() {
  const r = (state.data.results || {})[state.activeDetail];
  if (!r) { $('#detailContent').innerHTML = '<p class="muted">No hay datos.</p>'; return; }
  const list = (arr) => `<ul>${(arr||[]).map(x=>`<li>${x}</li>`).join('') || '<li>N/A</li>'}</ul>`;
  let sensHtml = '';
  if (r.sensitivity?.length) {
    sensHtml = `<h4>Escenarios de sensibilidad</h4><div class="table-wrap"><table><thead><tr>${Object.keys(r.sensitivity[0]).map(k=>`<th>${k}</th>`).join('')}</tr></thead><tbody>
      ${r.sensitivity.map(row=>`<tr>${Object.values(row).map(v=>`<td>${fmt(v)}</td>`).join('')}</tr>`).join('')}</tbody></table></div><div id="chartSens" class="chart" style="min-height:280px"></div>`;
  }
  $('#detailContent').innerHTML = `
    <div class="detail-cols"><div><h4>Ventajas</h4>${list(r.advantages)}</div><div><h4>Inconvenientes</h4>${list(r.disadvantages)}</div><div><h4>Riesgos</h4>${list(r.risks)}</div></div>
    <h4>Supuestos</h4>${list(r.assumptions)} ${sensHtml}`;
  if (r.sensitivity?.length) {
    const s = r.sensitivity;
    const x = s.map(x => x.escenario || x.conversion || x.uso || '');
    const y = s.map(x => typeof x.beneficio === 'number' ? x.beneficio : null);
    Plotly.react('chartSens', [{x, y, type:'scatter', mode:'lines+markers', line:{color:'#2563eb'}}], {title:`Sensibilidad - ${r.label}`, margin:{t:40,r:10,l:40,b:60}}, {responsive:true});
  }
}

function renderPersonas() {
  $('#personaDisclaimer').textContent = state.data.persona_disclaimer || '';
  const sim = state.data.persona_sim;
  if (!sim?.personas) { $('#personasGrid').innerHTML = '<div class="card"><p class="muted">Aún no se ha generado la simulación. Pulsa el botón para crearla.</p></div>'; return; }
  const keys = ['price_sensitive', 'enterprise', 'early_adopter'];
  $('#personasGrid').innerHTML = keys.map(k => sim.personas[k]).filter(Boolean).map(p => `
    <div class="card">
      <h3>${p.persona || ''}</h3><p class="muted">${p.profile || ''}</p>
      <p><strong>Valor percibido:</strong> ${fmt(p.perceived_value)}</p>
      <p><strong>Precio razonable hipotético:</strong> ${fmt(p.reasonable_price)}</p>
      <p><strong>Precio caro hipotético:</strong> ${fmt(p.expensive_price)}</p>
      <p><strong>Modelo preferido:</strong> ${p.preferred_model_label || p.preferred_model || ''}</p>
      <p><strong>Objeciones:</strong></p><ul>${(p.objections||[]).map(x=>`<li>${x}</li>`).join('')}</ul>
      <p><strong>Funcionalidades por las que pagaría:</strong></p><ul>${(p.pay_features||[]).map(x=>`<li>${x}</li>`).join('')}</ul>
      <p><strong>Motivos de abandono/no compra:</strong></p><ul>${(p.abandonment_reasons||[]).map(x=>`<li>${x}</li>`).join('')}</ul>
      <p><strong>Disposición hipotética:</strong> ${p.hypothetical_willingness || ''}</p>
      <p class="small muted">${p.analysis || ''}</p>
      <div class="badge info">${p.mode || sim.mode || ''}</div>
    </div>`).join('');
}

function renderRecommendation() {
  const rec = state.data.recommendation || {};
  $('#recMain').innerHTML = rec.recommended_label ? `
    <div class="kpi-label">Modelo recomendado</div><div class="kpi-value" style="font-size:32px">${rec.recommended_label}</div>
    <p>${rec.llm_summary || ''}</p><p class="small muted">${rec.disclaimer || ''}</p><div class="badge info">Modo: ${rec.mode || 'N/A'}</div>` : '<p class="muted">Genera el análisis para ver la recomendación.</p>';
  const setList = (id, arr) => { $(`#${id}`).innerHTML = (arr||[]).map(x=>`<li>${x}</li>`).join('') || '<li>N/A</li>'; };
  setList('recWhy', rec.why); setList('recAssumptions', rec.assumptions); setList('recValidate', rec.what_to_validate);
  setList('recRisks', rec.risks); setList('recLimits', rec.limitations);
  $('#rankingTable tbody').innerHTML = (rec.ranking||[]).map(r=>`<tr><td>${r.label}</td><td>${fmt(r.score)}</td></tr>`).join('');
  const chat = state.data.chat_history || [];
  $('#chatHistory').innerHTML = chat.map(m=>`<div class="chat-msg ${m.role}">${m.content}</div>`).join('') || '<div class="muted small">Sin preguntas todavía.</div>';
  $('#chatHistory').scrollTop = $('#chatHistory').scrollHeight;
}

function renderCheckpoint() {
  const rec = state.data.recommendation || {};
  const ck = state.data.checkpoint || {};
  $('#checkpointRec').innerHTML = `<strong>Recomendación IA (orientativa):</strong> ${state.data.model_labels?.[rec.recommended_model] || rec.recommended_label || 'N/A'}<br><span class="muted small">Puedes aceptarla, rechazarla, modificar parámetros o elegir otra estrategia.</span>`;
  if (ck.selected_model) $('#ckSelected').value = ck.selected_model;
  $('#ckComment').value = ck.founder_comment || '';
  $('#ckState').textContent = JSON.stringify(ck, null, 2);
}

function renderReportPreview() {
  const r = state.data.results || {};
  const rec = state.data.recommendation || {};
  const ck = state.data.checkpoint || {};
  const rows = ['suscripcion','pago_por_uso','freemium'].map(k=>r[k]).filter(Boolean);
  $('#reportPreview').innerHTML = `
    <h3>${state.data.app_input?.product?.startup_name || 'Startup'}</h3>
    <p class="muted">Vista previa resumida. Descarga el informe completo en Markdown o HTML.</p>
    <table><thead><tr><th>Modelo</th><th>Beneficio</th><th>Margen</th><th>Break-even</th></tr></thead><tbody>
    ${rows.map(x=>`<tr><td>${x.label}</td><td>${money(x.profit)}</td><td>${fmt(x.margin_pct)}%</td><td>${fmt(x.break_even)} ${x.break_even_unit||''}</td></tr>`).join('')}
    </tbody></table>
    <p><strong>Recomendación:</strong> ${rec.recommended_label || 'N/A'}</p>
    <p><strong>Estado checkpoint:</strong> ${ck.decision_status || 'pending'} ${ck.selected_model ? `(${state.data.model_labels?.[ck.selected_model] || ck.selected_model})` : ''}</p>`;
}

async function loadTraces() {
  const traces = await api('/api/traces');
  $('#traceList').innerHTML = traces.map(t => `<button class="trace-item" data-path="${t.path}">${t.path}</button>`).join('') || '<div class="muted">No hay trazas todavía.</div>';
  $$('#traceList .trace-item').forEach(btn => btn.addEventListener('click', async () => {
    $$('#traceList .trace-item').forEach(b=>b.classList.remove('active')); btn.classList.add('active');
    const detail = await fetch(`/api/traces/${encodeURIComponent(btn.dataset.path)}`).then(r=>r.json());
    $('#traceDetail').textContent = JSON.stringify(detail, null, 2);
  }));
}

function renderAll() {
  renderStatus(); fillConfig(); renderPricing(); renderPersonas(); renderRecommendation(); renderCheckpoint(); renderReportPreview();
}

async function refresh() { state.data = await api('/api/state'); renderAll(); }

document.addEventListener('DOMContentLoaded', async () => {
  $$('.nav-item').forEach(b => b.addEventListener('click', () => setPage(b.dataset.page)));
  $$('#detailTabs .tab').forEach(b => b.addEventListener('click', () => { $$('#detailTabs .tab').forEach(x=>x.classList.remove('active')); b.classList.add('active'); state.activeDetail = b.dataset.detail; renderDetail(); }));

  $('#btnLoadDemo').addEventListener('click', async () => { try { const d = await api('/api/load_demo',{method:'POST'}); state.data=d; renderAll(); toast(d.message); } catch(e){ toast(e.message,'error'); } });
  $('#btnCompute').addEventListener('click', async () => { try { const d = await api('/api/compute',{method:'POST'}); state.data=d; renderAll(); toast(d.message); } catch(e){ toast(e.message,'error'); } });
  $('#btnPersonas').addEventListener('click', async () => { try { $('#btnPersonas').disabled=true; $('#btnPersonas').textContent='Generando...'; const d=await api('/api/personas',{method:'POST'}); state.data=d; renderAll(); toast(d.message); } catch(e){ toast(e.message,'error'); } finally { $('#btnPersonas').disabled=false; $('#btnPersonas').textContent='Generar/actualizar simulación de Buyer Personas'; }});

  $('#configForm').addEventListener('submit', async (e) => {
    e.preventDefault();
    const fd = new FormData(e.target);
    const obj = Object.fromEntries(fd.entries());
    const payload = { product: {}, financial: {} };
    ['startup_name','description','problem','value_proposition','target_audience','product_type','sector','country','main_features','differentiation'].forEach(k=>payload.product[k]=obj[k]||'');
    ['fixed_monthly_costs','variable_cost_per_user','variable_cost_per_use','potential_customers','active_users','avg_uses_per_user','subscription_price','price_per_use','premium_price','freemium_conversion_rate','free_users_planned','paid_users_planned','other_costs'].forEach(k=>payload.financial[k]=obj[k]);
    try { const d = await api('/api/save_config',{method:'POST', body:JSON.stringify(payload)}); state.data=d; renderAll(); toast(d.message); } catch(e){ toast(e.message,'error'); }
  });
  $('#configForm').elements.freemium_conversion_rate.addEventListener('input', e => $('#convValue').textContent = e.target.value);

  $('#chatForm').addEventListener('submit', async (e) => {
    e.preventDefault();
    const q = $('#chatInput').value.trim(); if(!q) return;
    $('#chatInput').value='';
    try { const d = await api('/api/ask',{method:'POST', body:JSON.stringify({question:q})}); state.data=d; renderRecommendation(); } catch(e){ toast(e.message,'error'); }
  });

  $('#btnConfirm').addEventListener('click', async () => { try { const d=await api('/api/checkpoint/confirm',{method:'POST', body:JSON.stringify({selected_model:$('#ckSelected').value, comment:$('#ckComment').value})}); state.data=d; renderAll(); toast(d.message); } catch(e){ toast(e.message,'error'); } });
  $('#btnReject').addEventListener('click', async () => { try { const d=await api('/api/checkpoint/reject',{method:'POST', body:JSON.stringify({selected_model:$('#ckSelected').value, comment:$('#ckComment').value})}); state.data=d; renderAll(); toast(d.message,'error'); } catch(e){ toast(e.message,'error'); } });
  $('#btnRecalc').addEventListener('click', async () => { try { const d=await api('/api/compute',{method:'POST'}); state.data=d; renderAll(); toast(d.message); } catch(e){ toast(e.message,'error'); } });

  try { await refresh(); } catch(e) { toast(e.message, 'error'); }
});
