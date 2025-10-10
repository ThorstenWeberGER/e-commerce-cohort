# transformation from bronze into silver

from pyspark.sql import functions as F
from pyspark.sql.window import Window

df_bronze = spark.read.table("`fivetran-test-project`.bigquery_db_econ_sales.bronze_sales")

# define specs for two window functions
window_spec = Window.partitionBy("customer_id").orderBy(F.col("order_month").asc())

# create columns for cohort analysis: order_month, first_order, 
# order_cnt identifiying the period for cohort analysis, orders_cnt_per_customer. drop unused ones
df_bronze_transform = (
    df_bronze
    .withColumn('order_month', F.date_trunc('MONTH', F.col('order_date')))
    .withColumn('first_order', F.min(F.col('order_month')).over(window_spec))
    .withColumn('order_cnt', F.row_number().over(window_spec))
    .drop('order_date')
    )

# save to silver table
df_bronze_transform.write.mode("overwrite").saveAsTable("`fivetran-test-project`.bigquery_db_econ_sales.silver_sales")