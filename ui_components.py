import streamlit as st
import streamlit.components.v1 as components
import plotly.graph_objects as go


def inject_interactive_bg():
    """Inject animated 3D mesh background, mouse follower glow, and tilt effects into the PARENT Streamlit page."""
    components.html("""
<script>
(function(){
  const pd = window.parent.document;
  // Prevent duplicate injection
  if(pd.getElementById('mesh-canvas')) return;

  // === STYLE ===
  const style = pd.createElement('style');
  style.textContent = `
    #mesh-canvas{position:fixed!important;top:0;left:0;width:100vw;height:100vh;z-index:0;pointer-events:none;}
    #cursor-glow{position:fixed!important;width:500px;height:500px;border-radius:50%;pointer-events:none;z-index:1;
      background:radial-gradient(circle,rgba(99,102,241,0.15) 0%,rgba(168,85,247,0.08) 30%,transparent 70%);
      transform:translate(-50%,-50%);transition:left 0.08s linear,top 0.08s linear;will-change:left,top;}
    .stApp .block-container{position:relative!important;z-index:5!important;}
  `;
  pd.head.appendChild(style);

  // === CANVAS ===
  const canvas = pd.createElement('canvas');
  canvas.id = 'mesh-canvas';
  pd.body.appendChild(canvas);
  const ctx = canvas.getContext('2d');

  // === MOUSE GLOW ===
  const glow = pd.createElement('div');
  glow.id = 'cursor-glow';
  pd.body.appendChild(glow);

  pd.addEventListener('mousemove', function(e){
    glow.style.left = e.clientX + 'px';
    glow.style.top = e.clientY + 'px';
  });

  // === 3D MESH PARTICLES ===
  let w, h;
  const pts = [];
  function resize(){ w = canvas.width = pd.documentElement.clientWidth; h = canvas.height = pd.documentElement.clientHeight; }
  resize();
  window.parent.addEventListener('resize', resize);

  const colors = ['99,102,241','168,85,247','59,130,246','236,72,153'];
  for(let i = 0; i < 70; i++){
    pts.push({
      x: Math.random() * (w + 400) - 200,
      y: Math.random() * (h + 400) - 200,
      z: Math.random() * 500,
      vx: (Math.random() - 0.5) * 0.4,
      vy: (Math.random() - 0.5) * 0.4,
      vz: (Math.random() - 0.5) * 0.2,
      r: Math.random() * 2 + 0.8,
      c: colors[Math.floor(Math.random() * 4)]
    });
  }

  function project(p){
    const f = 700 / (700 + p.z);
    return { x: w/2 + (p.x - w/2) * f, y: h/2 + (p.y - h/2) * f, s: f, z: p.z };
  }

  function draw(){
    ctx.clearRect(0, 0, w, h);
    pts.forEach(function(p){
      p.x += p.vx; p.y += p.vy; p.z += p.vz;
      if(p.x < -200 || p.x > w + 200) p.vx *= -1;
      if(p.y < -200 || p.y > h + 200) p.vy *= -1;
      if(p.z < 0 || p.z > 500) p.vz *= -1;
    });
    const proj = pts.map(function(p){ var pp = project(p); pp.c = p.c; pp.r = p.r; return pp; });
    // Draw connections
    for(var i = 0; i < proj.length; i++){
      for(var j = i + 1; j < proj.length; j++){
        var dx = proj[i].x - proj[j].x, dy = proj[i].y - proj[j].y;
        var dist = Math.sqrt(dx*dx + dy*dy);
        if(dist < 160){
          var alpha = (1 - dist/160) * 0.15 * proj[i].s;
          ctx.beginPath();
          ctx.moveTo(proj[i].x, proj[i].y);
          ctx.lineTo(proj[j].x, proj[j].y);
          ctx.strokeStyle = 'rgba(' + proj[i].c + ',' + alpha + ')';
          ctx.lineWidth = 0.6;
          ctx.stroke();
        }
      }
    }
    // Draw dots
    proj.forEach(function(p){
      ctx.beginPath();
      ctx.arc(p.x, p.y, p.r * p.s * 1.8, 0, Math.PI * 2);
      ctx.fillStyle = 'rgba(' + p.c + ',' + (0.5 * p.s) + ')';
      ctx.fill();
    });
    requestAnimationFrame(draw);
  }
  draw();

  // === 3D TILT ON CARDS ===
  function initTilt(){
    var cards = pd.querySelectorAll('[data-testid="stVerticalBlockBorderWrapper"], [data-testid="stExpander"]');
    cards.forEach(function(card){
      if(card.dataset.tiltBound) return;
      card.dataset.tiltBound = '1';
      card.style.transition = 'transform 0.15s ease-out, box-shadow 0.15s ease-out';
      card.addEventListener('mousemove', function(e){
        var rect = card.getBoundingClientRect();
        var x = e.clientX - rect.left;
        var y = e.clientY - rect.top;
        var cx = rect.width / 2;
        var cy = rect.height / 2;
        var rx = (y - cy) / cy * -3;
        var ry = (x - cx) / cx * 3;
        card.style.transform = 'perspective(600px) rotateX(' + rx + 'deg) rotateY(' + ry + 'deg) scale(1.01)';
        card.style.boxShadow = '0 20px 40px rgba(99,102,241,0.06)';
      });
      card.addEventListener('mouseleave', function(){
        card.style.transform = 'perspective(600px) rotateX(0) rotateY(0) scale(1)';
        card.style.boxShadow = 'none';
      });
    });
  }
  var obs = new MutationObserver(function(){ setTimeout(initTilt, 300); });
  obs.observe(pd.body, {childList: true, subtree: true});
  setTimeout(initTilt, 800);
})();
</script>
    """, height=0)


