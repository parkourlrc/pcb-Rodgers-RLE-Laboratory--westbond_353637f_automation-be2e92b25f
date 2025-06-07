import csv
import os
import jaydebeapi
import jpype

def get_next_wire_id(cursor):
    cursor.execute("SELECT MAX([Wire_ID]) FROM [Wires]")
    result = cursor.fetchone()[0]
    return 1 if result is None else result + 1

def insert_wire_and_bonds(cursor, wire_id, type_id, x1, y1, x2, y2):
    cursor.execute(
        "INSERT INTO [Wires] ([Wire_ID], [Type_ID], [NoTableTear?]) VALUES (?, ?, ?)",
        [wire_id, type_id, True]
    )
    cursor.execute(
        "INSERT INTO [Bonds] ([Wire_ID], [Bond_ID], [XCoord], [YCoord]) VALUES (?, ?, ?, ?)",
        [wire_id, 1, x1, y1]
    )
    cursor.execute(
        "INSERT INTO [Bonds] ([Wire_ID], [Bond_ID], [XCoord], [YCoord]) VALUES (?, ?, ?, ?)",
        [wire_id, 2, x2, y2]
    )

def sql_literal(val):
    if val is None:
        return "NULL"
    elif isinstance(val, str):
        # Escape single quotes for SQL
        return "'{}'".format(val.replace("'", "''"))
    elif isinstance(val, bool):
        return "TRUE" if val else "FALSE"
    else:
        return str(val)

def main():
    # === USER INPUTS ===
    csv_path = "Test Files/wire_coords.csv"
    mdb_path = "Test Files/NAGLE_TEST_20250523.mdb"
    type_id = 1
    ucan_path = "/Users/sfnagle/ucanaccess/ucanaccess-5.0.1"

    jvm_path = "/usr/local/Cellar/openjdk/23.0.2/libexec/openjdk.jdk/Contents/Home/lib/server/libjvm.dylib"
    jars = [
        os.path.join(ucan_path, "ucanaccess-5.0.1.jar"),
        os.path.join(ucan_path, "lib", "hsqldb-2.5.0.jar"),
        os.path.join(ucan_path, "lib", "jackcess-3.0.1.jar"),
        os.path.join(ucan_path, "lib", "commons-lang3-3.8.1.jar"),
        os.path.join(ucan_path, "lib", "commons-logging-1.2.jar"),
    ]
    classpath = ":".join(jars)
#        os.path.join(ucan_path, "lib", "jackcess-encrypt-3.0.0.jar"),

    if not jpype.isJVMStarted():
        jpype.startJVM(jvm_path, f"-Djava.class.path={classpath}")

    conn = jaydebeapi.connect(
        "net.ucanaccess.jdbc.UcanaccessDriver",
        f"jdbc:ucanaccess://{mdb_path}",
        ["", ""]
    )
    cursor = conn.cursor()

    with open(csv_path, newline='') as csvfile:
        reader = csv.reader(csvfile)
        for row in reader:
            if not row or len(row) != 4:
                print(f"Skipping invalid row: {row}")
                continue
            try:
                x1, y1, x2, y2 = map(float, row)
                wire_id = get_next_wire_id(cursor)
                insert_wire_and_bonds(cursor, wire_id, type_id, x1, y1, x2, y2)
            except Exception as e:
                print(f"Error processing row {row}: {e}")

    conn.commit()
    cursor.close()
    conn.close()
    jpype.shutdownJVM()
    print("Import completed successfully.")

if __name__ == "__main__":
    main()
