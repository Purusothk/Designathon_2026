const BASE = import.meta.env.VITE_API_BASE || 'http://localhost:8000/api/v1';
async function request(path, options={}) {
  const res = await fetch(`${BASE}${path}`, options);
  if (!res.ok) { const e = await res.json().catch(()=>({detail:'Request failed'})); throw new Error(e.detail || 'Request failed'); }
  return res.json();
}
export const api = {
  claims:()=>request('/claims'),
  claim:(id)=>request(`/claims/${id}`),
  create:(body,role='hospital')=>request('/claims',{method:'POST',headers:{'Content-Type':'application/json','X-Role':role},body:JSON.stringify(body)}),
  upload:(id,file,type,role='hospital')=>{const f=new FormData();f.append('file',file);return request(`/claims/${id}/documents?document_type=${encodeURIComponent(type)}`,{method:'POST',headers:{'X-Role':role},body:f})},
  analyze:(id,role='hospital')=>request(`/claims/${id}/analyze`,{method:'POST',headers:{'X-Role':role}}),
  tracker:(id)=>request(`/claims/${id}/tracker`),
  patient:(id)=>request(`/claims/${id}/patient-summary`),
  audit:(id)=>request(`/claims/${id}/audit`),
  review:(id,action,comment)=>request(`/claims/${id}/review`,{method:'POST',headers:{'Content-Type':'application/json','X-Role':'reviewer'},body:JSON.stringify({action,comment})}),
  preauth:(id,body)=>request(`/claims/${id}/preauthorization`,{method:'POST',headers:{'Content-Type':'application/json','X-Role':'hospital'},body:JSON.stringify(body)}),
  preauthDecision:(id,body)=>request(`/claims/${id}/preauthorization-decision`,{method:'POST',headers:{'Content-Type':'application/json','X-Role':'reviewer'},body:JSON.stringify(body)}),
  dischargeRequest:(id,body)=>request(`/claims/${id}/discharge-request`,{method:'POST',headers:{'Content-Type':'application/json','X-Role':'hospital'},body:JSON.stringify(body)}),
  finalAuthorization:(id,body)=>request(`/claims/${id}/final-authorization`,{method:'POST',headers:{'Content-Type':'application/json','X-Role':'reviewer'},body:JSON.stringify(body)})
};
