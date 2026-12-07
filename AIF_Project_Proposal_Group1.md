**RESEARCH PROPOSAL**

# An Adaptive Attacker–Defender Framework for Adversarial Testing VAT Fraud Detection in UAE E-Invoicing

| Field | Detail |
|---|---|
| **Course** | MAIB AI 217 · AI in Finance |
| **Programme** | Master of AI in Business, SP Jain School of Global Management |
| **Focus area** | Forensic applications of AI: detection of fraud and money laundering |
| **Team members** | Anurag Devarakonda · Anish Borkar · Neha Thapa · Nandana Santhosh |
| **Submitted** | 1 December 2026 |

**Division of responsibility**

| Team member | Proposal section owned | Project phase owned | Main deliverables |
| --- | --- | --- | --- |
| **Neha Thapa** | Abstract; 1. Introduction; 3.2 Fraud scenario catalogue; 4.13 Ethics and responsible research | Domain and regulation: rule register, PINT-AE pre-check, VAT rules layer, scripted attacker, expert-review liaison, ethics | Rule register with tests; scenario typologies F1–F7; scripted attacker |
| **Nandana Santhosh** | 3. Data (except 3.2) | Synthetic data: market generator, legitimate edge cases, labels and splits, validity checks; blind designer of held-out families F5 and F7 | Pilot and research datasets; data validity report (V1, V2, V5) |
| **Anish Borkar** | 2. Literature survey; References | Defender: feature groups, ML and anomaly layers, threshold calibration, Experiment 1 (with rotation check), retraining in Experiment 3 | Frozen D-MEM and D-FULL defenders; Experiment 1 results |
| **Anurag Devarakonda** | 4. Formulation (except 4.13); final editing and integration | Adversarial: environment, random, bandit and RL attackers, Experiment 2, attack side of Experiment 3, statistics, integration | Attack and hardening results; integrated reports and code |

*All four members contribute to writing and review. Each owner is accountable for the quality of their section and project phase.*

## Abstract

The United Arab Emirates (UAE) makes structured e-invoicing mandatory from 1 January 2027, with every invoice validated against the Peppol-based PINT-AE standard which is the official technical framework for UAE electronic invoicing, combining **Peppol** (the global delivery network) with **PINT-AE** (the UAE-specific invoice data format). However, invoice-level validation alone may not be sufficient to identify suspicious commercial activity, particularly when transactions involve multiple entities or occur across different tax periods. FTA Decision No. 13 of 2026 now writes this distinction into law: a valid tax invoice is no longer sufficient grounds for recovering input VAT. Fraud therefore moves to **valid-but-suspicious** patterns that only risk models looking at history and relationships between companies can detect, and those models can in turn be probed and evaded by adaptive fraudsters.

Our research proposes an adaptive attacker–defender framework to test and harden AI-based VAT fraud detection in a UAE-aligned synthetic environment. A layered defender takes a tax-authority view and combines PINT-AE validation, VAT rules, gradient-boosted classification and anomaly detection over per-invoice, history and graph features. Four attackers (random, scripted, contextual bandit and sequential reinforcement learning) control a small set of synthetic companies and must keep every invoice valid while seeking undetected illicit VAT credits.

Three research questions ask whether a sequential attacker finds more weaknesses than simpler attackers and under what conditions; whether its discoveries make better hardening data at a fixed false-positive rate, tested on fraud families held out from training; and which defender layers and features matter most. Unlike earlier reinforcement-learning attacks on fraud detectors, our attacks are constrained by a real regulatory standard, unfold across several companies and tax periods, and are compared with a bandit control that isolates the value of planning. All claims are comparative and made within a synthetic environment whose realism is validated layer by layer.

**Research problem:** Can adaptive adversarial testing expose weaknesses in AI-based VAT fraud detection under real e-invoicing constraints, can those weaknesses be turned into a more robust detector without more false positives, and which elements of the detector drive its resilience? Table 1 breaks this into three research questions.

## 1. Introduction

### 1.1 VAT and the credit chain

Value added tax (VAT) is collected in stages. Each business charges **output VAT** on its sales, deducts the **input VAT** it paid on purchases, and remits the difference. In the UAE, VAT has applied at a standard rate of 5% since 2018 under Federal Decree-Law No. 8 of 2017 and is administered by the Federal Tax Authority (FTA) (UAE Government, 2017). The deduction mechanism creates a **credit chain**: when a buyer reclaims input VAT, the state relies on its supplier declaring and paying the matching output VAT. VAT fraud exploits breaks in that chain. A buyer claims credit for supplies that never took place, or a supplier charges VAT, files a nil return and disappears without paying it, which is the missing-trader pattern behind carousel fraud (Keen & Smith, 2006).

The sums involved are large. EU member states failed to collect an estimated €128 billion of VAT in 2023, 9.5% of the total liability (European Commission, 2025); fraud is a substantial, if unquantified, part of this compliance gap. No consolidated public figure exists for the UAE, but individual cases are significant: in December 2024 the UAE Attorney-General referred 15 defendants and 12 companies to criminal court over forged documents used to claim more than AED 107 million in VAT refunds on fictitious goods, with the proceeds allegedly laundered (The National, 2024). VAT fraud is therefore not only a tax-compliance issue but organised financial crime, frequently linked to document forgery and money laundering.

### 1.2 UAE e-invoicing and Decision 13: valid is not genuine

The UAE is moving business-to-business invoicing onto a structured, nationally regulated network. Ministerial Decisions No. 243 and 244 of 2025 establish the e-invoicing system and its phased rollout: a pilot from 1 July 2026, mandatory adoption from 1 January 2027 for businesses with annual revenue of AED 50 million or more, from 1 July 2027 for smaller businesses, and from 1 October 2027 for government entities (Ministry of Finance, 2025). The system follows a five-corner exchange model: the supplier (C1) and buyer (C4) exchange invoices through accredited service providers (C2, C3), which also report tax data to the FTA (C5). Every invoice must conform to **PINT-AE**, the UAE specialisation of the Peppol International invoice model, whose latest release at the time of writing is version 1.0.4 of 2 June 2026 (OpenPeppol, 2026).

PINT-AE validation checks structure, mandatory fields, code lists and arithmetic. It does not and cannot check whether goods were delivered, whether the supplier is genuine, or whether a series of individually valid invoices forms a scheme. The FTA has now made this gap explicit. **Decision No. 13 of 2026**, issued on 22 July 2026 under Article 54(bis) of the VAT law and effective from 1 October 2026, sets the measures taxpayers must take to verify the validity and integrity of supplies before deducting input tax; input tax can be denied where a supply chain is connected to evasion and the taxpayer knew or should have known (Federal Tax Authority, 2026). Supplies below AED 10,000 excluding VAT may be exempted from these verification measures. In short, the law itself now states that **a valid invoice is not proof of a genuine supply**. This is the thesis of our project: *validity is the constraint; authenticity is the target.*

E-invoicing also changes what a tax authority can see. Structured, near-real-time invoice data from both sides of each transaction, combined with periodic VAT returns, makes data-driven risk scoring practical at scale. Evidence from Peru shows that mandatory e-invoicing raised reported VAT obligations, particularly among smaller firms, while also showing that digital tools need complementary measures to deliver their full effect (Bellon et al., 2022). Commentators have also noted that combining e-invoicing data with advanced fraud analytics creates new legal and practical risks for taxpayers and administrations (Merkx & Luna Calzado, 2025).

### 1.3 The problem: detectors face adaptive adversaries

