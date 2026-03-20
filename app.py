import streamlit as st
import pandas as pd
import sqlite3
import gzip
import shutil
import os
from collections import Counter

# Decompress database if needed (for deployment)
if not os.path.exists('drug_reviews.db') and os.path.exists('drug_reviews.db.gz'):
    with gzip.open('drug_reviews.db.gz', 'rb') as f_in:
        with open('drug_reviews.db', 'wb') as f_out:
            shutil.copyfileobj(f_in, f_out)

# Config
st.set_page_config(
    page_title="Drug Alternative Finder",
    layout="wide",
    initial_sidebar_state="collapsed"
)

# Colors (Slack-inspired)
BG = '#1a1d21'
CARD = '#2c2f33'
BORDER = '#424549'
TEXT = '#d1d2d3'
TEXT_DIM = '#9a9b9d'
GREEN = '#2eb67d'
RED = '#e01e5a'

# CSS
st.markdown(f"""
<style>
    .stApp {{
        background-color: {BG};
    }}

    h1, h2, h3, p, span, label {{
        color: {TEXT} !important;
    }}

    .header {{
        text-align: center;
        padding: 2rem 0 1rem 0;
    }}

    .header h1 {{
        font-size: 1.75rem;
        font-weight: 600;
        margin-bottom: 0.5rem;
    }}

    .header p {{
        color: {TEXT_DIM} !important;
        font-size: 0.95rem;
    }}

    .card {{
        background: {CARD};
        border: 1px solid {BORDER};
        border-radius: 8px;
        padding: 1.25rem;
    }}

    .metric {{
        text-align: center;
    }}

    .metric .value {{
        font-size: 2rem;
        font-weight: 600;
    }}

    .metric .value.positive {{
        color: {GREEN};
    }}

    .metric .value.negative {{
        color: {RED};
    }}

    .metric .label {{
        font-size: 0.75rem;
        color: {TEXT_DIM};
        text-transform: uppercase;
        letter-spacing: 0.5px;
        margin-top: 0.25rem;
    }}

    .drug-card {{
        background: {CARD};
        border: 1px solid {BORDER};
        border-radius: 6px;
        padding: 1rem;
        margin-bottom: 0.5rem;
        cursor: pointer;
        transition: border-color 0.2s;
    }}

    .drug-card:hover {{
        border-color: {TEXT_DIM};
    }}

    .drug-card.top {{
        border-left: 3px solid {GREEN};
    }}

    .drug-card.bottom {{
        border-left: 3px solid {RED};
    }}

    .drug-card .name {{
        font-weight: 500;
        font-size: 0.95rem;
        margin-bottom: 0.25rem;
    }}

    .drug-card .stats {{
        font-size: 0.8rem;
        color: {TEXT_DIM};
        margin-bottom: 0.5rem;
    }}

    .bar-bg {{
        background: {BORDER};
        border-radius: 3px;
        height: 4px;
    }}

    .bar-fill {{
        height: 4px;
        border-radius: 3px;
    }}

    .section {{
        padding: 1.5rem 0;
        margin-top: 1rem;
        border-top: 1px solid {BORDER};
    }}

    .section:first-of-type {{
        border-top: none;
        margin-top: 0;
    }}

    .section-title {{
        font-size: 0.9rem;
        font-weight: 600;
        color: {TEXT} !important;
        text-transform: uppercase;
        letter-spacing: 0.5px;
        margin: 0 0 1rem 0;
        padding-bottom: 0.5rem;
    }}

    .sub-section-title {{
        font-size: 0.8rem;
        font-weight: 500;
        color: {TEXT_DIM} !important;
        text-transform: uppercase;
        letter-spacing: 0.5px;
        margin: 1.5rem 0 0.75rem 0;
        padding-top: 1rem;
        border-top: 1px solid {BORDER};
    }}

    .column-label {{
        font-weight: 500;
        margin-bottom: 0.5rem;
        font-size: 0.85rem;
    }}

    .column-label.positive {{
        color: {GREEN};
    }}

    .column-label.negative {{
        color: {RED};
    }}

    .empty-state {{
        color: {TEXT_DIM};
        font-size: 0.85rem;
    }}

    .review-box {{
        background: {BG};
        border: 1px solid {BORDER};
        border-radius: 6px;
        padding: 1rem;
        margin-bottom: 0.75rem;
        font-size: 0.85rem;
        color: {TEXT_DIM};
    }}

    .review-box .rating {{
        color: {TEXT};
        font-weight: 500;
        margin-bottom: 0.5rem;
    }}

    .tag {{
        display: inline-block;
        background: {BORDER};
        padding: 0.25rem 0.5rem;
        border-radius: 4px;
        font-size: 0.75rem;
        margin-right: 0.25rem;
        margin-bottom: 0.25rem;
    }}

    #MainMenu {{visibility: hidden;}}
    footer {{visibility: hidden;}}

    .stSelectbox label {{
        color: {TEXT_DIM} !important;
        font-size: 0.8rem;
        text-transform: uppercase;
        letter-spacing: 0.5px;
    }}
</style>
""", unsafe_allow_html=True)


