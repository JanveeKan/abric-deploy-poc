# Fabric notebook source

# METADATA ********************

# META {
# META   "kernel_info": {
# META     "name": "synapse_pyspark"
# META   },
# META   "dependencies": {}
# META }

# CELL ********************

from pyspark.sql import functions as F

def lh_path(name):
    return notebookutils.lakehouse.get(name)["properties"]["abfsPath"]

BRONZE, SILVER, GOLD = lh_path("LH_Bronze"), lh_path("LH_Silver"), lh_path("LH_Gold")

def tpath(layer, table):
    # Schema-enabled lakehouse keeps tables under Tables/dbo, others directly under Tables
    base = f"{layer}/Tables/dbo" if notebookutils.fs.exists(f"{layer}/Tables/dbo") else f"{layer}/Tables"
    return f"{base}/{table}"

def read(layer, table):
    return spark.read.format("delta").load(tpath(layer, table))

def write(df, layer, table):
    (df.write.format("delta").mode("overwrite")
       .option("overwriteSchema", "true").save(tpath(layer, table)))

# METADATA ********************

# META {
# META   "language": "python",
# META   "language_group": "synapse_pyspark"
# META }

# CELL ********************

customers = read(SILVER, "customers")
products  = read(SILVER, "products")
orders    = read(SILVER, "orders")
items     = read(SILVER, "orderitems")

sales = (items.select("OrderID", "ProductID", "Quantity", "LineTotal")
    .join(orders.select("OrderID", "CustomerID", "OrderDate"), "OrderID")
    .join(products.select("ProductID", "ProductName", "Category"), "ProductID")
    .join(customers.select("CustomerID", "Country"), "CustomerID"))

write(sales.groupBy("OrderDate").agg(
        F.countDistinct("OrderID").alias("Orders"),
        F.sum("LineTotal").alias("Revenue")), GOLD, "sales_by_day")

write(sales.groupBy("Country").agg(
        F.countDistinct("OrderID").alias("Orders"),
        F.sum("LineTotal").alias("Revenue")), GOLD, "sales_by_country")

write(sales.groupBy("Category").agg(
        F.sum("Quantity").alias("UnitsSold"),
        F.sum("LineTotal").alias("Revenue")), GOLD, "sales_by_category")

# METADATA ********************

# META {
# META   "language": "python",
# META   "language_group": "synapse_pyspark"
# META }

# CELL ********************

# Star schema tables for the semantic model
write(customers.select("CustomerID", "CustomerName", "Email", "Country", "CreatedDate"),
      GOLD, "dim_customer")

write(products.select("ProductID", "ProductName", "Category", "UnitPrice"),
      GOLD, "dim_product")

fact_sales = (items.select("OrderItemID", "OrderID", "ProductID", "Quantity", "UnitPrice", "LineTotal")
    .join(orders.select("OrderID", "CustomerID", "OrderDate", "Status"), "OrderID"))
write(fact_sales, GOLD, "fact_sales")

rng = orders.agg(F.min("OrderDate").alias("mn"), F.max("OrderDate").alias("mx")).collect()[0]
dim_date = (spark.sql(f"SELECT explode(sequence(to_date('{rng.mn}'), to_date('{rng.mx}'), interval 1 day)) AS Date")
    .withColumn("Year", F.year("Date"))
    .withColumn("Quarter", F.quarter("Date"))
    .withColumn("MonthNumber", F.month("Date"))
    .withColumn("MonthName", F.date_format("Date", "MMMM"))
    .withColumn("DayName", F.date_format("Date", "EEEE")))
write(dim_date, GOLD, "dim_date")

# METADATA ********************

# META {
# META   "language": "python",
# META   "language_group": "synapse_pyspark"
# META }