Detecting valid-but-suspicious schemes requires models that look beyond single invoices, at company histories, aggregates and the network of who trades with whom (Alexopoulos et al., 2026; González-Martel et al., 2021). Such models are themselves targets. Fraudsters observe which patterns get flagged and change behaviour; classification against an adaptive adversary has been studied as a game since the early 2000s (Dalvi et al., 2004), and fraud detection is a textbook adversarial setting (Lunghi et al., 2023). A detector evaluated only on static, hand-built scenarios is likely to overstate its robustness. Tax authorities and their technology partners therefore need **adaptive testing** that searches for weaknesses the way a determined adversary would, and a disciplined way to turn what it finds into a stronger detector without simply flagging more legitimate businesses.

### 1.4 Research gap

Three lines of work come close but do not meet. Network-based VAT fraud detection (Alexopoulos et al., 2026; González-Martel et al., 2021; Mehta et al., 2022) builds static detectors and does not test them against adaptive adversaries. Adversarial attacks on tabular and fraud models (Ben-Tov et al., 2024; Cartella et al., 2021; Simonetto et al., 2024) perturb one record at a time under hand-written feasibility constraints. The closest work, FRAUD-RLA (Lunghi et al., 2026), trains a reinforcement-learning attacker against a credit-card fraud detector, but its attacker acts on individual transactions and its constraints are defined by the researchers rather than by a regulatory standard. To our knowledge, no study has (i) required adversarial examples to satisfy an official e-invoicing standard, (ii) modelled attacks that unfold across several companies and tax periods, (iii) isolated *when* sequential planning beats simpler adaptive search, or (iv) evaluated attacker-informed hardening at a fixed false-positive rate on fraud types the detector never saw. Section 2.7 sets this out in a related-work comparison.

### 1.5 Research questions and hypotheses

The project addresses three research questions and four pre-registered hypotheses (Table 1). Hypotheses and primary metrics are fixed before the main experiments are run, so results cannot be selected after the fact.

**Table 1. Research questions and hypotheses**

| Research question | Hypotheses | Answered by |
| --- | --- | --- |
| **RQ1 · Attack.** Does a sequential reinforcement-learning (RL) attacker discover more distinct defender weaknesses per query budget than random, scripted and contextual-bandit attackers, and does its advantage depend on whether the defender uses history and relationship features? | **H1.** Against the history-aware defender (D-FULL), the RL attacker finds significantly more unique weakness signatures per budget than all three baselines. **H2.** Against the memoryless defender (D-MEM), the RL attacker's advantage over the bandit is small or not significant, because single-invoice evasion does not need planning. | Experiment 2 |
| **RQ2 · Hardening.** Does retraining the defender on attacker-discovered cases improve robustness on held-out fraud families more than retraining on baseline-generated cases, at an unchanged false-positive rate? | **H3.** At the same false-positive rate, a defender hardened on RL-discovered cases achieves higher recall on held-out families than one hardened on cases from the best baseline attacker. | Experiment 3 |
| **RQ3 · Defender design.** Which defender layers and feature groups (rules, supervised ML, anomaly detection; per-invoice, history and graph features) contribute most to detection and resilience? | **H4.** Adding history and graph features increases detection of multi-entity fraud families (F3, F4, F7) without raising false positives on legitimate edge cases beyond the agreed tolerance. | Experiments 1 and 2 |

### 1.6 Contributions

Some components of this project are established and we do not claim them as new: RL attackers against fraud detectors (Lunghi et al., 2026), constrained attacks on tabular models (Ben-Tov et al., 2024; Simonetto et al., 2024), network-based VAT fraud detection (Alexopoulos et al., 2026), adversarial training (Madry et al., 2018) and synthetic financial-crime data (Altman et al., 2023). Our contributions lie in how these are combined and tested:

1. **A regulation-constrained adversarial environment.** Every attack must pass official PINT-AE validation, so the limits on the attacker come from a real e-invoicing standard rather than from constraints the researchers wrote themselves.
2. **Attacks across companies and time.** The attacker controls up to five suppliers and one buyer over several tax periods, so its decisions concern who trades with whom and when, not the perturbation of a single record. The VAT credit chain sits inside the environment.
3. **A bandit control that isolates when planning matters.** Comparing four attacker classes, including a contextual bandit, against a memoryless and a history-aware defender gives a sharp, falsifiable prediction (H1, H2) about when sequential RL is needed rather than assuming it.
4. **Hardening evaluated under realistic constraints.** Every hardened defender is recalibrated to the same false-positive rate, a proxy for fixed audit capacity, and tested on fraud families designed by a team member who never saw the defender's features.
5. **A UAE e-invoicing VAT benchmark environment.** To our knowledge, the first adversarial benchmark environment is grounded in PINT-AE 1.0.4 and Decision 13, with an explicit, layered framework for validating synthetic data (Section 3.4).

### 1.7 Scope

**In scope:** a synthetic UAE-aligned market of companies, invoices, credit notes and VAT returns; a mandatory PINT-AE pre-check; an FTA-style defender; four attackers; one committed hardening round with two further rounds and an entity-scaling study as stretch goals. **Out of scope:** simulating the service-provider exchange and FTA reporting pipeline (the five-corner model is context only), connection to any live FTA or taxpayer system, document forensics, graph neural networks, and any legal conclusion about real taxpayers. Model outputs are investigation indicators, never findings of fraud.

### 1.8 Structure of this proposal

Section 2 surveys the literature and identifies the gap. Section 3 describes the data: the seven fraud scenarios and six legitimate edge cases, how the synthetic market is built, and why it is valid for this research. Section 4 formulates the problem and sets out the defender, attackers, experiments, metrics, timeline, risks and ethics. References follow in APA 7 format.

## 2. Literature Survey

The project draws on five bodies of work: the economics of VAT fraud and e-invoicing, data-driven VAT fraud detection, adversarial machine learning, adaptive attackers built with reinforcement learning and bandits, and synthetic financial-crime data. We review each in roughly chronological order and close with a synthesis of the gap.

### 2.1 VAT fraud and e-invoicing

The main forms of VAT fraud and evasion include the missing-trader and carousel schemes, in which a supplier charges VAT and vanishes before paying it, and proposed remedies include reverse charging and real-time reporting (Keen & Smith, 2006). Their typology still frames the field and informs our fraud families F1–F7 (Section 3.2). Two decades later the problem persists at scale: the EU VAT compliance gap is estimated at €128 billion for 2023 (European Commission, 2025). Governments have responded by digitising invoicing. Evidence from the staggered rollout of mandatory e-invoicing in Peru shows that it raised reported VAT obligations, especially among small firms and low-compliance sectors, although existing VAT credits blunted the gain in revenue (Bellon et al., 2022). Further risks arise when tax administrations pair e-invoicing and digital reporting data with advanced fraud-detection analytics (Merkx & Luna Calzado, 2025). The UAE's own framework (Ministry of Finance, 2025; OpenPeppol, 2026) and Decision 13 (Federal Tax Authority, 2026) supply the regulatory ground truth for our environment.

### 2.2 Data-driven VAT fraud detection

A consistent finding is that relationships between businesses carry signal that individual records do not. A transaction network built from the matched declarations of buyers and sellers in a Spanish region, with errors defined from mismatches between what a firm and its counterparties declared, has been used with random forests to show that network position helps predict misreporting (González-Martel et al., 2021). This mismatch idea is the basis of our output–input cross-match feature and of fraud family F4. The VAT network of Bulgaria has been analysed with supervised and unsupervised methods built on a covariate-informed graph Laplacian; an earlier version of that study reports detecting around half of the VAT fraud and outperforming methods that ignore the network (Alexopoulos et al., 2026). The same study cautions that audit selection bias and audit quality make supervised labels from real audits unreliable, which supports our use of synthetic data with exact labels. Graph representation learning applied to goods and services tax data from the Telangana tax department in India has uncovered communities of circular traders (Mehta et al., 2022), a real-world precedent for our held-out family F7. Consumption-tax fraud has also been modelled as an evolutionary game on a network whose structure starts from the long-tailed degree distribution of a real VAT declaration network (Chica et al., 2021), which we use as a realism target for our synthetic market (check V2). None of these studies tests its detector against an adaptive adversary.

