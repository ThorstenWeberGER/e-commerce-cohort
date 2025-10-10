# -- gold_pivot_table_script.py
# create a ready to use cross table for easy cohort analysis

# import functions library
from pyspark.sql import functions as F

# read data from silver layer
df_cohort = spark.read.table("`fivetran-test-project`.bigquery_db_econ_sales.silver_sales")

# create a cross table for easy cohort analysis (cohort is the first order, period is order_cnt)
df_cohort_pivot = (
    df_cohort
    .groupBy("first_order")
    .pivot('order_cnt')
    .agg(F.count("customer_id"))
    .orderBy(F.col('first_order').asc())
)

# convert cohort table into percentage values for easier comparison of separate cohorts

# store data in new dataframe and initial customer count of cohorts in new column
df_cohort_pivot_percent = df_cohort_pivot
df_cohort_pivot_percent = df_cohort_pivot_percent.withColumn('customers_cnt', F.col('1'))

# calculate customer retention rate for each period
cols = df_cohort_pivot.columns[1:]
for c in cols:
    df_cohort_pivot_percent = df_cohort_pivot_percent \
        .withColumn(f"{c}", F.round( F.col(c) / F.col('customers_cnt'), 2) )

# reorder columns
cols = df_cohort_pivot_percent.columns
col_new_order = [cols[0], cols[-1]] + cols[1:-1]
df_cohort_pivot_percent = df_cohort_pivot_percent.select(col_new_order)

# create dummy date as to place it in the first_order column which only accepts datetime values
import datetime
dummy_date = datetime.date(1999,1,1)

# summarize each selected column 
new_row = [dummy_date, 0]
cols = df_cohort_pivot_percent.columns[2:]

for c in cols:
    new_row.append(df_cohort_pivot_percent.select(c).groupBy().avg().collect()[0][0])

# add new row to dataframe
df_cohort_pivot_percent = df_cohort_pivot_percent.union(spark.createDataFrame([new_row], df_cohort_pivot_percent.columns))