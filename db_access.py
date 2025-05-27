"""
As part of the effort to automate the "Westbond MODEL 353637F Automatic Gantry Large Area, Triple - Convertible, Wire Bonder"
in the 5th-floor packaging lab in MIT.nano, this database access file serves to manipulate existing data based on user input, 
which will ultimately be fed to the machine. The Python package used is pyodbc.
"""
import pyodbc
import os
import jaydebeapi
import jpype


class dBAccess:
    """
    Example file path: C:\\Users\\name\\Downloads\\JPELLE_TEST.mdb
    """
    def __init__(self, file_path):
        self.file_path = file_path

        self.tables = ["Bond Aligns", "Bonds", "Channels", "Chip Aligns", "Chips", "Copies", "Data Flags", "Device Variables", "Patterns", "Type Bond Data", "Wires", "Wire Types"]

        base_dir = "/Users/sfnagle/ucanaccess/ucanaccess-5.0.1"

        # JVM path — make sure this file exists
        jvm_path = "/usr/local/Cellar/openjdk/23.0.2/libexec/openjdk.jdk/Contents/Home/lib/server/libjvm.dylib"

        # List all required JARs
        jars = [
            os.path.join(base_dir, "ucanaccess-5.0.1.jar"),
            os.path.join(base_dir, "lib", "hsqldb-2.5.0.jar"),
            os.path.join(base_dir, "lib", "jackcess-3.0.1.jar"),
            os.path.join(base_dir, "lib", "jackcess-encrypt-3.0.0.jar"),
            os.path.join(base_dir, "lib", "commons-lang3-3.8.1.jar"),
            os.path.join(base_dir, "lib", "commons-logging-1.2.jar"),
        ]
        self.classpath = ":".join(jars)

        # Start JVM if not already running
        if not jpype.isJVMStarted():
            jpype.startJVM(jvm_path, f"-Djava.class.path={self.classpath}")

        self.connect()


    def form_conn_str(self):
        return (
            r"DRIVER={Microsoft Access Driver (*.mdb, *.accdb)};"
            f"DBQ={self.file_path};"
        )


    def connect(self):
        try:
            # Establish connection
            self.conn = jaydebeapi.connect(
                "net.ucanaccess.jdbc.UcanaccessDriver",
                f"jdbc:ucanaccess://{self.file_path}",
                ["", ""]
            )
            self.cursor = self.conn.cursor()
            self.cursor.execute("SELECT * FROM Bonds")  # Replace with a valid table name from your DB
            for row in self.cursor.fetchall():
                print(row)
            print("Connected successfully!")
        except pyodbc.Error as e:
            print(f"Error connecting to database: {e}")

    def sql_literal(self, val):
        if val is None:
            return "NULL"
        elif isinstance(val, str):
            # Escape single quotes for SQL
            return "'{}'".format(val.replace("'", "''"))
        elif isinstance(val, bool):
            return "TRUE" if val else "FALSE"
        else:
            return str(val)

    def close(self):
        self.conn.close()
        print("Connection terminated!")


    def columns(self, table):
        self.cursor.execute(f"SELECT * FROM {table}")
        return [column[0] for column in self.cursor.description]


    def read_table(self, table):
        rows = self.cursor.execute(f"SELECT * FROM {table}").fetchall()
        print(self.columns(table))
        for row in rows:
            print(row)


    def read_row(self, table, row_ind=None, row_val1=None, row_val2=None):
        if row_ind is None and row_val1 is None and row_val2 is None:
            print("No row specified.")
        else:
            columns = self.columns(table)
            print(columns)
            row = None
            if row_ind is not None:
                # row = self.cursor.execute(f"SELECT * FROM {table} OFFSET {row_ind}").fetchall()
                # sql_str = f"""
                #             SELECT * FROM (
                #                 SELECT *, ROW_NUMBER() OVER (ORDER BY {columns[0]}) as row_num
                #                 FROM {table}
                #             ) AS numbered_rows
                #             WHERE row_num = {row_ind};
                #             """
                pass
            elif row_val1 is not None and row_val2 is not None:
                row = self.cursor.execute(f"SELECT * FROM {table} WHERE {columns[0]} = {row_val1} AND {columns[1]} = {row_val2}").fetchall()
            elif row_val1 is not None:
                row = self.cursor.execute(f"SELECT * FROM {table} WHERE {columns[0]} = {row_val1}").fetchall()
            elif row_val2 is not None:
                row = self.cursor.execute(f"SELECT * FROM {table} WHERE {columns[1]} = {row_val2}").fetchall()
            print(row)


    def read_all_rows(self, table):
        """Read and print all rows from a table for debugging purposes."""
        try:
            rows = self.cursor.execute(f"SELECT * FROM [{table}]").fetchall()
            columns = self.columns(table)
            print(f"\nContents of table [{table}]:")
            print("Columns:", columns)
            for row in rows:
                print(row)
            return rows
        except Exception as e:
            print(f"Error reading table {table}: {e}")
            return None


    def read_col(self, table, column):
        col = self.cursor.execute(f"SELECT {column} FROM {table};").fetchall()
        print(col)


    def read_cell(self, table, column, row_val1=None, row_val2=None):
        columns = self.columns(table)
        if row_val1 is not None and row_val2 is not None:
            cell = self.cursor.execute(f"SELECT {column} FROM {table} WHERE {columns[0]} = {row_val1} AND {columns[1]} = {row_val2}").fetchall()
        elif row_val1 is not None:
            cell = self.cursor.execute(f"SELECT {column} FROM {table} WHERE {columns[0]} = {row_val1}").fetchall()
        elif row_val2 is not None:
            cell = self.cursor.execute(f"SELECT {column} FROM {table} WHERE {columns[1]} = {row_val2}").fetchall()
        print(cell)


    def update_cell(self, table, column, updated_val, row_val1=None, row_val2=None):
        columns = self.columns(table)
        try:
            if row_val1 is not None and row_val2 is not None:
                self.cursor.execute(f"UPDATE {table} SET {column} = {updated_val} WHERE {columns[0]} = {row_val1} AND {columns[1]} = {row_val2};")
            elif row_val1 is not None:
                self.cursor.execute(f"UPDATE {table} SET {column} = {updated_val} WHERE {columns[0]} = {row_val1};")
            elif row_val2 is not None:
                self.cursor.execute(f"UPDATE {table} SET {column} = {updated_val} WHERE {columns[1]} = {row_val2};")
            self.conn.commit()
        except Exception as e:
            print(f"Error updating cell in {table}: {e}")


    def update_row(self, table, updated_vals, row_val1=None, row_val2=None):
        columns = self.columns(table)
        placeholders = ", ".join(["?"] * len(columns))
        update_pairs = ", ".join([f"{col} = ?" for col in columns])

        try:
            if row_val1 is not None and row_val2 is not None:
                self.cursor.execute(f"UPDATE {table} SET {update_pairs} WHERE {columns[0]} = ? AND {columns[1]} = ?", (*updated_vals, row_val1, row_val2))
            elif row_val1 is not None:
                self.cursor.execute(f"UPDATE {table} SET {update_pairs} WHERE {columns[0]} = ?", (*updated_vals, row_val1))
            elif row_val2 is not None:
                self.cursor.execute(f"UPDATE {table} SET {update_pairs} WHERE {columns[1]} = ?", (*updated_vals, row_val2))
            else:
                column_names = ", ".join(columns)
                self.cursor.execute(f"INSERT INTO {table} ({column_names}) VALUES ({placeholders})", updated_vals)
            self.conn.commit()
        except Exception as e:
            print(f"Error updating/inserting row into {table}: {e}")


    def insert_row(self, table, vals):
        """
        Inserts a new row into the specified table.
        
        Args:
            table (str): Name of the table to insert into
            vals (tuple): Tuple of values to insert, matching the table's columns in order
        """
        columns = self.columns(table)
        
        # Remove any square brackets from table name for the query
        clean_table = table.strip('[]')
        
        # Use exact column names from the database
        column_names = ", ".join([f"[{col}]" for col in columns])
        placeholders = ", ".join(["?"] * len(columns))
        
        if not isinstance(vals, tuple):
            vals = tuple(vals)

        try:
            if "?" in column_names:
                vals = "(" + ", ".join(self.sql_literal(v) for v in vals) + ")"
                query = f"INSERT INTO [{clean_table}] ({column_names}) VALUES {vals}"

                # Execute the query with the tuple of values
                self.cursor.execute(query)
                self.conn.commit()
            else:
                query = f"INSERT INTO [{clean_table}] ({column_names}) VALUES ({placeholders})"

                # Execute the query with the tuple of values
                self.cursor.execute(query, vals)
                self.conn.commit()
        except Exception as e:
            print(f"Error inserting row into {table}: {e}")


    def delete_row(self, table, row_val1=None, row_val2=None):
        columns = self.columns(table)
        
        try:
            if row_val1 is not None and row_val2 is not None:
                self.cursor.execute(f"DELETE FROM {table} WHERE {columns[0]} = ? AND {columns[1]} = ?", (row_val1, row_val2))
            elif row_val1 is not None:
                self.cursor.execute(f"DELETE FROM {table} WHERE {columns[0]} = ?", (row_val1,))
            elif row_val2 is not None:
                self.cursor.execute(f"DELETE FROM {table} WHERE {columns[1]} = ?", (row_val2,))
            else:
                return
            self.conn.commit()
        except Exception as e:
            print(f"Error deleting row from {table}: {e}")    


    def clear_table(self, table):
        """Clear all rows from a table."""
        try:
            self.cursor.execute(f"DELETE FROM [{table}]")
            self.conn.commit()
            # print(f"Cleared table [{table}]")
        except Exception as e:
            print(f"Error clearing table {table}: {e}")


### Example ###
# dB = dBAccess("C:\\Users\\kyleh\\Downloads\\JPELLE_TEST.mdb")

# dB.read_table("Bonds")
# dB.read_row("Bonds", row_val1=42, row_val2=1)
# dB.read_col("Bonds", "Bond_ID")
# dB.read_cell("Bonds", "Bond_ID", row_val1=0, row_val2=1)
# tup1 = (45, 2, 3, 12, None)
# dB.insert_row("Bonds", tup1, row_val1=45, row_val2=2)
# dB.read_row("Bonds", row_val1=45, row_val2=2)
# tup2 = (42, 2, 3, 12, None)
# dB.update_row("Bonds", tup2, row_val1=45, row_val2=2)
# dB.read_row("Bonds", row_val1=42, row_val2=2)
# dB.close()