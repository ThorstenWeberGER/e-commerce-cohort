![E-commerce cohort analysis on Databricks: monthly cohorts show who comes back, with good retention for four periods and then a sharp drop. The banner shows the real retention rate heatmap from the Customer Cohort Analysis dashboard.](docs/hero-banner.png)

# e-commerce-cohort project

Revenue declined in the second half of 2024 because the business acquired too few new customers. The new cohorts were small and produced fewer orders. The cohort analysis shows two more findings:

- Retention is good for four periods, then deteriorates drastically.
- The business depends heavily on 5 customers, who account for up to 90% of revenue.

This project is part of my Masterschool curriculum and uses Databricks. It is a complete, automated ELT pipeline in four parts:

1. A **Fivetran job** ingests the data from Google BigQuery into Databricks.
2. Multiple **PySpark scripts** do the transformations across the bronze and silver layers into gold.
3. A **scheduled Databricks job** automates the run, aligned with the Fivetran job.
4. A cohort analysis **dashboard**, the Customer Cohort Dashboard, presents the insights.

The code is in the root folder of this repo.

## The dashboard (final product)

I designed the dashboard for a cohort analysis. It starts with the big picture and ends with the most detail:

1. KPIs such as revenue and ARPO (Average Revenue per Order) give the big picture.
2. Sales and orders per month, and the top 5 and bottom 5 customers, show the situation over time.
3. The typical cohort cross table, with retention rate in percent, explains that situation in detail.
4. At the end, the most detailed level explores several metrics with an impact on revenue and finally explains the problematic decrease of revenue.

![dashboard](images/Customer_Cohort_Analysis_Dashboard_large.png)

## Answers to the questions asked

**Which cohort shows the highest retention rate for each time threshold (1, 2, and 3 months)?**

| Period | Cohort with the highest retention |
|---|---|
| 1st period | January, March, May and June, at approx 100% |
| 2nd period | January, at 98% |
| 3rd period | January again, at 83%, closely followed by February and March |

**Are there notable differences in short-term retention across cohorts?**

Yes. Short-term retention decreases with newer cohorts. The newest cohort, June, shows a significant difference: it already drops in the third period, as the visual clearly shows.

**For each cohort, what are the repeat purchase rates for the 2nd, 3rd, and 4th orders?**

Repeat purchase rates start to drop significantly with the third or fourth order.

**Are there any trends over time in repeat purchase rates?**

Repeat purchase rates sink over time, as expected.

**Which month shows the highest number of new customers (i.e., the largest cohort)?**

January has the highest number of new customers.

**How does the cohort size vary over time?**

The cohort size shrinks dramatically. This results in significantly fewer orders and less revenue.

## The ELT pipeline and its automation

The pipeline runs on a daily schedule at 8pm UTC, aligned with the Fivetran job that runs earlier. Multiple PySpark scripts take the data across three layers, 'Bronze', 'Silver' and 'Gold'. Each layer represents a specific quality of data. I transferred the notebooks from development into cleaned, **production-ready scripts**.

![job](images/cohort_job_graph.png)

### The layers

The layers adhere to the standard in data transformation.

**Bronze** is merely the raw data. It allows minor changes, such as data format and column names. It also allows keeping the history of the data by appending new rows instead of updating them. This project does not keep history: the bronze script overwrites the table on every run.

The **silver layer** does the heavy lifting: aggregating, feature engineering and combining data from different sources. In our case it only needed minor transformations and no aggregation. It adds the order month, each customer's cohort (the month of the first order) and the period (the running number of each customer's orders).

This data then becomes **two gold tables**, which feed the dashboard. The sections below explain both. The last step also sends an email notification about the update job to the subscribers of the dashboard.

![layers image](images/databricks_medaillon.png)
*Source: databricks (2025)*

### Data quality checks

`Coming soon`: Currently I use jobs which simply connect my PySpark scripts. Next, I want to use Databricks Declarative Pipelines (formerly known as Delta Live Tables). They allow DLT Expectations, a declarative way to ensure high data quality by applying data quality checks.

## The gold layer

### Base layer table

The **data model** allows many different analyses and visualizations with different metrics. It holds one row per order, with the customer, order month, revenue, cohort and period. That leaves enough flexibility for further manipulation at dashboard level.

![cohort gold table](images/cohort_databricks_gold_table_sampledata.png)

Most **dashboard visualizations use this data model**. It provides all the features they need, and the dashboard does its calculations with simple SQL scripts. I saw no performance issues with the dashboard, so I stayed with this architecture. It is simple and only requires one table to refresh and maintain.

I also added curated **metadata**, stored in the Unity Catalog.

![cohort gold metadata](images/cohort_databricks_deltatable_with_metadata.png)

### The gold cohort cross table

In addition to the base table, I created a **highly enriched, ready-to-use cohort pivot table**. It shows customer retention rate in %, plus additional columns and rows with KPIs across periods or cohorts for better comparison. Building it gave me experience in data wrangling, such as creating summary rows and columns manually in PySpark.

The screenshot below is from Google Sheets. I did not transform the data further, only formatted it so the table is easy to read.

*Note* the columns "Cohort Size" and "Average (cohort 1-7)" and the last row, "Average per Period". I calculated these manually in PySpark. They allow quick insights.

![Cohort_Gold_Pivot](images/cohort_gold_pivot_table.png)
