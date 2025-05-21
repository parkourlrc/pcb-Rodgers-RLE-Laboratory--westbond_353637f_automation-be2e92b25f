"""
As part of the effort to automate the "Westbond MODEL 353637F Automatic Gantry Large Area, Triple - Convertible, Wire Bonder"
in the 5th-floor packaging lab in MIT.nano, this database access file serves to manipulate existing data based on user input, 
which will ultimately be fed to the machine. The Python package used is pyodbc.
"""
import pyodbc

class dBAccess:
    """
    Example file path: C:\\Users\\name\\Downloads\\JPELLE_TEST.mdb
    """
    def __init__(self, file_path):
        self.file_path = file_path

        self.tables = ["Bond Aligns", "Bonds", "Channels", "Chip Aligns", "Chips", "Copies", "Data Flags", "Device Variables", "Patterns", "Type Bond Data", "Wires", "Wire Types"]

        self.conn_str = self.form_conn_str()
        self.connect()
    

    def form_conn_str(self):
        return (
            r"DRIVER={Microsoft Access Driver (*.mdb, *.accdb)};"
            f"DBQ={self.file_path};"
        )
    

    def connect(self):
        try:
            self.conn = pyodbc.connect(self.conn_str)
            self.cursor = self.conn.cursor()
            # print("Connected successfully!")
        except pyodbc.Error as e:
            print(f"Error connecting to database: {e}")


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


    def insert_row(self, table, updated_vals, row_val1=None, row_val2=None):
        columns = self.columns(table)
        print(f"\nDebug - Table {table}:")
        print(f"Columns from database: {columns}")
        print(f"Number of columns: {len(columns)}")
        print(f"Values being inserted: {updated_vals}")
        print(f"Number of values: {len(updated_vals)}")
        
        # Remove any square brackets from table name for the query
        clean_table = table.strip('[]')
        column_names = ", ".join(columns)
        placeholders = ", ".join(["?"] * len(columns))
        
        # Construct the full query
        query = f"INSERT INTO [{clean_table}] ({column_names}) VALUES ({placeholders})"
        print(f"Full SQL query: {query}")
        print(f"Number of placeholders in query: {query.count('?')}")

        try:
            if row_val1 is not None and row_val2 is not None:
                self.cursor.execute(query, updated_vals)
            elif row_val1 is not None:
                self.cursor.execute(query, updated_vals)
            elif row_val2 is not None:
                self.cursor.execute(query, updated_vals)
            else:
                self.cursor.execute(query, updated_vals)
            self.conn.commit()
        except Exception as e:
            print(f"Error updating/inserting row into {table}: {e}")
            print(f"Error type: {type(e)}")
            print(f"Error args: {e.args}")
            # Try to get more details about the query
            try:
                print(f"Query parameters: {self.cursor.getparams()}")
            except:
                print("Could not get query parameters")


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