# Load data
@st.cache_data
def load_data():
    conn = sqlite3.connect('drug_reviews.db')
    df = pd.read_sql("""
        SELECT r.review_id, d.drug_name, c.condition_name, r.review_text,
               r.rating, r.useful_count
        FROM reviews r
        JOIN drugs d ON r.drug_id = d.drug_id
        JOIN conditions c ON r.condition_id = c.condition_id
    """, conn)
    conn.close()
    return df


@st.cache_data
def get_conditions(df):
    counts = df['condition_name'].value_counts()
    return counts[counts >= 200].index.tolist()


@st.cache_data
def get_drug_stats(df, condition):
    cond_df = df[df['condition_name'] == condition]
    stats = cond_df.groupby('drug_name').agg(
        avg_rating=('rating', 'mean'),
        review_count=('rating', 'count'),
        pct_positive=('rating', lambda x: (x >= 8).sum() / len(x) * 100)
    ).round(1)
    stats = stats[stats['review_count'] >= 20].sort_values('avg_rating', ascending=False)
    return stats.reset_index(), cond_df


df = load_data()
conditions = get_conditions(df)

# Header
st.markdown("""
<div class="header">
    <h1>Drug Alternative Finder</h1>
    <p>Find better treatment options based on 215,000+ patient reviews</p>
</div>
""", unsafe_allow_html=True)

# Step 1: Select condition
st.markdown('<div class="section">', unsafe_allow_html=True)
st.markdown('<p class="section-title">Step 1: Select your condition</p>', unsafe_allow_html=True)

selected_condition = st.selectbox(
    "CONDITION",
    conditions,
    index=conditions.index("Depression") if "Depression" in conditions else 0,
    label_visibility="collapsed"
)

drug_stats, cond_df = get_drug_stats(df, selected_condition)

# Metrics
st.markdown('<p class="sub-section-title">Condition Overview</p>', unsafe_allow_html=True)

col1, col2, col3 = st.columns(3)

with col1:
    st.markdown(f"""
    <div class="card metric">
        <div class="value">{len(cond_df):,}</div>
        <div class="label">Reviews</div>
    </div>
    """, unsafe_allow_html=True)

with col2:
    avg = cond_df['rating'].mean()
    color_class = "positive" if avg >= 7 else "negative"
    st.markdown(f"""
    <div class="card metric">
        <div class="value {color_class}">{avg:.1f}</div>
        <div class="label">Avg Rating</div>
    </div>
    """, unsafe_allow_html=True)

with col3:
    st.markdown(f"""
    <div class="card metric">
        <div class="value">{len(drug_stats)}</div>
        <div class="label">Drug Options</div>
    </div>
    """, unsafe_allow_html=True)

st.markdown('</div>', unsafe_allow_html=True)

# Step 2: See alternatives
st.markdown('<div class="section">', unsafe_allow_html=True)
st.markdown('<p class="section-title">Step 2: Compare alternatives</p>', unsafe_allow_html=True)

# Drug lists
col_best, col_worst = st.columns(2)

with col_best:
    st.markdown('<p class="column-label positive">Highest Rated</p>', unsafe_allow_html=True)
    for _, row in drug_stats.head(5).iterrows():
        pct = row['avg_rating'] * 10
        st.markdown(f"""
        <div class="drug-card top">
            <div class="name">{row['drug_name']}</div>
            <div class="stats">{row['avg_rating']}/10 · {int(row['pct_positive'])}% positive · {int(row['review_count'])} reviews</div>
            <div class="bar-bg"><div class="bar-fill" style="width:{pct}%; background:{GREEN}"></div></div>
        </div>
        """, unsafe_allow_html=True)

with col_worst:
    st.markdown('<p class="column-label negative">Lowest Rated</p>', unsafe_allow_html=True)
    for _, row in drug_stats.tail(5).iloc[::-1].iterrows():
        pct = row['avg_rating'] * 10
        st.markdown(f"""
        <div class="drug-card bottom">
            <div class="name">{row['drug_name']}</div>
            <div class="stats">{row['avg_rating']}/10 · {int(row['pct_positive'])}% positive · {int(row['review_count'])} reviews</div>
            <div class="bar-bg"><div class="bar-fill" style="width:{pct}%; background:{RED}"></div></div>
        </div>
        """, unsafe_allow_html=True)

