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

customers = (read(BRONZE, "customers")
    .withColumn("CustomerName", F.trim("CustomerName"))
    .withColumn("Country", F.initcap(F.trim("Country")))
    .withColumn("Email", F.coalesce(F.lower(F.trim("Email")), F.lit("unknown")))
    .dropDuplicates(["CustomerID"]))
write(customers, SILVER, "customers")

products = read(BRONZE, "products").dropDuplicates(["ProductID"])
write(products, SILVER, "products")

orders = (read(BRONZE, "orders")
    .filter(F.col("Status") != "Cancelled")
    .withColumn("OrderDate", F.to_date("OrderDate"))
    .dropDuplicates(["OrderID"]))
write(orders, SILVER, "orders")

items = (read(BRONZE, "orderitems")
    .withColumn("LineTotal", F.col("Quantity") * F.col("UnitPrice")))
write(items, SILVER, "orderitems")

# METADATA ********************

# META {
# META   "language": "python",
# META   "language_group": "synapse_pyspark"
# META }
