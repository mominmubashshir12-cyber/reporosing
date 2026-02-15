# Sprint 2: Core Integrations - Implementation Guide

## 🎯 Overview
Sprint 2 adds 5 high-impact features that integrate external data sources to provide clinical validation and molecular insights.

**Estimated Time**: ~33 hours (1 week)

---

## 📋 Features to Implement

### 1. Clinical Trials Integration ⭐ (6 hours)
### 2. Side Effects Database (5 hours)
### 3. Molecular Structure Visualization ⭐ (8 hours)
### 4. Drug-Drug Interaction Checker (6 hours)
### 5. Confidence Score Explanations (8 hours)

---

## 🚀 Feature 1: Clinical Trials Integration

**Goal**: Show active clinical trials for each drug-disease prediction

**API**: ClinicalTrials.gov REST API (free, no key required)

**Implementation Steps**:

1. Create `model/clinical_trials.py`
2. Add trial search function
3. Integrate into predictions tab
4. Add expandable trial cards

**Files to Create/Modify**:
- `model/clinical_trials.py` (new)
- `app/app.py` (modify - add trials to predictions)

**Time**: 6 hours

---

## 🩺 Feature 2: Side Effects Database

**Goal**: Display known side effects for each drug

**Data Source**: SIDER database or FDA FAERS

**Implementation Steps**:

1. Download SIDER database
2. Create `data/side_effects.csv`
3. Create `model/side_effects.py`
4. Add to drug info section

**Time**: 5 hours

---

## 🧪 Feature 3: Molecular Structure Visualization

**Goal**: Interactive 3D molecule viewer

**Libraries**: RDKit + 3Dmol.js

**Implementation Steps**:

1. Install RDKit
2. Create `model/molecular.py`
3. Add PubChem SMILES lookup
4. Generate 3D HTML viewer
5. Add to predictions tab

**Dependencies**:
```bash
pip install rdkit requests
```

**Time**: 8 hours

---

## ⚠️ Feature 4: Drug-Drug Interactions

**Goal**: Check safety of drug combinations

**Data Source**: DrugBank interactions

**Implementation Steps**:

1. Download DrugBank data
2. Create `data/interactions.csv`
3. Create `model/interactions.py`
4. Add interaction checker UI

**Time**: 6 hours

---

## 💡 Feature 5: Confidence Explanations

**Goal**: Explain why predictions have their scores

**Method**: Embedding analysis + similar cases

**Implementation Steps**:

1. Add to `model/predict.py`
2. Create explanation function
3. Add expandable explanation UI
4. Show similar known cases

**Time**: 8 hours

---

## 📦 Dependencies to Install

```bash
# Core dependencies
pip install rdkit-pypi>=2022.9.1
pip install requests>=2.31.0
pip install beautifulsoup4>=4.12.0

# Optional (for better molecule rendering)
pip install pillow>=10.0.0
```

---

## 🗂️ Data Files Needed

### SIDER Side Effects Database
- **URL**: http://sideeffects.embl.de/download/
- **File**: `meddra_all_se.tsv`
- **Location**: `data/side_effects.tsv`

### DrugBank Interactions
- **URL**: https://go.drugbank.com/releases/latest
- **File**: `drug_interactions.csv`
- **Location**: `data/drug_interactions.csv`
- **Note**: Requires free account

---

## 🎨 UI Changes

### Predictions Table Tab
- Add expandable "Clinical Trials" section per disease
- Add "Side Effects" info badge
- Add "View 3D Structure" button
- Add "Explain Score" expandable

### New Sidebar Section
- "Drug Safety Info"
  - Side effects summary
  - Interaction warnings

---

## ✅ Testing Checklist

- [ ] Clinical trials API returns valid data
- [ ] Side effects load from local file
- [ ] 3D molecule renders correctly
- [ ] Interaction checker works
- [ ] Explanation shows relevant info
- [ ] All features work offline (except trials)

---

## 🚧 Implementation Order

**Day 1-2: Clinical Trials** (most visible impact)
**Day 3: Side Effects** (requires data download)
**Day 4-5: 3D Molecules** (most complex)
**Day 6: Interactions** (requires data download)
**Day 7: Confidence Explanations** (ties everything together)

---

## 📝 Notes

- Clinical Trials API works without authentication
- SIDER database is open source
- DrugBank requires free academic license
- RDKit installation may take time
- 3Dmol.js loads from CDN (no install needed)

---

**Ready to start with Feature 1: Clinical Trials Integration!**
