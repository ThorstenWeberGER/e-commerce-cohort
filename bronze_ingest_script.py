# ingest, ensure initial data quality and rename columns

from pyspark.sql import functions as F

# read ingested data
df_sales = spark.read.table(
    "`fivetran-test-project`.bigquery_db_econ_sales.sales_data"
)

# defining columns to keep
filter_cols = ['customer_id', 'order_date', 'revenue']

# minor data wrangling
df_sales_extract = (df_sales
            .withColumnRenamed('sales','revenue') # improve columns naming
            .select(filter_cols)        # focus on relevant columns, reduce datasize
            .dropDuplicates()           # eliminate duplicates
)

# cohort analysis requires a fully clean dataset - drop null values 
df_sales_extract = df_sales_extract.filter(
    F.col("revenue").isNotNull() 
    & F.col('customer_id').isNotNull()
    & F.col('order_date').isNotNull()
)

# write to bronze level table
df_sales_extract.write.mode("overwrite").saveAsTable(
    "`fivetran-test-project`.bigquery_db_econ_sales.bronze_sales"
)