"""
As part of the effort to automate the "Westbond MODEL 353637F Automatic Gantry Large Area, Triple - Convertible, Wire Bonder"
in the 5th-floor packaging lab in MIT.nano, this bond object file serves to create a datatype object for each bond with the
appropriate information stored.
"""
from db_access import dBAccess

class Bond(dBAccess):
    def __init__(self, db):
        self.db = db

        self.vals = (None, None, None, None, None)


    def delete_bond(self, wire_id, bond_id):
        '''
        Deletes the bond information from the database.
        '''
        self.vals = (None, None, None, None, None)
        self.db.delete_row("Bonds", row_val1=wire_id, row_val2=bond_id)


    def create_bond(self, wire_id, bond_id, vals):
        '''
        Creates a new bond information entry in the database.

        updated_vals is a tuple of the form (wire_id (int), bond_id (int), xcoord (float), ycoord (float), bondalign_id (int))
        ex: (wire_id, bond_id, xcoord, ycoord, None)
        '''
        self.vals = vals
        self.db.insert_row("Bonds", vals, row_val1=wire_id, row_val2=bond_id)


    def update_bond(self, wire_id, bond_id, updated_vals, column=None):
        '''
        Updates the bond information in the database.

        column determines if a specific cell at the column is being updated or if the entire row is being updated
        
        updated_vals is a tuple of the form (wire_id (int), bond_id (int), xcoord (float), ycoord (float), bond_align_id (float))
        ex: (wire_id, bond_id, xcoord, ycoord, None)
        '''
        if column:
            match column:
                case "xcoord":
                    self.vals[2] = updated_vals[0]
                case "ycoord":
                    self.vals[3] = updated_vals[0]
                case "bondalign_id":
                    self.vals[4] = updated_vals[0]
            self.db.update_cell("Bonds", column, updated_vals[0], row_val1=wire_id, row_val2=bond_id)
        else:
            self.vals = updated_vals
            self.db.update_row("Bonds", updated_vals, row_val1=wire_id, row_val2=bond_id)