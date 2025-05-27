import jpype
import os
import jaydebeapi

# JVM path — make sure this file exists
jvm_path = "/usr/local/Cellar/openjdk/23.0.2/libexec/openjdk.jdk/Contents/Home/lib/server/libjvm.dylib"

# Your UCanAccess installation path
ucan_path = "/Users/sfnagle/ucanaccess/ucanaccess-5.0.1"

# Your actual .mdb file (with space in folder name)
mdb_file = "Test Files/NAGLE_TEST_20250523.mdb"

# List all required JARs
jars = [
    os.path.join(ucan_path, "ucanaccess-5.0.1.jar"),
    os.path.join(ucan_path, "lib", "hsqldb-2.5.0.jar"),
    os.path.join(ucan_path, "lib", "jackcess-3.0.1.jar"),
    os.path.join(ucan_path, "lib", "jackcess-encrypt-3.0.0.jar"),
    os.path.join(ucan_path, "lib", "commons-lang3-3.8.1.jar"),
    os.path.join(ucan_path, "lib", "commons-logging-1.2.jar"),
]
classpath = ":".join(jars)

# Start JVM if not already running
if not jpype.isJVMStarted():
    jpype.startJVM(jvm_path, f"-Djava.class.path={classpath}")

# Establish connection
conn = jaydebeapi.connect(
    "net.ucanaccess.jdbc.UcanaccessDriver",
    f"jdbc:ucanaccess://{mdb_file}",
    ["", ""]
)

# Example: list first table’s contents
cursor = conn.cursor()
cursor.execute("SELECT * FROM Chips")  # Replace with a valid table name from your DB
for row in cursor.fetchall():
    print(row)

cursor.close()
conn.close()