def load_custom_css():
    st.markdown("""<style>
@import url('https://fonts.googleapis.com/css2?family=Inter:wght@300;400;500;600;700;800;900&display=swap');
*{font-family:'Inter',sans-serif!important;}
#MainMenu,footer,header,[data-testid="stHeader"]{display:none!important;}
.block-container{padding:2rem 3rem 4rem!important;max-width:1200px!important;position:relative;z-index:5;}
/* Dark background - let canvas show through */
.stApp{background:#06060a!important;color:#e4e4e7;}
section[data-testid="stSidebar"]{display:none!important;}
/* Typography */
h1{color:#fafafa!important;font-weight:800!important;}
h2,h3{color:#e4e4e7!important;font-weight:600!important;}
p,li{color:#a1a1aa;}
/* Inputs */
.stTextInput>div>div>input,.stTextArea>div>div>textarea{background:rgba(24,24,27,0.8)!important;color:#fafafa!important;border:1px solid #27272a!important;border-radius:10px!important;padding:12px 14px!important;font-size:0.9rem!important;backdrop-filter:blur(8px)!important;transition:all 0.25s!important;}
.stTextInput>div>div>input:focus,.stTextArea>div>div>textarea:focus{border-color:#6366f1!important;box-shadow:0 0 0 3px rgba(99,102,241,0.15)!important;}
.stTextInput label,.stTextArea label,.stRadio label,.stFileUploader label{color:#a1a1aa!important;font-size:0.85rem!important;font-weight:500!important;}
.stRadio p{color:#d4d4d8!important;}
/* File Uploader */
[data-testid="stFileUploader"]{background:rgba(24,24,27,0.6)!important;border:1px dashed #3f3f46!important;border-radius:12px!important;padding:20px!important;backdrop-filter:blur(8px)!important;transition:all 0.3s!important;}
[data-testid="stFileUploader"]:hover{border-color:#6366f1!important;background:rgba(99,102,241,0.04)!important;}
/* Button */
div.stButton>button{background:linear-gradient(135deg,#4f46e5,#7c3aed)!important;color:#fff!important;border:none!important;border-radius:10px!important;padding:12px 28px!important;font-weight:600!important;font-size:0.9rem!important;transition:all 0.25s!important;box-shadow:0 4px 20px rgba(79,70,229,0.3)!important;}
div.stButton>button:hover{box-shadow:0 8px 30px rgba(79,70,229,0.45)!important;transform:translateY(-2px)!important;}
div.stButton>button:active{transform:translateY(0)!important;}
/* Tabs */
[data-testid="stTabs"] button{background:transparent!important;border:none!important;color:#52525b!important;font-weight:600!important;font-size:0.88rem!important;padding:10px 18px!important;border-radius:8px!important;transition:all 0.2s!important;}
[data-testid="stTabs"] button[aria-selected="true"]{color:#fafafa!important;background:rgba(99,102,241,0.12)!important;box-shadow:0 0 20px rgba(99,102,241,0.08)!important;}
[data-testid="stTabs"] [role="tablist"]{border-bottom:1px solid #18181b!important;gap:4px!important;}
/* Status */
[data-testid="stStatusWidget"]{background:rgba(24,24,27,0.8)!important;border:1px solid #27272a!important;border-radius:12px!important;backdrop-filter:blur(8px)!important;}
/* Expander */
[data-testid="stExpander"]{background:rgba(24,24,27,0.6)!important;border:1px solid #27272a!important;border-radius:12px!important;backdrop-filter:blur(8px)!important;}
</style>""", unsafe_allow_html=True)


