# Drug Reviews NLP Analysis

**Finding better treatment alternatives through 215,000 patient voices**

---

## The Business Case

Every year, pharmaceutical companies lose billions to patient non-adherence. The industry average hovers around 50%—half of patients stop taking their medications. The standard response is more education, more reminders, more apps. But what if the problem isn't forgetfulness? What if patients are stopping because their drug just doesn't work well for them—and better alternatives exist?

This analysis mines 215,063 patient drug reviews to answer a question that matters: **For any given condition, which drugs dramatically outperform others, and how do we surface that information to patients and providers?**

The data reveals a 5-point gap between best and worst drugs within the same condition category. That's not marginal improvement—that's the difference between a treatment that works and one that doesn't. For conditions like Depression, Pain, and Birth Control, patients on low-rated drugs are having systematically worse experiences than those on alternatives. The switching opportunity is quantifiable.

This isn't an academic exercise. A healthtech platform could use these insights to build a drug comparison tool. A pharma company could use them to identify where competitors are failing. A hospital system could use them to optimize formulary decisions. The patient voice data exists—the question is who acts on it first.

---

## The Core Finding

| Metric | Value | What It Means |
|--------|-------|---------------|
| **5.0+ points** | Rating gap between best and worst drugs per condition | Patients on low-rated drugs have dramatically worse outcomes than those on alternatives |
| **8 conditions** | Major conditions with average rating below 6.0 | Systematic unmet need affecting millions of patients annually |
| **$27M+** | Estimated revenue at risk from sentiment-rating divergence | Patients giving high ratings but negative sentiment are likely to discontinue |

---

## Dataset

- **Source:** UCI Drug Review Dataset (originally from Drugs.com)
- **Size:** 215,063 patient reviews
- **Time Period:** 2008-2017
- **Scope:** 3,436 unique drugs across 885 conditions

**Fields:**
- `drugName` — Name of the drug reviewed
- `condition` — Medical condition being treated
- `review` — Patient's written review text
- `rating` — Patient rating (1-10 scale)
- `date` — Review date
- `usefulCount` — Number of users who found the review helpful

---

## Analysis Structure

1. **Business Context** — Problem framing, key questions, success criteria
2. **Data Loading & SQL Setup** — SQLite database creation with normalized schema
3. **Exploratory Analysis via SQL** — Condition rankings, drug gaps, temporal trends, engagement patterns
4. **NLP Analysis** — VADER sentiment scoring, topic modeling (TF-IDF + NMF), side effect extraction
5. **The Core Finding** — Drug alternative gap visualization
6. **Financial Impact Model** — Adherence risk quantification, revenue at risk
7. **Recommendations** — Four prioritized actions with impact/effort assessment

---

## Key Findings

1. **Rating Polarization:** 45% of all reviews are either 1 or 10. Patients don't give nuanced feedback—drugs either work or they don't.

2. **The Birth Control Crisis:** 18% of all reviews are for Birth Control, yet it has below-average satisfaction (6.08 vs 7.19). The most-discussed category is systematically underserving patients.

3. **Temporal Decline:** Average ratings dropped from 8.0 (2014) to 6.0 (2017)—a 25% decline that needs to be normalized in any longitudinal analysis.

4. **Hidden Dissatisfaction:** 7.2% of reviews with high ratings (8+) have negative VADER sentiment. These patients are giving the drug a chance but expressing concerns that predict future non-adherence.

5. **Side Effect Signals:** 34% of 1-star reviews mention specific side effects. Nausea, weight gain, and mood changes are the most predictive of negative outcomes.

---

## Recommendations

| Priority | Recommendation | Owner | Impact | Effort |
|----------|---------------|-------|--------|--------|
| 1 | Launch Drug Alternative Comparison Tool | Product / Digital Health | $5-10M adherence improvement | Medium (3-6 months) |
| 2 | Implement Sentiment-Rating Divergence Alerts | Patient Experience | $2-5M risk mitigation | Low (dashboard) |
| 3 | Prioritize Underserved Conditions in R&D Pipeline | Portfolio Strategy | $50M+ market opportunity | High (strategic) |
| 4 | Side Effect Communication Intervention | Medical Affairs | $1-2M support cost reduction | Low (content) |

---

## Streamlit Dashboard

The project includes an interactive **Drug Alternative Finder** dashboard built with Streamlit.

**Features:**
- Select a medical condition to explore
- View condition overview metrics (review count, average rating, drug options)
- Compare highest and lowest rated drugs side-by-side
- Drill into specific drug details with ratings, side effects, and sample reviews

**Run the dashboard:**
```bash
streamlit run app.py
```

---

## How to Run

### Requirements
```bash
pip install -r requirements.txt
```

### NLTK Data
```python
import nltk
nltk.download('vader_lexicon')
nltk.download('stopwords')
nltk.download('punkt')
nltk.download('wordnet')
```

### Setup
1. Place `drugsComTrain_raw.csv` and `drugsComTest_raw.csv` in the `data/` folder
2. Open `drug_reviews_nlp.ipynb` in Jupyter
3. Run all cells sequentially
4. Run `streamlit run app.py` to launch the dashboard

### Output Files
- `drug_reviews.db` — SQLite database with normalized schema
- Interactive Plotly visualizations embedded in notebook
- Streamlit dashboard for drug comparison

---

## Technical Notes

**SQL vs Pandas:** All major aggregations are performed in SQL. This demonstrates query skills for portfolio purposes and is more memory-efficient for large datasets.

**Sentiment Methodology:** VADER was chosen over transformer-based models for interpretability and speed. Medical terminology is partially handled by VADER's lexicon, though a custom medical sentiment model would improve accuracy.

**Topic Modeling:** NMF (Non-negative Matrix Factorization) was used instead of LDA because it produces more interpretable topics for short-text corpora like reviews.

**Financial Model Assumptions:** Revenue impact estimates use conservative multipliers. The 100-patients-per-review assumption is based on typical review submission rates for consumer health platforms. Actual impact would require validation with adherence data.

**Limitations:** The dataset ends in 2017. Drug approvals, reformulations, and market dynamics have changed. Findings should be validated against current review data before production use.

---

*Built with Python, SQL, NLTK, scikit-learn, Plotly, and Streamlit.*