st.markdown('</div>', unsafe_allow_html=True)

# Step 3: Drug details
st.markdown('<div class="section">', unsafe_allow_html=True)
st.markdown('<p class="section-title">Step 3: Get details on a specific drug</p>', unsafe_allow_html=True)

selected_drug = st.selectbox(
    "DRUG",
    drug_stats['drug_name'].tolist(),
    label_visibility="collapsed"
)

drug_data = cond_df[cond_df['drug_name'] == selected_drug]
drug_row = drug_stats[drug_stats['drug_name'] == selected_drug].iloc[0]

# Drug metrics
col1, col2, col3, col4 = st.columns(4)

with col1:
    color_class = "positive" if drug_row['avg_rating'] >= 7 else "negative"
    st.markdown(f"""
    <div class="card metric">
        <div class="value {color_class}">{drug_row['avg_rating']}</div>
        <div class="label">Rating</div>
    </div>
    """, unsafe_allow_html=True)

with col2:
    st.markdown(f"""
    <div class="card metric">
        <div class="value">{int(drug_row['pct_positive'])}%</div>
        <div class="label">Positive</div>
    </div>
    """, unsafe_allow_html=True)

with col3:
    st.markdown(f"""
    <div class="card metric">
        <div class="value">{int(drug_row['review_count'])}</div>
        <div class="label">Reviews</div>
    </div>
    """, unsafe_allow_html=True)

with col4:
    rank = drug_stats[drug_stats['drug_name'] == selected_drug].index[0] + 1
    total = len(drug_stats)
    st.markdown(f"""
    <div class="card metric">
        <div class="value">#{rank}</div>
        <div class="label">of {total} drugs</div>
    </div>
    """, unsafe_allow_html=True)

# Side effects
st.markdown('<p class="sub-section-title">Common Side Effects Mentioned</p>', unsafe_allow_html=True)

side_effects = ['nausea', 'headache', 'dizziness', 'fatigue', 'weight gain', 'insomnia',
                'drowsiness', 'anxiety', 'dry mouth', 'constipation']
se_counts = Counter()
for text in drug_data['review_text'].dropna():
    for se in side_effects:
        if se in str(text).lower():
            se_counts[se] += 1

if se_counts:
    tags_html = ''.join([f'<span class="tag">{se} ({count})</span>' for se, count in se_counts.most_common(6)])
    st.markdown(tags_html, unsafe_allow_html=True)
else:
    st.markdown('<span class="empty-state">No common side effects detected</span>', unsafe_allow_html=True)

# Sample reviews
st.markdown('<p class="sub-section-title">Sample Reviews</p>', unsafe_allow_html=True)

col_pos, col_neg = st.columns(2)

with col_pos:
    st.markdown('<p class="column-label positive">Positive</p>', unsafe_allow_html=True)
    pos = drug_data[drug_data['rating'] >= 8].sort_values('useful_count', ascending=False).head(2)
    for _, r in pos.iterrows():
        text = str(r['review_text'])[:250] + "..." if len(str(r['review_text'])) > 250 else str(r['review_text'])
        st.markdown(f"""
        <div class="review-box">
            <div class="rating">Rating: {r['rating']}/10</div>
            {text}
        </div>
        """, unsafe_allow_html=True)

with col_neg:
    st.markdown('<p class="column-label negative">Critical</p>', unsafe_allow_html=True)
    neg = drug_data[drug_data['rating'] <= 4].sort_values('useful_count', ascending=False).head(2)
    for _, r in neg.iterrows():
        text = str(r['review_text'])[:250] + "..." if len(str(r['review_text'])) > 250 else str(r['review_text'])
        st.markdown(f"""
        <div class="review-box">
            <div class="rating">Rating: {r['rating']}/10</div>
            {text}
        </div>
        """, unsafe_allow_html=True)

st.markdown('</div>', unsafe_allow_html=True)

# Footer
st.markdown(f"""
<div style="text-align:center; padding:2rem 0; color:{TEXT_DIM}; font-size:0.8rem; margin-top:2rem; border-top:1px solid {BORDER};">
    Data: UCI Drug Review Dataset (215,063 reviews) · For informational purposes only · Consult a healthcare provider
</div>
""", unsafe_allow_html=True)
