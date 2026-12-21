# 📊 Vendor Performance & Inventory Analytics

An end-to-end retail and wholesale data analytics project evaluating vendor profitability, bulk purchasing discounts, inventory turnover, and working capital efficiency across **10,692 vendor-brand summary records**.

---

## 📌 Project Overview
In retail and wholesale operations, high top-line revenue does not always translate into healthy net profitability. Capital locked in slow-moving inventory, over-reliance on a handful of suppliers, and inconsistent pricing tiers can silently erode margins.

**Core Business Objectives:**
1. **Identify Underperforming Brands:** Pinpoint low-sales brands with strong profit margins that require targeted marketing or promotional adjustments.
2. **Assess Vendor Concentration:** Measure dependency on top suppliers to flag supply chain risks.
3. **Quantify Bulk Purchasing Savings:** Analyze how order volume impacts unit purchase costs.
4. **Optimize Inventory Turnover:** Calculate unsold inventory capital (`StockTurnover < 1`) to free up tied-up liquidity.
5. **Validate Margin Variance:** Statistically test whether high-sales and low-sales vendors operate under significantly different profit margin models.

---

## 🗂️ Dataset & Data Engineering Pipeline
* **Raw Data Scale:** Processed **~1.2 million+ raw transactional rows** across multiple relational CSV files (`Purchases`, `Sales`, `PurchasePrices`, and `VendorInvoices`).
* **Automated ETL Ingestion:** Built a chunked Python ingestion pipeline (`pandas`, `SQLAlchemy`, `PyMySQL`, and `logging`) to stream large raw CSV files into a local **MySQL** relational database without memory bottlenecks.
* **SQL Table Consolidation:** Executed multi-table **SQL joins, CTEs, and group aggregations** to consolidate millions of raw purchase, sales, and freight records into a single analytical table of **10,692 vendor-brand summary rows** (`vendor_sales_summary`) used for downstream EDA and statistical testing.


---

## 🛠️ Tools & Technologies
* **Database & Querying:** MySQL, SQL (Joins, Aggregations, CTEs)
* **Programming & Data Manipulation:** Python, Pandas, NumPy, SQLAlchemy, PyMySQL, Logging
* **Statistical Analysis:** SciPy (`ttest_ind`, `stats.t.interval`, `stats.sem`)
* **Data Visualization:** Matplotlib, Seaborn
* **Reporting & Presentation:** Jupyter Notebook, Microsoft Word, Gamma AI (Executive Slide Deck)

---

## 🔄 Project Workflow & Methodology

### 1. Data Ingestion & SQL Preparation
* Built a modular Python ingestion script with structured logging to read CSV files from local storage and load them into **MySQL** tables via `to_sql`.
* Executed SQL queries to merge purchase, sales, and freight data into a unified vendor-summary dataset.

### 2. Exploratory Data Analysis (EDA) & Data Hygiene
* Audited distributions, negative anomalies, and extreme outliers across 16 numerical variables:
  * **Negative Gross Profit & Margins:** Identified extreme loss outliers down to **-\$52,002.78** and `-∞` profit margins caused by zero-revenue or heavily discounted transactions.
  * **Price & Freight Outliers:** Flagged high-ticket premium items (up to **\$7,499.99** actual price) and irregular freight costs (ranging from **\$0.09** to **\$257,032.07**).
* **Data Filtering Rules:** Isolated reliable, active commercial transactions by filtering for:
  * `GrossProfit > 0`
  * `ProfitMargin > 0`
  * `TotalSalesQuantity > 0`

### 3. Correlation & Visual Analysis
* Generated a **Correlation Heatmap** (`df.corr()`) revealing near-perfect ordering alignment between purchase and sales quantities (`r = 0.999`), mild price compression on higher-ticket items (`r = -0.179`), and near-zero correlation between stock turnover and profit margin (`r = -0.055`).
* Built scatter plots, donut charts, and boxplots to isolate target growth brands, supplier concentration, and bulk order pricing tiers.

### 4. Statistical Hypothesis Testing
* Split vendors into **Top Quartile (Top 25% by Sales)** and **Bottom Quartile (Bottom 25% by Sales)**.
* Computed **95% Confidence Intervals** and ran **Welch’s Two-Sample T-Test (`equal_var=False`)** to verify whether observed profit margin differences were statistically significant (`p < 0.05`).

