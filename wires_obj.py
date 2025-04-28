"""
As part of the effort to automate the "Westbond MODEL 353637F Automatic Gantry Large Area, Triple - Convertible, Wire Bonder"
in the 5th-floor packaging lab in MIT.nano, this wire type object file serves to create and update the wires table.
"""
from db_access import dBAccess

class Wires(dBAccess):
    def __init__(self, db):
        self.db = db

        self.vals = (None, None, True)


    def delete_wire(self, wire_id, type_id):
        '''
        Deletes the wire information from the database.
        '''
        self.vals = (None, None, True)
        self.db.delete_row("Wires", row_val1=wire_id, row_val2=type_id)


    def create_wire(self, wire_id, type_id, vals):
        '''
        Creates a new wire information entry in the database.

        updated_vals is a tuple of the form (Wire_ID (int), Type_ID (int), NoTableTear (Bool))
        ex: (wire_id, type_id, True)
        '''
        self.vals = vals
        self.db.insert_row("Wires", vals, row_val1=wire_id, row_val2=type_id)


    def update_wire(self, wire_id, type_id, updated_vals, column=None):
        '''
        Updates the wire information in the database.

        column determines if a specific cell at the column is being updated or if the entire row is being updated
        
        updated_vals is a tuple of the form (Wire_ID (int), Type_ID (int), NoTableTear (Bool))
        ex: (wire_id, type_id, True)
        '''
        if column:
            match column:
                case "notabletear":
                    self.vals[2] = updated_vals[0]
            self.db.update_cell("Wires", column, updated_vals[0], row_val1=wire_id, row_val2=type_id)
        else:
            self.vals = updated_vals
            self.db.update_row("Wires", updated_vals, row_val1=wire_id, row_val2=type_id)