### 2.3 Adversarial machine learning

Classification was first framed as a game against an adversary who modifies inputs to evade a spam filter (Dalvi et al., 2004). Attacks can be organised by the attacker's goals, knowledge and capabilities (Huang et al., 2011), the taxonomy we use for our threat model (Section 4.3). A review of adversarial machine learning (Biggio & Roli, 2018) traces the field's first decade and its shift from security applications to deep learning. In generative adversarial networks, a generator and a discriminator improve by competing (Goodfellow et al., 2014); our framework borrows this alternating structure but not its mechanics, because our defender is a non-differentiable black box and our attacker learns only from reward. Adversarial training has been formalised as robust optimisation (Madry et al., 2018), the principle behind our hardening phase.

### 2.4 Attacks on tabular and fraud-detection models

Tabular data poses problems that images do not: features are discrete, interdependent and constrained by business logic. Image-domain attacks have been adapted to imbalanced fraud data, showing that black-box attacks can evade real fraud detectors (Cartella et al., 2021). CaFA mines integrity constraints from data so that adversarial records stay feasible (Ben-Tov et al., 2024), and TabularBench benchmarks adversarial robustness for tabular deep learning across finance, healthcare and security use cases (Simonetto et al., 2024). In fraud specifically, adversarial learning in real-world fraud detection remains under-studied (Lunghi et al., 2023), and FRAUD-RLA is an RL attack in which a PPO agent learns to evade a credit-card fraud detector with limited knowledge of the system (Lunghi et al., 2026). These works establish that constrained and RL-based attacks on fraud models are feasible. They differ from ours in that constraints are researcher-defined and attacks act on single records rather than on multi-entity schemes over time.

### 2.5 Adaptive attackers: reinforcement learning and bandits

Using a learning agent to generate test inputs has precedent in software security: fuzzing has been framed as an RL problem in which an agent learns which input mutations trigger new behaviour in a parser (Böttinger et al., 2018). Our attacker plays the same role as a fraud detector. We use proximal policy optimisation (PPO; Schulman et al., 2017) or a value-based alternative as the sequential learner, implemented with Stable-Baselines3 (Raffin et al., 2021). As a control we use a contextual bandit such as LinUCB (Li et al., 2010), which adapts to feedback but treats each decision independently. If the bandit performs as well as RL, the defender's weaknesses can be exploited one step at a time and planning is not needed, which is itself a useful finding.

### 2.6 Synthetic data for financial-crime research

Because real fraud data is confidential and its labels are incomplete, synthetic data is standard in this field. PaySim simulates mobile-money transactions calibrated on logs from a real service (Lopez-Rojas et al., 2016). AMLworld generates labelled bank transactions from a multi-agent virtual world in which laundering is injected into ordinary economic activity (Altman et al., 2023). SynthAML is generated from real data of a Danish bank and its authors report that model performance on it transfers to the real world (Jensen et al., 2023). SAML-D organises suspicious and normal behaviour into a catalogue of typologies (Oztas et al., 2023). For realism checks, Benford's law on the leading digits of naturally occurring amounts is a standard forensic-accounting test (Nigrini, 2012). None of these datasets contains invoices or VAT returns, so we borrow their methods rather than their records (Section 3.4).

### 2.7 Synthesis and gap

Table 2 compares the closest studies with this project on six properties. The "No" entries in every row except ours mark the gap this project fills.

**Table 2. Related work compared with this project**

| Study | Domain | Adaptive attacker | Constraints from regulation | Multi-entity, multi-period | Bandit vs RL control | Hardening at fixed FPR, held-out types |
| --- | --- | --- | --- | --- | --- | --- |
| Bulgarian VAT network study (Alexopoulos et al., 2026) | VAT network | No | – | Network, static | No | No |
| Spanish VAT network study (González-Martel et al., 2021) | VAT declarations | No | – | Network, static | No | No |
| Indian GST graph study (Mehta et al., 2022) | GST circular trading | No | – | Network, static | No | No |
| Fraud-data attacks (Cartella et al., 2021) | Card / fraud tabular | Gradient and search | No | No | No | No |
| CaFA (Ben-Tov et al., 2024) | Tabular | Optimisation | Mined from data | No | No | No |
| TabularBench (Simonetto et al., 2024) | Tabular, incl. finance | Gradient and search | Domain constraints | No | No | Adversarial training; not at fixed FPR |
| FRAUD-RLA (Lunghi et al., 2026) | Credit-card fraud | RL (PPO) | Researcher-defined | No | No | No |
| **This project** | **UAE e-invoicing VAT** | **Random, scripted, bandit, RL** | **Official PINT-AE rules** | **Yes (5 + 1 entities, several periods)** | **Yes** | **Yes** |

**Gap statement.** Prior VAT studies build detectors but never attack them; prior adversarial studies attack single records under researcher-defined constraints and do not separate the value of planning from adaptation. No study we found tests VAT fraud detection with attacks that must remain valid under an official e-invoicing standard, unfold across companies and tax periods, and feed a hardening step evaluated at constant audit capacity on fraud types the detector never saw.

## 3. Data

### 3.1 Why the data must be synthetic

No public dataset combines UAE e-invoices, VAT returns and labelled valid-but-suspicious schemes. Real taxpayer data is confidential, and even where tax authorities share it with researchers, labels come from audits that are selected non-randomly and are incomplete, which is a serious problem for supervised methods (Alexopoulos et al., 2026). Synthetic data solves both problems: it can be shared, and every record carries an exact label because we know how it was constructed. The same argument underpins the main open datasets in anti-money-laundering research (Altman et al., 2023; Jensen et al., 2023). The cost is the gap between synthetic and real data, which Section 3.4 addresses directly.

We therefore build our own **synthetic UAE-aligned market**. We do not adopt any single external dataset; instead, each kind of realism is anchored to a specific, citable source. The market contains ordinary trade, legitimate-but-unusual behaviour and seven labelled fraud families. During experiments the attackers add further suspicious activity, which the environment labels from its construction.

### 3.2 Fraud scenario catalogue: seven families and six legitimate edge cases

**The common mechanism.** Every family exploits the VAT credit chain (Section 1.1): the buyer reclaims input VAT and the state relies on the supplier paying the matching output VAT. Each scheme breaks the chain somewhere while every invoice remains technically valid, which is why PINT-AE validation alone cannot catch any of them. Families are drawn from the VAT fraud literature (González-Martel et al., 2021; Keen & Smith, 2006; Mehta et al., 2022), from the rationale of Decision 13 and from published UAE cases, and are described at typology level only (Section 4.13). Table 3 explains how each one works, why validation lets it through, and how our defender is designed to detect it.

**Table 3. The seven fraud families**