def render_nav_header():
    st.markdown("""<div style="display:flex;align-items:center;justify-content:space-between;padding:0 0 20px;border-bottom:1px solid rgba(255,255,255,0.06);margin-bottom:24px;">
<div style="display:flex;align-items:center;gap:10px;">
<div style="width:34px;height:34px;border-radius:10px;background:linear-gradient(135deg,#4f46e5,#7c3aed);display:flex;align-items:center;justify-content:center;font-size:0.8rem;font-weight:800;color:#fff;box-shadow:0 4px 12px rgba(79,70,229,0.3);">CM</div>
<span style="font-size:1.05rem;font-weight:700;color:#fafafa;">Career Mentor</span>
<span style="font-size:0.65rem;color:#c4b5fd;background:rgba(99,102,241,0.15);padding:3px 8px;border-radius:4px;font-weight:700;letter-spacing:0.5px;">PRO</span>
</div>
<div style="display:flex;align-items:center;gap:12px;">
<span style="font-size:0.75rem;color:#3f3f46;">Powered by LangGraph + Groq</span>
</div>
</div>""", unsafe_allow_html=True)


def render_page_header(title, desc):
    st.markdown(f"""<div style="margin-bottom:28px;">
<h1 style="font-size:2rem;font-weight:800;margin:0 0 8px;color:#fafafa!important;letter-spacing:-0.5px;">{title}</h1>
<p style="font-size:0.95rem;color:#71717a;margin:0;line-height:1.5;">{desc}</p>
</div>""", unsafe_allow_html=True)


def render_metric_row(metrics):
    cols = ""
    for label, value, sub, direction in metrics:
        color = "#a78bfa" if direction == "up" else "#f87171"
        arrow = "↑" if direction == "up" else "↓"
        cols += f"""<div style="flex:1;background:rgba(24,24,27,0.7);border:1px solid #27272a;border-radius:14px;padding:22px;backdrop-filter:blur(8px);transition:all 0.3s;cursor:default;" onmouseover="this.style.borderColor='#4f46e5';this.style.boxShadow='0 0 30px rgba(79,70,229,0.08)'" onmouseout="this.style.borderColor='#27272a';this.style.boxShadow='none'">
<p style="font-size:0.7rem;color:#52525b;text-transform:uppercase;letter-spacing:0.08em;margin:0 0 10px;font-weight:600;">{label}</p>
<div style="display:flex;align-items:baseline;gap:8px;">
<span style="font-size:2rem;font-weight:800;color:#fafafa;">{value}</span>
<span style="font-size:0.75rem;color:{color};font-weight:600;">{arrow} {sub}</span>
</div>
</div>"""
    st.markdown(f'<div style="display:flex;gap:14px;margin:16px 0 28px;">{cols}</div>', unsafe_allow_html=True)


def render_section_label(text):
    st.markdown(f'<p style="font-size:0.7rem;color:#52525b;text-transform:uppercase;letter-spacing:0.1em;font-weight:600;margin:30px 0 14px;padding-left:2px;">{text}</p>', unsafe_allow_html=True)


def render_list_card(title, items, accent="#6366f1"):
    if not items:
        return
    lis = ""
    for item in items:
        lis += f"""<div style="display:flex;align-items:flex-start;gap:12px;padding:12px 0;border-bottom:1px solid rgba(255,255,255,0.03);">
<div style="width:7px;height:7px;border-radius:50%;background:{accent};margin-top:7px;flex-shrink:0;box-shadow:0 0 8px {accent}40;"></div>
<span style="font-size:0.88rem;color:#d4d4d8;line-height:1.6;">{item}</span></div>"""
    st.markdown(f"""<div style="background:rgba(24,24,27,0.6);border:1px solid #27272a;border-radius:14px;padding:20px 22px;margin:10px 0;backdrop-filter:blur(8px);transition:all 0.3s;" onmouseover="this.style.borderColor='#3f3f46'" onmouseout="this.style.borderColor='#27272a'">
<p style="font-size:0.9rem;font-weight:600;color:#fafafa;margin:0 0 8px;">{title}</p>
{lis}</div>""", unsafe_allow_html=True)


def render_tag_group(title, tags, color="#6366f1"):
    if not tags:
        return
    pills = "".join([f'<span style="display:inline-block;padding:5px 14px;border-radius:8px;font-size:0.8rem;font-weight:500;color:{color};background:{color}12;border:1px solid {color}25;margin:3px 4px 3px 0;transition:all 0.2s;cursor:default;" onmouseover="this.style.background=\'{color}20\';this.style.transform=\'translateY(-1px)\'" onmouseout="this.style.background=\'{color}12\';this.style.transform=\'none\'">{t}</span>' for t in tags])
    html = f'<p style="font-size:0.7rem;color:#52525b;text-transform:uppercase;letter-spacing:0.05em;font-weight:600;margin:0 0 10px;">{title}</p>' if title else ""
    st.markdown(f'<div style="margin:10px 0 16px;">{html}{pills}</div>', unsafe_allow_html=True)