---

## 📈 Key Findings & Results

| Analytical Area | Key Metric / Finding | Business Interpretation |
| :--- | :--- | :--- |
| **Growth Opportunity Brands** | **198 Target Brands** | Low sales volume paired with high profit margins; ideal candidates for targeted marketing and visibility boosts. |
| **Vendor Concentration** | **65.69%** Top 10 Share | Top 10 vendors account for nearly two-thirds of total purchases (vs. **34.31%** for all others), creating supply chain dependency risk. |
| **Bulk Purchasing Savings** | **72% Lower Unit Cost** | Large bulk orders achieve an average unit cost of **\$10.78/unit**, substantially lower than small (`$39.06`) and medium (`$15.49`) order tiers. |
| **Locked Unsold Capital** | **\$2.71M Tied Up** | Slow-moving inventory (`StockTurnover < 1`) locks up \$2.71M in working capital, led by major suppliers like Diageo (\$722.21K) and Jim Beam (\$554.67K). |
| **Profit Margin Comparison** | **31.17% vs. 41.55%** | Top-sales vendors average **31.17%** margin (95% CI: `30.74%–31.61%`), whereas low-sales vendors average **41.55%** (95% CI: `40.48%–42.62%`). |
| **Hypothesis Test Verdict** | **`p-value < 0.05`** | Rejected H₀; confirmed a statistically significant structural difference between high-volume and high-margin vendor models. |

---

## 💡 Strategic Business Recommendations
1. **Promote High-Margin Niche Brands:** Launch targeted campaigns, bundle offers, and better shelf placement for the **198 low-volume, high-margin brands** to scale revenue without cutting margins.
2. **Diversify Supplier Base:** Onboard alternative vendors in key categories to reduce the **65.69% procurement concentration** among the top 10 suppliers.
3. **Optimize Bulk Procurement:** Consolidate orders for high-velocity products into large order tiers to capture the **\$10.78/unit (72%)** bulk cost advantage while avoiding overstocking.
4. **Release Unsold Inventory Capital:** Pause reorders and run clearance promotions on slow-moving SKUs (`StockTurnover < 1`) to unlock the **\$2.71M** tied up in warehouse stock.
5. **Tailor Vendor Pricing Models:** Negotiate volume rebates or selective price adjustments with high-volume/lower-margin vendors while focusing on distribution growth for high-margin/low-volume partners.

---

## 📑 Presentation & Report
* **Executive Presentation:** Generated an executive 9-slide presentation deck using **Gamma AI** featuring KPI callouts, correlation insights, statistical validation tables, and Python/Seaborn visualizations.
* **Project Report:** Documented full methodology, summary statistics, and business recommendations in a structured analytical report.

*(Tip: Upload your Gamma PDF/PPTX and chart screenshots into a `visuals/` or `docs/` folder in this repository and link them here!)*

---

## 🚀 How to Run This Project

1. **Clone the Repository:**
   ```bash
   git clone https://github.com/pritamkundu01/Vendor-Performance-and-Inventory-Analytics.git
   cd Vendor-Performance-and-Inventory-Analytics
   ```

2. **Install Required Python Libraries:**
   ```bash
   pip install pandas numpy scipy matplotlib seaborn sqlalchemy pymysql jupyter
   ```

3. **Configure MySQL Database:**
   * Create a local MySQL database named `inventory` (or `vendor_analysis`).
   * Update your database credentials (`username`, `password`, `host`, `database`) in the SQLAlchemy connection string inside the ingestion notebook/script.

4. **Run the Pipeline & Analysis:**
   * Execute the data ingestion script to load raw CSV files into MySQL.
   * Launch Jupyter Notebook (`jupyter notebook`) and run the analysis notebook cells sequentially to reproduce the EDA, visualizations, and hypothesis tests.

---

## 👤 Author
**Pritam Kundu**  
Aspiring Data Analyst | SQL · Python · Pandas · Power BI · Statistical Analysis
---

---

## 🙏 Acknowledgments
* Project framework inspired by **[Tech Classes / Ayushi Mishra]** on YouTube.  Implemented end-to-end in Python and MySQL, and independently extended with an executive stakeholder presentation built using **Gamma AI**.