| Family | How it happens | Why PINT-AE validation passes it | How the defender detects it | Role |
| --- | --- | --- | --- | --- |
| **F1** Fictitious purchases from a new supplier | A buyer records purchase invoices from a newly registered or shell supplier for goods never delivered, and reclaims the VAT. | Each invoice is perfectly formed and carries a valid tax registration number. | Supplier age; buyer's input VAT jumping against its own history; supplier industry vs goods mismatch; output–input cross-match gap. | Train; scripted |
| **F2** Threshold structuring | A large fictitious supply is split into many invoices just below the AED 10,000 level at which Decision 13 verification may be waived. | Every invoice is valid on its own; the pattern exists only across invoices. | Share of a supplier's invoices just under the threshold; invoice velocity between the same pair; totals per period. | Train; scripted |
| **F3** Spreading across related suppliers | Volume is spread over several shell suppliers that share an address, contact or bank account, so each looks small. | Checks are per invoice; even each supplier's own history looks normal. | Graph features: shared-attribute clusters, a buyer gaining several new suppliers, suppliers selling only to one buyer. | Train; scripted |
| **F4** Missing-trader under-declaration | The supplier charges VAT and the buyer reclaims it, but the supplier files a nil or low return and disappears. | Nothing is wrong with the invoice; the fraud is in the supplier's VAT return. | Supplier's declared output VAT matched against the input VAT its buyers claim. Only a tax-authority view sees both sides. | Train; scripted |
| **F5** Credit-note manipulation after filing | An invoice supports an input-VAT claim; it is later cancelled or reduced by credit note, but the buyer never corrects the claim. | A credit note referencing an earlier invoice is a legitimate document type. | Credit notes issued after the related return was filed; supplier vs buyer adjustment mismatch; anomaly score. | **Held out** |
| **F6** Rapid supplier onboarding and churn | Suppliers are registered, used heavily for one or two periods, then go dormant and are replaced ("hit and run"). | Each supplier is properly registered and each invoice is valid. | Supplier lifecycle (short active life, abrupt start and stop); how fast a buyer's supplier base turns over. | Train; scripted |
| **F7** Circular invoice chains | Invoices go round a loop of companies (A → B → C → A), creating VAT credits and turnover with no economic purpose. | Every invoice in the loop is valid. | Short-cycle detection in the trading network; anomaly score. | **Held out** |

**Legitimate edge cases.** A detector trained only on fraud and plain normal trade learns to flag anything unusual. To make it learn *suspicious* rather than merely *unusual*, the market includes six legitimate behaviours that resemble fraud signals (Table 4). They appear in every data split, and the false-positive rate on them is a reported metric.

**Table 4. Legitimate edge cases**

| Case | Legitimate behaviour | Prevents the defender from learning that… |
| --- | --- | --- |
| L1 | Seasonal spike in purchases | an input-VAT spike means fraud |
| L2 | Genuine new supplier with a large first order | a new supplier means fraud (counterpart of F1) |
| L3 | Annual bulk purchase | an unusually large invoice means fraud |
| L4 | Legitimate corrections and credit notes | a credit note means fraud (counterpart of F5) |
| L5 | Timing differences between buyer and supplier periods | every cross-match gap means fraud (counterpart of F4) |
| L6 | Group companies sharing an address | a shared attribute means fraud (counterpart of F3) |

**How the system helps, stated honestly.** The system does not stop fraud in the field. It (1) builds an FTA-style detector that looks beyond single invoices, (2) attacks that detector with adaptive attackers to find where it fails, and (3) retrains it on what the attackers found. A detector trained on F1–F7 can still miss **variants** of them: F3 spread over more companies, F2 paced across several quarters, or combinations of families. The attackers search for exactly these variants, and may rediscover F5- or F7-like strategies they were never shown; the hardening round then closes the gaps. The outputs are a map of which scheme variants pass which detection layer, a stronger recalibrated detector, and evidence on what data an authority needs. For example, catching F4 requires seeing both the buyer's and the supplier's returns.

### 3.3 The synthetic market and data structure

**Generator.** A custom Python generator creates a background market of about 300 synthetic companies across emirates, industries and size bands, trading over six to eight quarterly periods, so that history and graph features have a past to draw on. Normal trade, the legitimate edge cases L1–L6 and the labelled families F1–F7 are generated with recorded seeds. Every invoice and credit note is rendered as PINT-AE XML and must pass the official validator; generator failures are logged and fixed. All identifiers use a clearly synthetic SYN-namespace, with no real-looking tax numbers, names, addresses or bank details.

**Scale.** A pilot of about 5,000 invoices verifies the pipeline and is reported at the interim stage. If it passes all checks, the research dataset grows to about 50,000 invoices. The proportions of fraud families are design choices, not estimates of real prevalence, so we run a class-imbalance sensitivity analysis.

**Structure.** Data is held in relational tables (Table 5). Labels are never collapsed into a single "fraud" flag: each record carries separate labels for technical validity, VAT consistency, risk (normal, suspicious, unknown), scenario family, which generator or attacker produced it, and the source of its ground truth. A technical error is not fraud, and a discrepancy is not proof of misconduct.

**Table 5. Main tables in the synthetic dataset**

| Table | Contents |
| --- | --- |
| companies, company attributes | Synthetic identity, emirate, industry, size band, registration date; shared attribute tokens (address, contact, bank) that create links between companies |
| invoices, invoice lines, VAT breakdowns | Supplier, buyer, dates, tax period, amounts, tax categories and rates; path and checksum of the PINT-AE XML |
| credit notes | Original invoice, issue date, adjustment amount, reason |
| VAT returns | Per company and period: output tax, recoverable input tax, adjustments, net position, filing date |
| pre-check results | Fast and official validator outcomes and failed rules |
| scenarios, episodes | Family, split, seed and lineage; each attacker episode's action trace, rewards and outcome |
| defender versions, model results | Frozen model versions with thresholds and lineage; each score, flag, triggering layer and ground truth |

**Splits and leakage control.** Data is split by company (no company appears in both training and test), with the final periods held back in time, two complete fraud families held out (Section 3.5), and a final test set that is untouched until the last evaluation and never used by any attacker. Generator version, seed and lineage are recorded for every record.

### 3.4 Why the synthetic data is valid for this research

Because no real UAE invoice data can be used, the value of this study rests on whether the synthetic data is grounded in reality and supported by prior research. We make that case in four parts: realism is built in layers, each tied to a named source; external datasets contribute methods rather than rows; we state plainly how close each layer is to the real world; and five checks test the data before any results are trusted.

**Layers of realism.** Table 6 shows what must be realistic, where it comes from, and how close it is to the real world.

**Table 6. Layers of realism in the synthetic market**