def render_timeline_step(phase, title, items):
    if not items:
        return
    content = ""
    if isinstance(items, str):
        content = f'<p style="font-size:0.88rem;color:#a1a1aa;line-height:1.7;margin:0;">{items}</p>'
    elif isinstance(items, list):
        content = "".join([f'<p style="font-size:0.88rem;color:#a1a1aa;line-height:1.7;margin:2px 0;">• {i}</p>' for i in items])
    elif isinstance(items, dict):
        content = "".join([f'<p style="font-size:0.88rem;color:#a1a1aa;line-height:1.7;margin:2px 0;"><strong style="color:#d4d4d8;">{k}:</strong> {v}</p>' for k, v in items.items() if not isinstance(v, (dict, list))])
    st.markdown(f"""<div style="display:flex;gap:16px;margin:0 0 16px;">
<div style="display:flex;flex-direction:column;align-items:center;flex-shrink:0;">
<div style="width:32px;height:32px;border-radius:10px;background:linear-gradient(135deg,#4f46e5,#7c3aed);display:flex;align-items:center;justify-content:center;font-size:0.7rem;font-weight:800;color:#fff;box-shadow:0 4px 12px rgba(79,70,229,0.25);">{phase}</div>
<div style="width:2px;flex:1;background:linear-gradient(to bottom,#4f46e5,transparent);margin-top:4px;"></div>
</div>
<div style="flex:1;background:rgba(24,24,27,0.6);border:1px solid #27272a;border-radius:14px;padding:18px 22px;backdrop-filter:blur(8px);">
<p style="font-size:0.9rem;font-weight:600;color:#fafafa;margin:0 0 8px;">{title}</p>
{content}</div></div>""", unsafe_allow_html=True)


def render_gauge_chart(score, title):
    fig = go.Figure(go.Indicator(mode="gauge+number", value=score,
        title={'text': title, 'font': {'color': '#fafafa', 'size': 14, 'family': 'Inter'}},
        number={'font': {'color': '#e4e4e7', 'size': 42, 'family': 'Inter'}, 'suffix': '%'},
        gauge={'axis': {'range': [0, 100], 'tickcolor': "#27272a", 'dtick': 25, 'tickfont': {'color': '#52525b', 'size': 10}},
               'bar': {'color': "#6366f1", 'thickness': 0.7},
               'bgcolor': "#18181b", 'borderwidth': 1, 'bordercolor': "#27272a",
               'steps': [{'range': [0, 40], 'color': "#1a1a1e"}, {'range': [40, 70], 'color': "#1a1a1e"}, {'range': [70, 100], 'color': "#1a1a1e"}],
               'threshold': {'line': {'color': "#a78bfa", 'width': 2}, 'thickness': 0.75, 'value': score}}))
    fig.update_layout(paper_bgcolor='rgba(0,0,0,0)', plot_bgcolor='rgba(0,0,0,0)', height=260, margin=dict(l=20, r=20, t=50, b=10))
    st.plotly_chart(fig, use_container_width=True)


def render_radar_chart(categories, values, title):
    if not categories or not values:
        return
    cats = list(categories) + [categories[0]]
    vals = list(values) + [values[0]]
    fig = go.Figure()
    fig.add_trace(go.Scatterpolar(r=vals, theta=cats, fill='toself', fillcolor='rgba(99,102,241,0.15)', line=dict(color='#6366f1', width=2), marker=dict(size=6, color='#a78bfa')))
    fig.update_layout(polar=dict(radialaxis=dict(visible=True, range=[0, 10], color='#3f3f46', gridcolor='#1c1c20', linecolor='#1c1c20', tickfont=dict(size=9, color='#52525b')),
                                 angularaxis=dict(color='#a1a1aa', gridcolor='#1c1c20', linecolor='#1c1c20', tickfont=dict(size=11)), bgcolor='rgba(0,0,0,0)'),
                      paper_bgcolor='rgba(0,0,0,0)', plot_bgcolor='rgba(0,0,0,0)', showlegend=False,
                      title={'text': title, 'font': {'color': '#fafafa', 'size': 14, 'family': 'Inter'}},
                      height=320, margin=dict(l=60, r=60, t=50, b=30))
    st.plotly_chart(fig, use_container_width=True)
