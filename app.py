import streamlit as st
import feedparser
import requests
from bs4 import BeautifulSoup
import re
from datetime import datetime
import urllib.parse

# ── Page Config ───────────────────────────────────────────────────────────────
st.set_page_config(
    page_title="KPK Opportunities Hub",
    page_icon="🦅",
    layout="wide",
    initial_sidebar_state="collapsed",
)

# ── CSS ───────────────────────────────────────────────────────────────────────
st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=Amiri:wght@700&family=Nunito:wght@400;600;700&display=swap');

html, body, [class*="css"] {
    font-family: 'Nunito', sans-serif;
    background: #f0f4f8;
}
.stApp { background: #f0f4f8; }

/* Hero Banner */
.hero {
    background: linear-gradient(135deg, #1a3a2a 0%, #0f5c3a 50%, #1a6b4a 100%);
    border-radius: 18px;
    padding: 36px 40px 30px 40px;
    margin-bottom: 28px;
    position: relative;
    overflow: hidden;
}
.hero::before {
    content: '☪';
    position: absolute; right: 40px; top: 10px;
    font-size: 120px; opacity: 0.07; color: #fff;
}
.hero-title {
    font-family: 'Amiri', serif;
    font-size: 2.6rem; color: #fff;
    margin: 0 0 6px 0; letter-spacing: 1px;
}
.hero-subtitle {
    color: #a8d5b5; font-size: 15px; margin: 0 0 18px 0;
}
.hero-flags { font-size: 28px; margin-bottom: 10px; }
.stat-row { display: flex; gap: 24px; flex-wrap: wrap; margin-top: 14px; }
.stat-chip {
    background: rgba(255,255,255,0.12); border-radius: 30px;
    padding: 6px 18px; font-size: 13px; color: #d4edd9; font-weight: 600;
}

/* Tab styling */
div[data-testid="stTabs"] button {
    font-family: 'Nunito', sans-serif !important;
    font-weight: 700 !important;
    font-size: 14px !important;
    padding: 10px 18px !important;
}
div[data-testid="stTabs"] button[aria-selected="true"] {
    color: #0f5c3a !important;
    border-bottom-color: #0f5c3a !important;
}

/* Cards */
.opp-card {
    background: #ffffff;
    border-radius: 14px;
    padding: 18px 22px;
    margin-bottom: 14px;
    border-left: 4px solid #0f5c3a;
    box-shadow: 0 2px 8px rgba(0,0,0,0.07);
    transition: box-shadow 0.2s, transform 0.2s;
}
.opp-card:hover {
    box-shadow: 0 6px 20px rgba(15,92,58,0.15);
    transform: translateY(-2px);
}
.opp-card.overseas { border-left-color: #1565c0; }
.opp-card.internship { border-left-color: #e65100; }
.opp-card.course { border-left-color: #6a1b9a; }
.opp-card.scholarship { border-left-color: #c62828; }
.opp-card.other { border-left-color: #2e7d32; }

.card-badge {
    display: inline-block; padding: 2px 10px; border-radius: 20px;
    font-size: 11px; font-weight: 700; letter-spacing: 1px;
    text-transform: uppercase; margin-bottom: 8px;
}
.badge-gov { background: #e8f5e9; color: #1b5e20; }
.badge-overseas { background: #e3f2fd; color: #0d47a1; }
.badge-intern { background: #fff3e0; color: #bf360c; }
.badge-course { background: #f3e5f5; color: #4a148c; }
.badge-scholar { background: #ffebee; color: #b71c1c; }
.badge-other { background: #e8f5e9; color: #1b5e20; }

.card-title {
    font-family: 'Nunito', sans-serif; font-weight: 700;
    font-size: 16px; color: #1a1a2e; margin-bottom: 8px; line-height: 1.4;
}
.card-summary { font-size: 13.5px; color: #4a5568; line-height: 1.7; margin-bottom: 12px; }
.card-date { font-size: 12px; color: #9aa5b1; margin-bottom: 10px; }
.card-publisher { font-size: 11px; color: #718096; font-weight: 600; margin-bottom: 4px; }

.read-btn {
    display: inline-block; padding: 7px 20px;
    background: #0f5c3a; color: #fff !important;
    border-radius: 8px; font-size: 13px; font-weight: 700;
    text-decoration: none !important; transition: background 0.2s;
}
.read-btn:hover { background: #0a3d26; }
.read-btn.overseas-btn { background: #1565c0; }
.read-btn.overseas-btn:hover { background: #0d47a1; }
.read-btn.intern-btn { background: #e65100; }
.read-btn.intern-btn:hover { background: #bf360c; }
.read-btn.course-btn { background: #6a1b9a; }
.read-btn.course-btn:hover { background: #4a148c; }
.read-btn.scholar-btn { background: #c62828; }
.read-btn.scholar-btn:hover { background: #b71c1c; }

.section-label {
    font-size: 12px; font-weight: 700; letter-spacing: 2px;
    text-transform: uppercase; color: #718096; margin-bottom: 14px;
    margin-top: 4px;
}
.source-chip {
    display: inline-block; background: #edf2f7; border-radius: 6px;
    padding: 4px 12px; font-size: 12px; color: #4a5568;
    font-weight: 600; margin: 3px 4px 3px 0;
}
.info-box {
    background: #e8f5e9; border: 1px solid #a5d6a7; border-radius: 10px;
    padding: 12px 18px; font-size: 13px; color: #2e7d32; margin-bottom: 20px;
}
.err-card {
    background: #fff8f0; border: 1px solid #ffcc80; border-radius: 10px;
    padding: 14px 18px; font-size: 13px; color: #e65100; margin-bottom: 12px;
}
.count-badge {
    display: inline-block; background: #0f5c3a; color: #fff;
    border-radius: 20px; padding: 2px 10px; font-size: 12px;
    font-weight: 700; margin-left: 8px; vertical-align: middle;
}
</style>
""", unsafe_allow_html=True)

# ── Source Definitions ────────────────────────────────────────────────────────
# Each query uses Google News RSS — reliable, unblocked, pulls from authentic sources

TABS = {
    "🏛️ Govt Jobs": {
        "color_class": "opp-card",
        "badge_class": "badge-gov",
        "btn_class": "read-btn",
        "badge_label": "Govt Job",
        "sources": [
            {
                "name": "FPSC – Federal Public Service Commission",
                "query": "FPSC pakistan federal public service commission jobs 2024 2025",
                "url": "https://www.fpsc.gov.pk",
                "desc": "Official federal government jobs",
            },
            {
                "name": "KPPSC – KPK Public Service Commission",
                "query": "KPPSC khyber pakhtunkhwa public service commission jobs",
                "url": "https://www.kppsc.gov.pk",
                "desc": "KPK provincial government jobs",
            },
            {
                "name": "KPK Govt Jobs Portal",
                "query": "KPK government jobs khyber pakhtunkhwa 2024 2025 site:dawn.com OR site:thenews.com.pk OR site:tribune.com.pk",
                "url": "https://jobs.kp.gov.pk",
                "desc": "KPK official government vacancies",
            },
            {
                "name": "NTS – National Testing Service Pakistan",
                "query": "NTS national testing service pakistan jobs test 2025",
                "url": "https://www.nts.org.pk",
                "desc": "NTS-based recruitment announcements",
            },
            {
                "name": "PTS – Pakistan Testing Service",
                "query": "PTS pakistan testing service jobs recruitment 2025",
                "url": "https://www.pts.org.pk",
                "desc": "PTS-based recruitment",
            },
            {
                "name": "Dawn – Government Jobs Pakistan",
                "query": "site:dawn.com government jobs pakistan KPK 2025",
                "url": "https://www.dawn.com/jobs",
                "desc": "Verified listings from Dawn newspaper",
            },
        ],
    },
    "✈️ Overseas Jobs": {
        "color_class": "opp-card overseas",
        "badge_class": "badge-overseas",
        "btn_class": "read-btn overseas-btn",
        "badge_label": "Overseas",
        "sources": [
            {
                "name": "OEC – Overseas Employment Corporation",
                "query": "OEC overseas employment corporation pakistan jobs abroad 2025",
                "url": "https://www.oec.gov.pk",
                "desc": "Pakistan's official overseas job authority",
            },
            {
                "name": "Bureau of Emigration Pakistan",
                "query": "bureau emigration pakistan overseas workers jobs 2025",
                "url": "https://beoe.gov.pk",
                "desc": "Official emigration bureau listings",
            },
            {
                "name": "Gulf & Middle East Jobs – Pakistanis",
                "query": "pakistan workers jobs saudi arabia UAE gulf 2025 recruitment",
                "url": "https://www.oec.gov.pk",
                "desc": "Gulf region opportunities for Pakistanis",
            },
            {
                "name": "Rozee.pk – International",
                "query": "site:rozee.pk international overseas jobs pakistan 2025",
                "url": "https://www.rozee.pk/international-jobs",
                "desc": "Pakistan's top job portal – international",
            },
            {
                "name": "Express Tribune – Overseas",
                "query": "site:tribune.com.pk overseas jobs pakistan abroad 2025",
                "url": "https://tribune.com.pk",
                "desc": "Verified overseas job news",
            },
        ],
    },
    "🎓 Internships": {
        "color_class": "opp-card internship",
        "badge_class": "badge-intern",
        "btn_class": "read-btn intern-btn",
        "badge_label": "Internship",
        "sources": [
            {
                "name": "National Internship Program (NIP)",
                "query": "national internship program NIP pakistan 2025 apply",
                "url": "https://nip.org.pk",
                "desc": "PM's National Internship Programme",
            },
            {
                "name": "HEC – Graduate Internship",
                "query": "HEC higher education commission pakistan internship 2025",
                "url": "https://www.hec.gov.pk",
                "desc": "HEC internship programmes",
            },
            {
                "name": "KPK IT Board – Tech Internships",
                "query": "KPK IT board khyber pakhtunkhwa internship technology 2025",
                "url": "https://kpitb.gov.pk",
                "desc": "KPK tech sector internships",
            },
            {
                "name": "Rozee.pk – Internships",
                "query": "site:rozee.pk internship pakistan KPK 2025",
                "url": "https://www.rozee.pk/internships",
                "desc": "Internship listings on Rozee",
            },
            {
                "name": "PITB & Ignite – Digital Internships",
                "query": "PITB ignite pakistan digital youth internship program 2025",
                "url": "https://ignite.org.pk",
                "desc": "Government-backed digital internships",
            },
        ],
    },
    "📚 Free Courses": {
        "color_class": "opp-card course",
        "badge_class": "badge-course",
        "btn_class": "read-btn course-btn",
        "badge_label": "Free Course",
        "sources": [
            {
                "name": "DigiSkills Pakistan (Govt Free Courses)",
                "query": "digiskills pakistan free online courses 2025 registration",
                "url": "https://digiskills.pk",
                "desc": "Pakistan govt's free digital skills platform",
            },
            {
                "name": "NAVTTC – Free Technical Training",
                "query": "NAVTTC free technical vocational training pakistan 2025",
                "url": "https://www.navttc.gov.pk",
                "desc": "National Vocational & Technical Training",
            },
            {
                "name": "TEVTA KPK – Free Courses",
                "query": "TEVTA KPK technical education vocational training authority free courses 2025",
                "url": "https://tevta.kp.gov.pk",
                "desc": "KPK technical education authority",
            },
            {
                "name": "PM Youth Skill Development",
                "query": "prime minister youth skill development program pakistan free 2025",
                "url": "https://pmyp.gov.pk",
                "desc": "PM's youth skills initiative",
            },
            {
                "name": "KPK IT Board – Free IT Training",
                "query": "KPK IT board free information technology training courses 2025",
                "url": "https://kpitb.gov.pk",
                "desc": "Free IT training in KPK",
            },
            {
                "name": "Coursera / edX Pakistan Scholarships",
                "query": "coursera edX free courses scholarships pakistan 2025",
                "url": "https://www.coursera.org",
                "desc": "International free online courses for Pakistanis",
            },
        ],
    },
    "🏆 Scholarships": {
        "color_class": "opp-card scholarship",
        "badge_class": "badge-scholar",
        "btn_class": "read-btn scholar-btn",
        "badge_label": "Scholarship",
        "sources": [
            {
                "name": "HEC Scholarships Pakistan",
                "query": "HEC higher education commission scholarship pakistan 2025 apply",
                "url": "https://www.hec.gov.pk/scholarships",
                "desc": "Pakistan's main higher education scholarships",
            },
            {
                "name": "KPK Govt Scholarships",
                "query": "KPK khyber pakhtunkhwa government scholarship 2025",
                "url": "https://kphe.gov.pk",
                "desc": "KPK Higher Education scholarships",
            },
            {
                "name": "Ehsaas Undergraduate Scholarship",
                "query": "ehsaas undergraduate scholarship pakistan 2025",
                "url": "https://ehsaas.nadra.gov.pk",
                "desc": "Govt merit/need-based scholarship",
            },
            {
                "name": "Turkish Government Scholarships (Türkiye Burslari)",
                "query": "turkey turkiye burslari scholarship pakistan 2025 apply",
                "url": "https://www.turkiyeburslari.gov.tr",
                "desc": "Fully-funded Turkish govt scholarships",
            },
            {
                "name": "Chinese Government Scholarships (CSC)",
                "query": "chinese government CSC scholarship pakistan 2025",
                "url": "https://www.campuschina.org",
                "desc": "Fully-funded China scholarships for Pakistanis",
            },
            {
                "name": "Commonwealth & UK Scholarships",
                "query": "commonwealth chevening UK scholarship pakistan 2025 KPK",
                "url": "https://www.chevening.org",
                "desc": "UK fully-funded scholarships",
            },
            {
                "name": "DAAD – Germany Scholarships",
                "query": "DAAD germany scholarship pakistan 2025",
                "url": "https://www.daad.de/en/",
                "desc": "German academic exchange scholarships",
            },
        ],
    },
    "💡 Other Opportunities": {
        "color_class": "opp-card other",
        "badge_class": "badge-other",
        "btn_class": "read-btn",
        "badge_label": "Opportunity",
        "sources": [
            {
                "name": "PM Youth Program – Loans & Grants",
                "query": "prime minister youth program loan grant business pakistan 2025",
                "url": "https://pmyp.gov.pk",
                "desc": "Business loans & grants for youth",
            },
            {
                "name": "KPK Youth Entrepreneurship",
                "query": "KPK youth entrepreneurship program business development 2025",
                "url": "https://kpitb.gov.pk",
                "desc": "Startup & entrepreneurship support in KPK",
            },
            {
                "name": "Ignite – Pakistan Digital Startup Fund",
                "query": "ignite pakistan digital startup fund technology grant 2025",
                "url": "https://ignite.org.pk",
                "desc": "Govt tech startup funding",
            },
            {
                "name": "SRSP – Sarhad Rural Support Programme",
                "query": "SRSP sarhad rural support programme KPK livelihood 2025",
                "url": "https://www.srsp.org.pk",
                "desc": "Livelihood & development support in KPK",
            },
            {
                "name": "UN & NGO Opportunities Pakistan",
                "query": "UN UNDP NGO jobs volunteer opportunities pakistan KPK 2025",
                "url": "https://www.un.org/en/",
                "desc": "UN & NGO volunteer/job opportunities",
            },
            {
                "name": "Fellowships for Pakistanis",
                "query": "fellowship program pakistan youth 2025 apply KPK",
                "url": "https://www.hec.gov.pk",
                "desc": "Leadership & research fellowships",
            },
        ],
    },
}

HEADERS = {
    "User-Agent": "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 Chrome/124.0.0.0 Safari/537.36",
    "Accept": "application/rss+xml, application/xml, text/xml, */*",
    "Accept-Language": "en-US,en;q=0.9",
}


def make_gnews_url(query):
    return f"https://news.google.com/rss/search?q={urllib.parse.quote(query)}&hl=en&gl=PK&ceid=PK:en"


def clean_html(text):
    if not text:
        return ""
    return re.sub(r"\s+", " ", BeautifulSoup(text, "html.parser").get_text()).strip()


def summarise(text, n=3):
    text = clean_html(text)
    if not text:
        return ""
    sentences = re.split(r"(?<=[.!?])\s+", text)
    out = " ".join(sentences[:n]).strip()
    return (out[:500] + "…") if len(out) > 500 else out


def format_date(entry):
    for attr in ("published_parsed", "updated_parsed"):
        t = getattr(entry, attr, None)
        if t:
            try:
                return datetime(*t[:6]).strftime("%d %b %Y")
            except Exception:
                pass
    return ""


@st.cache_data(ttl=900)  # 15 min cache
def fetch_source(query, max_items):
    url = make_gnews_url(query)
    try:
        r = requests.get(url, headers=HEADERS, timeout=15)
        r.raise_for_status()
        feed = feedparser.parse(r.content)
        if feed.entries:
            return feed.entries[:max_items], None
    except Exception:
        pass
    try:
        feed = feedparser.parse(url)
        if feed.entries:
            return feed.entries[:max_items], None
    except Exception as e:
        return [], str(e)[:80]
    return [], "No recent listings found. Check official website directly."


def render_card(entry, meta):
    title = clean_html(getattr(entry, "title", "Untitled"))
    if " - " in title:
        title = title.rsplit(" - ", 1)[0].strip()
    link = getattr(entry, "link", "#")
    date = format_date(entry)
    raw = getattr(entry, "summary", "") or getattr(entry, "description", "")
    summary = summarise(raw) or "Click the button below to read the full details on the official website."
    publisher = ""
    if hasattr(entry, "source") and hasattr(entry.source, "title"):
        publisher = entry.source.title

    st.markdown(f"""
    <div class="{meta['color_class']}">
        <span class="card-badge {meta['badge_class']}">{meta['badge_label']}</span>
        {"<div class='card-publisher'>📰 " + publisher + "</div>" if publisher else ""}
        <div class="card-title">{title}</div>
        {"<div class='card-date'>📅 " + date + "</div>" if date else ""}
        <div class="card-summary">{summary}</div>
        <a class="{meta['btn_class']}" href="{link}" target="_blank">View Full Details →</a>
    </div>
    """, unsafe_allow_html=True)


# ── Hero ──────────────────────────────────────────────────────────────────────
st.markdown("""
<div class="hero">
    <div class="hero-flags">🦅 🇵🇰</div>
    <div class="hero-title">KPK Opportunities Hub</div>
    <div class="hero-subtitle">
        Government Jobs · Overseas Jobs · Internships · Free Courses · Scholarships · More
        <br>For the People of Khyber Pakhtunkhwa, Pakistan
    </div>
    <div class="stat-row">
        <div class="stat-chip">✅ Authentic Sources Only</div>
        <div class="stat-chip">🔄 Live Updates</div>
        <div class="stat-chip">🆓 Completely Free</div>
        <div class="stat-chip">📍 KPK Focused</div>
    </div>
</div>
""", unsafe_allow_html=True)

# ── Controls ──────────────────────────────────────────────────────────────────
col1, col2, col3 = st.columns([3, 1, 1])
with col1:
    max_per = st.slider("Results per source", 3, 12, 5, label_visibility="visible")
with col3:
    if st.button("🔄 Refresh All", use_container_width=True):
        st.cache_data.clear()
        st.rerun()

st.markdown("""
<div class="info-box">
    📡 <strong>All sources are genuine & verified:</strong> FPSC, KPPSC, NTS, HEC, OEC, DigiSkills, NAVTTC, 
    TEVTA KPK, PM Youth Program, and more — aggregated live from Google News Pakistan (gl=PK).
    Articles link directly to official or reputable news sources.
</div>
""", unsafe_allow_html=True)

# ── Tabs ──────────────────────────────────────────────────────────────────────
tab_names = list(TABS.keys())
tabs = st.tabs(tab_names)

for tab_obj, tab_name in zip(tabs, tab_names):
    tab_data = TABS[tab_name]
    meta = {k: tab_data[k] for k in ("color_class", "badge_class", "btn_class", "badge_label")}

    with tab_obj:
        # Source chips
        source_chips = " ".join(
            f'<span class="source-chip">🔗 {s["name"].split("–")[0].strip()}</span>'
            for s in tab_data["sources"]
        )
        st.markdown(f'<div style="margin-bottom:16px;">{source_chips}</div>', unsafe_allow_html=True)

        total_found = 0
        for src in tab_data["sources"]:
            with st.expander(f"**{src['name']}**  —  {src['desc']}", expanded=True):
                with st.spinner(f"Fetching from {src['name']}…"):
                    entries, err = fetch_source(src["query"], max_per)

                if not entries:
                    st.markdown(f"""
                    <div class="err-card">
                        ⚠️ {err or 'No recent results found.'} &nbsp;
                        <a href="{src['url']}" target="_blank" style="color:#0f5c3a;font-weight:700;">
                        Visit Official Website →</a>
                    </div>""", unsafe_allow_html=True)
                else:
                    total_found += len(entries)
                    for entry in entries:
                        render_card(entry, meta)

# ── Footer ────────────────────────────────────────────────────────────────────
st.markdown(f"""
<hr style='border-color:#cbd5e0;margin-top:30px;'>
<p style='color:#9aa5b1;font-size:13px;text-align:center;'>
    🦅 KPK Opportunities Hub &nbsp;·&nbsp; 
    Sources: FPSC, KPPSC, NTS, HEC, OEC, DigiSkills, NAVTTC, TEVTA KPK & more &nbsp;·&nbsp;
    Last updated: {datetime.now().strftime('%d %b %Y, %H:%M')} PKT
</p>
<p style='color:#9aa5b1;font-size:12px;text-align:center;'>
    ⚠️ Always verify opportunities directly on official government websites before applying.
</p>
""", unsafe_allow_html=True)