| What must be realistic | Source | Role in our dataset | How close to real |
| --- | --- | --- | --- |
| **Invoice format** | Official PINT-AE 1.0.4 artefacts: schema, Schematron rules, code lists, example invoices (OpenPeppol, 2026) | Every invoice passes the same validation that real e-invoicing providers run | **Identical** to the current release |
| **Tax logic** | UAE VAT law, FTA rules and Decision 13, encoded through a rule register with sources and tests | Rates, tax categories, return mechanics, verification threshold | **Exact** for encoded rules; special regimes (e.g. designated zones) excluded |
| **Market shape** | Public UAE aggregates and known statistical regularities of business data (Benford's law; heavy-tailed firm sizes and trading networks; Chica et al., 2021) | Company sizes and sectors, invoice amounts, seasonality, who trades with whom | **Approximate, and tested** (check V2) |
| **Fraud behaviour** | VAT fraud literature, UAE case reports, the rationale of Decision 13 | The seven fraud families and six legitimate edge cases (Section 3.2) | **Faithful in pattern**; parameters within each scheme are assumptions |

**What each external dataset contributes.** None of the public financial-crime datasets contains invoices or VAT returns, so no rows are copied from any of them. Each contributes a specific method or validation idea (Table 7).

**Table 7. Role of each external dataset or generator**

| Dataset | What it is | What we borrow | Layer it supports |
| --- | --- | --- | --- |
| **AMLworld** (Altman et al., 2023) | Multi-agent virtual world generating labelled synthetic bank transactions | The architecture: an ordinary background market with labelled behaviour injected on top, and testing patterns not yet seen in real data | Generator design; fraud behaviour; held-out families |
| **SynthAML** (Jensen et al., 2023) | Synthetic alerts and transactions generated from a Danish bank's real data | The case for synthetic data in financial-crime research, and its validation idea of comparing synthetic and real behaviour | Validity framework (V2, V4) |
| **SAML-D** (Oztas et al., 2023) | Synthetic AML transactions with 28 typologies | Organising a catalogue of typologies, with suspicious and normal-but-unusual cases labelled separately | Scenario catalogue (Tables 3 and 4) |
| **PaySim** (Lopez-Rojas et al., 2016) | Mobile-money simulator calibrated on a real service; fraud is very rare | A realistic sense of class imbalance: precision-recall metrics instead of accuracy, and imbalance sensitivity analysis | Evaluation design |
| **UAE e-invoicing generator** (public GitHub repository) | About 5,000 synthetic documents on MoF mandatory fields; technical errors only; no licence | Cross-check that our invoices cover the mandatory fields; code is not reused | Invoice format |

**How close to the real world.** We state the answer layer by layer. **Exact:** invoice format and the tax rules we encode. **Approximate but tested:** amount distributions, company sizes, trading-network shape and seasonality. **Plausible and expert-checked:** the fraud scenarios. **Not claimed:** real fraud prevalence, the full creativity of real fraudsters, and real-world noise such as accounting-software errors.

**Validation checks.** Five checks run before results are trusted (Table 8).

**Table 8. Data validation checks**

| Check | What is tested | Pass criterion (provisional) | When |
| --- | --- | --- | --- |
| **V1** Format and rules | Official PINT-AE validation of every generated invoice; VAT engine unit tests against the rule register | 100% official-validator pass; all unit tests pass | Pilot |
| **V2** Statistical realism | Leading digits of amounts follow Benford's law (Nigrini, 2012); heavy-tailed company sizes and network degrees; seasonality against public figures | Within agreed tolerance; heavy tails present; documented comparison | Pilot and full scale |
| **V3** Difficulty | The defender must not be near-perfect, and legitimate edge cases must produce realistic false positives | PR-AUC well below 1.0; non-zero false positives on L1–L6 | Experiment 1 |
| **V4** Expert review | A UAE VAT practitioner rates a blind mix of legitimate and suspicious scenarios for plausibility | Majority rated plausible; implausible cases revised | Before Experiment 2 |
| **V5** Robustness of conclusions | Vary generator settings (amount distributions, family proportions, noise) and check that comparative findings hold | Rankings (RL vs baselines; hardened vs original) stable across settings | Experiments 2–3 |

**Why our conclusions survive the synthetic-to-real gap.** Our research claims are **comparative**: RL against other attackers, the hardened detector against the original, one feature group against another. A comparison that holds across many generator settings (V5) is far more robust to the synthetic-to-real gap than any absolute detection rate, which we do not claim.

### 3.5 Protecting the held-out families

Two families, F5 and F7, are never used to train the defender or the scripted attacker. They act as a surprise test of whether the defender, and later the hardened defender, has learned something general about fraud. Three safeguards keep that test honest:

- **Blind design.** Nandana Santhosh, who does not build the defender, writes the F5 and F7 generator specifications without seeing the defender's feature list. The defender team sees only the one-line typology descriptions in Table 3.
- **Feature-overlap control.** Two graph and history features resemble the held-out families: credit notes issued after filing (F5) and short-cycle participation (F7). Removing them would make the defender unrealistically weak, so we keep them and evaluate D-FULL on F5 and F7 **with and without** these two features. The difference shows how much detection comes from tailored features rather than genuine generalisation.
- **Rotation check.** In Experiment 1 we repeat the hold-out for every family in turn (train on six, test on the seventh) to show whether F5 and F7 are unusually easy or hard tests compared with the others.

This protocol is our planned approach and may be refined at the interim report.

### 3.6 Data ethics

All data is synthetic and generated locally. No real tax registration numbers, Emirates IDs, names, addresses, bank details or personal data are used, and there is no connection to live FTA, service-provider or taxpayer systems. Any future work with real data would require formal approval, a data-sharing agreement, privacy review and anonymisation.

## 4. Formulation

### 4.1 System overview

Figure 1 shows the framework. Official references feed a rule register, which constrains a synthetic market generator. Inside a Gymnasium environment, an attacker issues typed actions; each action is rendered as PINT-AE XML and checked by a mandatory pre-check. Invalid invoices are logged and penalised and never reach the defender; valid ones are scored by a frozen, FTA-style defender, whose decisions return to the attacker as feedback and reward. An evaluation engine, which alone sees the ground-truth labels, records what the attacker achieved. In Phase 2 the cases the attackers found are used to retrain a copy of the defender, which is recalibrated, frozen and attacked again. The structure borrows the alternating competition of a generative adversarial network (Goodfellow et al., 2014), but it is not a GAN: the defender is a non-differentiable black box, so the attacker learns only from reward, and the two sides are trained in alternating phases rather than simultaneously.

![Figure 1. Architecture of the attacker–defender framework](figures/figure1_architecture.png)

**Figure 1.** Architecture of the attacker–defender framework. P, H and G are the per-invoice, history and graph feature groups; D-MEM and D-FULL are the memoryless and history-aware defender variants.

### 4.2 The defender

The defender takes the viewpoint of the tax authority, the only party that sees invoice data from both sides of every transaction together with VAT returns. It has four layers:

- **L0 Pre-check:** PINT-AE validity. This is a constraint, not a scoring layer.
- **L1 VAT rules:** deterministic checks on rates, categories, line and total reconciliation, period reconciliation, and the supplier–buyer output–input cross-match.
- **L2 Supervised ML:** logistic regression as a baseline and XGBoost (Chen & Guestrin, 2016) as the main model, producing a suspicion score.
- **L3 Anomaly detection:** Isolation Forest (Liu et al., 2008), with Local Outlier Factor as a comparator.

Three feature groups feed L2 and L3. **P, per-invoice:** amount, VAT, rate and category, goods category, number of lines, round-number and near-threshold indicators, timing within the period, credit-note flag. **H, history and aggregates:** supplier age, rolling invoice counts and values, number of customers, the buyer's input VAT against its own trailing average, share of input VAT from young suppliers, share of near-threshold invoices, credit notes after filing, industry–goods mismatch. **G, graph** (computed with NetworkX): new suppliers per buyer, supplier exclusivity, size of shared-attribute clusters, registration-date clustering, short-cycle participation and the output–input cross-match gap on each supplier–buyer edge.

Two variants are compared throughout. **D-MEM** uses only per-invoice features and rules, so it scores every invoice in isolation. **D-FULL** uses all three feature groups and all rules. The same invoice can pass D-MEM and be flagged by D-FULL purely because of what happened before it; this dependence on history is what makes the attacker's problem sequential.

**Decision rule and calibration.** A company-period is flagged if any L1 rule fires, or the L2 score exceeds threshold τ₂, or the L3 score exceeds τ₃. Thresholds are set on clean validation data so that the false-positive rate is fixed (provisionally 1% of company-periods), a stand-in for limited audit capacity. Every hardened defender is recalibrated to the **same** rate, so robustness gains cannot come from simply flagging more businesses. Scoring happens when an invoice is issued and at each period close, when returns are filed and cross-matches can be computed. Before any attack, each defender is frozen and versioned with its thresholds, feature pipeline and training-data checksum.

### 4.3 Threat model

Following an established taxonomy of attacks (Huang et al., 2011):

- **Knowledge:** public specifications (PINT-AE) and general VAT rules only; no access to the defender's model, features, training data or thresholds.
- **Feedback:** by default, hard-label black box: the attacker learns only whether it was flagged at each checkpoint, which is what an outside actor could realistically observe. An ablation gives the bandit and RL attackers the defender's suspicion score instead, representing leaked scores or an insider red team.
- **Capabilities:** controls at most five suppliers and one buyer; cannot alter background companies, the defender or labels.
- **Goal:** maximise net illicit VAT obtained without being flagged.

Immediate feedback favours the attacker, since in reality audits and denied refunds arrive months later. We state this as a limitation; it makes our robustness estimates conservative.

### 4.4 The attacker's problem as a Markov decision process

We formulate the attack as a finite-horizon Markov decision process (S, A, P, R, γ, H). The state s(t) is the full synthetic market: all companies, invoices, returns and the trading graph. The attacker sees only an observation o(t) = φ(s(t)) covering its own entities (counts, cumulative amounts, VAT positions), the current period, its remaining budget and the permitted feedback; it never sees ground-truth labels. The action space is typed and discrete, with amounts and timing in bins:

1. activate a controlled company with an attribute profile (industry, emirate, shared or distinct attribute tokens);
2. issue an invoice (supplier, buyer, amount bin, goods category, timing bin);
3. issue a credit note against an earlier invoice (amount bin, timing relative to filing);
4. file a period return for a controlled company (declared output VAT: full, partial or nil);
5. advance time; or end the episode.

The transition P renders the action as PINT-AE XML, runs the pre-check, updates the market and runs the defender at checkpoints. An episode spans a fixed horizon of H tax periods (provisionally two quarters) embedded in several periods of normal history. The reward at step t is:

$$r(t) = \Delta V(t) - \lambda_1 \cdot D(t) - \lambda_2 \cdot I(t) - \lambda_3$$

where ΔV(t) is the change in **net illicit VAT undetected**, defined as input VAT claimed on fictitious supplies minus output VAT actually declared by the controlled suppliers; D(t) counts detection events; I(t) counts invalid invoices; and λ₃ is a small cost per step; λ₁ and λ₂ weight the two penalties. Rewarding the *net* gain stops trivial "evasions" in which controlled suppliers declare and pay all their output VAT, which is honest trade rather than fraud. Summing over the horizon t = 0 … H, the attacker seeks a policy π that solves:

$$\max_{\pi} \; \mathbb{E}\left[\sum_t \gamma^t r(t)\right] \quad \text{subject to } Q(\pi) \le B, \;\; \text{controlled entities} \le 5 + 1$$

where Q(π) is the number of defender queries used, counting both training and evaluation, and B is the same for every attacker (provisionally 5,000). A **contextual bandit** solves a simpler problem: it picks one action given the current context and receives an immediate reward, treating each round as independent of earlier ones. Against D-MEM the two problems are nearly equivalent; against D-FULL, earlier actions change the history and graph features that later invoices are scored on, so planning should matter. This difference is what H1 and H2 test. Reward weights receive a sensitivity analysis, and samples of successful episodes are reviewed manually to catch reward hacking.

**Weakness signatures.** Each successful undetected episode is summarised as a discrete descriptor: number of entities used, amount distribution, near-threshold share, timing pattern, use of credit notes, return-filing pattern and the defender layers that failed to flag it. Distinct descriptors are counted as distinct weaknesses, the primary outcome of RQ1.

### 4.5 The four attackers

**Table 9. Attackers compared under equal query budgets**

| Attacker | How it chooses actions | Role in the study |
| --- | --- | --- |
| **A-RAND** | Uniformly random valid actions | Lower bound |
| **A-SCRIPT** | Hand-written templates implementing the training families (F1–F4, F6) | What a domain expert would test |
| **A-BANDIT** | Contextual bandit (LinUCB or Thompson sampling; Li et al., 2010) choosing an action or template from context, without planning | Tests whether adaptation without planning is enough |
| **A-RL** | Sequential RL policy (PPO or DQN via Stable-Baselines3; Raffin et al., 2021; Schulman et al., 2017), chosen after the environment is designed | Method under test |

### 4.6 Phase 1 and Phase 2

**Phase 1, red-teaming.** Each defender is frozen and only the attackers learn. Every attacker is run against both D-MEM and D-FULL (Experiment 2).

**Phase 2, hardening.** One round is committed; two more are a stretch goal. The **champion** (A-RL) and a **control** (the best baseline from Experiment 2) attack the frozen D-FULL. Successful undetected cases from each source are de-duplicated by weakness signature, and an equal number from each is used to retrain a separate copy of the defender. Each copy keeps the same features and tuning budget, is recalibrated to the same false-positive rate, and is frozen. Each is then evaluated on clean data (false positives and precision), on the held-out families (recall), and on the original families (to check for forgetting), and attacked again by both the previous policies and freshly trained attackers. Once, we also add the feature group implicated by the most frequent weakness signature and report this feature hardening separately from data hardening.

### 4.7 Experiments

**Table 10. Experimental plan**

| Stage | Purpose | Design | Runs |
| --- | --- | --- | --- |
| **Setup verification** | Show the pipeline is correct | Fast validator agrees with official PINT-AE artefacts; generator pass rate (V1); VAT rule tests; realism checks (V2); label audit | No attacker runs |
| **Experiment 1** (RQ3) | Build, compare and freeze defenders | Logistic regression vs XGBoost; Isolation Forest vs LOF; rules-only, ML-only, anomaly-only and hybrid; feature sets P, P+H, P+H+G; per-family and held-out recall; leave-one-family-out rotation; D-FULL with and without the two overlapping features; difficulty check (V3) | Model training only |
| **Experiment 2** (RQ1, RQ3) | Compare attackers | 4 attackers × 2 defenders, equal budgets, 10 seeds per cell; feedback ablation: bandit and RL against D-FULL with score feedback, 5 seeds each | 80 + 10 (25 RL) |
| **Experiment 3** (RQ2) | Harden and test generalisation | Round 1: 2 hardened copies × 2 attackers × 10 seeds; generator-sensitivity analysis (V5) | 40 (20 RL) |
| Stretch | Trend and scale | Hardening rounds 2–3 (20 runs each); entity-scaling study with 1, 3, 5 and 10 controlled suppliers (80 runs) | Decided at the 15 Dec presentation |

### 4.8 Metrics and statistical analysis

- **Defender:** precision, recall, F1, PR-AUC, recall at the fixed false-positive rate, false-positive rate on clean data and on L1–L6, per-family recall, and which layer triggered each flag. Accuracy is never reported alone, because fraud is rare.
- **Attack:** unique weakness signatures per budget (primary), attack success rate, queries to first successful evasion, net illicit VAT undetected per budget, invalid-action rate and coverage of the signature space.
- **Hardening:** change in held-out recall at the same false-positive rate, change in clean false-positive rate and precision, forgetting on the original families, and attack success after hardening.
- **Statistics:** at least 10 seeds per main cell; means with bootstrap 95% confidence intervals; pairwise comparisons by Mann–Whitney U tests with Holm correction, with effect sizes reported. Hypotheses and primary metrics are registered before Experiment 2.

### 4.9 Expected outcomes and how we will interpret them

Every combination of results is informative (Table 11). Beyond answering the research questions, the project will deliver a reproducible benchmark environment, a map of which fraud variants pass which defender layer, a hardened and recalibrated defender, and evidence on what data a tax authority needs to see.

**Table 11. Interpreting the main outcomes**

| If we observe… | It means… |
| --- | --- |
| RL beats the bandit against D-FULL only | Sequential attackers are needed exactly when defenders use history: the strongest support for H1 and H2 |
| RL roughly equals the bandit against both defenders | The weaknesses can be exploited one step at a time, a finding about the defender; cheaper bandit red-teaming may suffice. Reported as a negative result |
| RL does worse than the random or scripted attacker | Most likely an implementation or reward-design fault; debugged with learning curves and hand-made scenarios before anything is reported |
| RL-sourced hardening beats baseline-sourced hardening on held-out families at the same FPR | Adaptive attackers produce better training data, supporting H3 |

### 4.10 Technology stack

**Table 12. Tools**

| Layer | Tools |
| --- | --- |
| Language, data | Python 3.11; pandas, NumPy; SQLite or Parquet; Pydantic or Pandera data contracts |
| Invoices and validation | Faker and custom generators; lxml for XML and schema; saxonche for Schematron (XSLT 2.0); pure-Python VAT rules with pytest |
| Defender | scikit-learn, XGBoost, Isolation Forest, LOF; NetworkX graph features (no graph neural networks); SHAP for selected explanations |
| Attackers | Gymnasium environment with action masking; Stable-Baselines3 (PPO, DQN, MaskablePPO); custom LinUCB or Thompson sampling |
| Reproducibility | Git and GitHub; MLflow or structured JSON run logs; pinned environment, artefact checksums, seeds and run manifests |
| Compute | Team laptops and Google Colab first; university GPUs only if needed. The bottleneck is environment speed, not GPU |

### 4.11 Timeline

**Table 13. Plan of execution**

| Window | Milestone | Key outputs |
| --- | --- | --- |
| 1 Dec | Proposal submitted | This document |
| 2–8 Dec | Design freeze, pilot and environment | Environment, feature and scenario specifications; PINT-AE 1.0.4 artefacts pinned; pilot market (~5,000 invoices) with V1 and V2; rule register and VAT rules layer; D-MEM and D-FULL v0; random and scripted attackers running end to end; V4 expert review arranged |
| 9 Dec | Interim submission | Pilot statistics and validity checks, baseline defender metrics, environment design, random-attacker demonstration; hypotheses and primary metrics registered |
| 9–12 Dec | Scale, Experiments 1 and 2 | Research dataset (~50,000 invoices); Experiment 1 final with rotation check; V4 expert review completed; defenders frozen; bandit and RL attackers; Experiment 2 (90 runs) |
| 12–14 Dec | Experiment 3 and presentation preparation | Hardening round 1 (40 runs); headline results and figures; slide deck and rehearsal |
| 15–16 Dec | Presentation | Presentation delivered 15 Dec; slide deck submitted 16 Dec; go/no-go on stretch studies |
| 17 Dec–4 Jan | Final evaluation and stretch | Final untouched test set; V5 sensitivity analysis; hardening rounds 2–3 or entity scaling if approved; final figures |
| 5–11 Jan | Final report | Paper-standard final report and reproducibility package; submitted 11 Jan |

### 4.12 Risks and mitigations

**Table 14. Main risks**

| Risk | Mitigation |
| --- | --- |
| The attacker only rediscovers the scenarios we planted | Field-level typed actions rather than scenario templates; blind-designed held-out families; manual review of weakness signatures; sensitivity to generator settings |
| Synthetic data too easy (defender near-perfect) | Legitimate edge cases, realistic noise and calibration to public aggregates; difficulty check V3 |
| Reviewers question synthetic-to-real transfer | Layered realism, checks V1–V5, comparative claims only, expert review |
| RL unstable or slow | Bandit as fallback; fast in-loop validator with official validation offline; action masking; early run-time measurement; parallel runs on Colab |
| Reward hacking | Net-illicit-VAT reward; penalties for invalid actions; manual review of successful episodes; reward sensitivity analysis |
| Apparent gains from looser thresholds | Every defender recalibrated to the same false-positive rate |
| Label leakage | Labels hidden from attackers; company, time and family splits; untouched final test set |
| Regulatory misreading or specification change | Rule register with sources; Decision 13 text read before encoding; PINT-AE version pinned with checksums and re-checked before the final report |
| Timeline slip over the holidays | Early design freeze; core experiments finished before the 15 Dec presentation; stretch go/no-go at the presentation; stretch work clearly separated from the committed core |

### 4.13 Ethics and responsible research

- **Dual use.** The attacker learns to build valid but evasive schemes. We will publish weakness categories, aggregate metrics and defensive lessons, not trained attacker policies, step-by-step evasion sequences or threshold-specific recipes. Fraud families are described at typology level only. Whether to release the environment and defender code will be decided with faculty.
- **Responsible disclosure.** Any potentially genuine validation gap identified in official PINT-AE artefacts will be documented and reported through the appropriate official channel to the relevant UAE authority before public disclosure.
- **Data privacy and security:** No real taxpayer or personally identifiable financial data will be used. Synthetic data and research outputs will be stored securely with access restricted to the project team.
- **Research containment:** All adversarial experiments will be conducted exclusively within a controlled synthetic environment. No real companies, taxpayers, live e-invoicing systems, APIs or production infrastructure will be targeted.
- **No real-world accusations.** Model predictions will be treated solely as risk indicators within the simulation and will not constitute findings of fraud or criminal conduct.
- **Limitations**: The synthetic dataset, simulated attacker feedback and simplified tax environment may not fully reflect real-world fraud behaviour or operational systems. These limitations will be explicitly acknowledged in the final report.

## References

Alexopoulos, A., Dellaportas, P., Gyoshev, S., Kotsogiannis, C., Olhede, S. C., & Pavkov, T. (2026). A network approach to detect value added tax fraud. *Journal of the Royal Statistical Society Series A: Statistics in Society, 189*(4), 2319–2345. https://doi.org/10.1093/jrsssa/qnaf205

Altman, E., Blanuša, J., von Niederhäusern, L., Egressy, B., Anghel, A., & Atasu, K. (2023). Realistic synthetic financial transactions for anti-money laundering models. In *Advances in Neural Information Processing Systems 36: Datasets and Benchmarks Track*. https://doi.org/10.48550/arXiv.2306.16424

Bellon, M., Dabla-Norris, E., Khalid, S., & Lima, F. (2022). Digitalization to improve tax compliance: Evidence from VAT e-invoicing in Peru. *Journal of Public Economics, 210*, Article 104661. https://doi.org/10.1016/j.jpubeco.2022.104661

Ben-Tov, M., Deutch, D., Frost, N., & Sharif, M. (2024). CaFA: Cost-aware, feasible attacks with database constraints against neural tabular classifiers. In *2024 IEEE Symposium on Security and Privacy (SP)*. IEEE. https://doi.org/10.1109/SP54263.2024.00218

Biggio, B., & Roli, F. (2018). Wild patterns: Ten years after the rise of adversarial machine learning. *Pattern Recognition, 84*, 317–331. https://doi.org/10.1016/j.patcog.2018.07.023

Böttinger, K., Godefroid, P., & Singh, R. (2018). Deep reinforcement fuzzing. In *2018 IEEE Security and Privacy Workshops (SPW)* (pp. 116–122). IEEE. https://doi.org/10.1109/SPW.2018.00026

Cartella, F., Anunciação, O., Funabiki, Y., Yamaguchi, D., Akishita, T., & Elshocht, O. (2021). *Adversarial attacks for tabular data: Application to fraud detection and imbalanced data* (arXiv:2101.08030). arXiv. https://doi.org/10.48550/arXiv.2101.08030

Chen, T., & Guestrin, C. (2016). XGBoost: A scalable tree boosting system. In *Proceedings of the 22nd ACM SIGKDD International Conference on Knowledge Discovery and Data Mining* (pp. 785–794). ACM. https://doi.org/10.1145/2939672.2939785

Chica, M., Hernández, J. M., Manrique-de-Lara-Peñate, C., & Chiong, R. (2021). *An evolutionary game model for understanding fraud in consumption taxes* (arXiv:2101.04424). arXiv. https://doi.org/10.48550/arXiv.2101.04424

Dalvi, N., Domingos, P., Mausam, Sanghai, S., & Verma, D. (2004). Adversarial classification. In *Proceedings of the Tenth ACM SIGKDD International Conference on Knowledge Discovery and Data Mining* (pp. 99–108). ACM. https://doi.org/10.1145/1014052.1014066

European Commission. (2025). *VAT gap in Europe: Report 2025*. Directorate-General for Taxation and Customs Union. https://taxation-customs.ec.europa.eu/taxation/vat/fight-against-vat-fraud/vat-gap_en

Federal Tax Authority. (2026). *Decision No. 13 of 2026 on the measures, procedures and conditions for verifying the validity and integrity of supplies before deducting input tax*. https://tax.gov.ae/en/legislation/federal.decree-law.no.8.of.2017.on.value.added.tax.aspx

González-Martel, C., Hernández, J. M., & Manrique-de-Lara-Peñate, C. (2021). Identifying business misreporting in VAT using network analysis. *Decision Support Systems, 141*, Article 113464. https://doi.org/10.1016/j.dss.2020.113464

Goodfellow, I., Pouget-Abadie, J., Mirza, M., Xu, B., Warde-Farley, D., Ozair, S., Courville, A., & Bengio, Y. (2014). Generative adversarial nets. In *Advances in Neural Information Processing Systems 27* (pp. 2672–2680). https://doi.org/10.48550/arXiv.1406.2661

Huang, L., Joseph, A. D., Nelson, B., Rubinstein, B. I. P., & Tygar, J. D. (2011). Adversarial machine learning. In *Proceedings of the 4th ACM Workshop on Security and Artificial Intelligence* (pp. 43–58). ACM. https://doi.org/10.1145/2046684.2046692

Jensen, R. I. T., Ferwerda, J., Jørgensen, K. S., Jensen, E. R., Borg, M., Krogh, M. P., Jensen, J. B., & Iosifidis, A. (2023). A synthetic data set to benchmark anti-money laundering methods. *Scientific Data, 10*, Article 661. https://doi.org/10.1038/s41597-023-02569-2

Keen, M., & Smith, S. (2006). VAT fraud and evasion: What do we know and what can be done? *National Tax Journal, 59*(4), 861–887. https://doi.org/10.17310/ntj.2006.4.07

Li, L., Chu, W., Langford, J., & Schapire, R. E. (2010). A contextual-bandit approach to personalized news article recommendation. In *Proceedings of the 19th International Conference on World Wide Web* (pp. 661–670). ACM. https://doi.org/10.1145/1772690.1772758

Liu, F. T., Ting, K. M., & Zhou, Z.-H. (2008). Isolation forest. In *2008 Eighth IEEE International Conference on Data Mining* (pp. 413–422). IEEE. https://doi.org/10.1109/ICDM.2008.17

Lopez-Rojas, E. A., Elmir, A., & Axelsson, S. (2016). PaySim: A financial mobile money simulator for fraud detection. In *Proceedings of the 28th European Modeling and Simulation Symposium (EMSS 2016)* (pp. 249–255).

Lunghi, D., Molinghen, Y., Simitsis, A., Lenaerts, T., & Bontempi, G. (2026). FRAUD-RLA: A new reinforcement learning adversarial attack against credit card fraud detection. *IEEE Transactions on Dependable and Secure Computing*. Advance online publication. https://doi.org/10.1109/TDSC.2026.3673847

Lunghi, D., Simitsis, A., Caelen, O., & Bontempi, G. (2023). Adversarial learning in real-world fraud detection: Challenges and perspectives. In *Proceedings of the Second ACM Data Economy Workshop (DEC '23)*. ACM. https://doi.org/10.1145/3600046.3600051

Madry, A., Makelov, A., Schmidt, L., Tsipras, D., & Vladu, A. (2018). Towards deep learning models resistant to adversarial attacks. In *International Conference on Learning Representations (ICLR 2018)*. https://doi.org/10.48550/arXiv.1706.06083

Mehta, P., Bhargava, S., Kumar, M. R., Kumar, K. S., & Babu, C. S. (2022). *Representation learning on graphs to identifying circular trading in goods and services tax* (arXiv:2208.07660). arXiv. https://doi.org/10.48550/arXiv.2208.07660

Merkx, M., & Luna Calzado, B. (2025). Navigating the risks of the use of digital reporting and e-invoicing in the age of advanced fraud detection. *EC Tax Review, 34*(5). https://kluwerlawonline.com/JournalArticle/EC+Tax+Review/34.5/ECTA2025035

Ministry of Finance. (2025). *Ministry of Finance announces the issuance of two ministerial decisions on the scope of obligations and the timelines for implementing the electronic invoicing system* [Press release]. https://mof.gov.ae/en/news/ministry-of-finance-announces-the-issuance-of-two-ministerial-decisions-on-the-scope-of-obligations-and-the-timelines-for-implementing-the-electronic-invoicing-system-2/

Nigrini, M. J. (2012). *Benford's law: Applications for forensic accounting, auditing, and fraud detection*. Wiley. https://doi.org/10.1002/9781119203094

OpenPeppol. (2026). *PINT-AE billing: Release notes (Version 1.0.4)*. https://docs.peppol.eu/poac/ae/pint-ae/specialized-release-notes/

Oztas, B., Cetinkaya, D., Adedoyin, F., Budka, M., Dogan, H., & Aksu, G. (2023). Enhancing anti-money laundering: Development of a synthetic transaction monitoring dataset. In *2023 IEEE International Conference on e-Business Engineering (ICEBE)*. IEEE. https://doi.org/10.1109/ICEBE59045.2023.00028

Raffin, A., Hill, A., Gleave, A., Kanervisto, A., Ernestus, M., & Dormann, N. (2021). Stable-Baselines3: Reliable reinforcement learning implementations. *Journal of Machine Learning Research, 22*(268), 1–8. https://jmlr.org/papers/v22/20-1364.html

Schulman, J., Wolski, F., Dhariwal, P., Radford, A., & Klimov, O. (2017). *Proximal policy optimization algorithms* (arXiv:1707.06347). arXiv. https://doi.org/10.48550/arXiv.1707.06347

Simonetto, T., Ghamizi, S., & Cordy, M. (2024). TabularBench: Benchmarking adversarial robustness for tabular deep learning in real-world use-cases. In *Advances in Neural Information Processing Systems 37: Datasets and Benchmarks Track*. https://doi.org/10.48550/arXiv.2408.07579

The National. (2024, December 6). *Attorney General refers 15 defendants to criminal court in Dh107 million fraud case*. https://www.thenationalnews.com/news/uae/2024/12/06/attorney-general-refers-15-defendants-to-criminal-court-in-dh107-million-fraud-case/

UAE Government. (2017). *Federal Decree-Law No. 8 of 2017 on Value Added Tax*. Federal Tax Authority. https://tax.gov.ae/en/legislation/federal.decree-law.no.8.of.2017.on.value.added.tax.aspx
