# -- gold_base_table_script.py

# simply take the silver layer reorganize and store it in gold
# no further transformation required as silver layer is already in the correct format

# read data
df_cohort_gold = spark.read.table("`fivetran-test-project`.bigquery_db_econ_sales.silver_sales")

# reorganize data in table
df_cohort_gold = (
    df_cohort_gold
    .select(['customer_id', 'order_month', 'revenue', 'first_order', 'order_cnt'])
    .dropDuplicates()
    .sort('customer_id','order_month','order_cnt')
)

# safe data into gold table
df_cohort_gold.write.saveAsTable("`fivetran-test-project`.bigquery_db_econ_sales.gold_cohort_sales_basetable", mode='overwrite')