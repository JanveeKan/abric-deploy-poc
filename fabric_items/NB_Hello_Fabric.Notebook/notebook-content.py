# Fabric notebook source

# METADATA ********************

# META {
# META   "kernel_info": {
# META     "name": "synapse_pyspark"
# META   }
# META }

# CELL ********************

# Reads environment-specific config from the variable library.
# Proves the same notebook behaves differently per stage (Dev / Test / Prod).
vl = notebookutils.variableLibrary.getLibrary("VL_Config")
print("Environment :", vl.env_name)
print("Source path :", vl.source_path)

# METADATA ********************

# META {
# META   "language": "python",
# META   "language_group": "synapse_pyspark"
# META }
