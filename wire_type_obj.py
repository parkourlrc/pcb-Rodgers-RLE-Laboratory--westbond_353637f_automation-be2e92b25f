"""
As part of the effort to automate the "Westbond MODEL 353637F Automatic Gantry Large Area, Triple - Convertible, Wire Bonder"
in the 5th-floor packaging lab in MIT.nano, this wire type object file serves to create and update the wire type table.
"""
from db_access import dBAccess

class wireType(dBAccess):
    def __init__(self, db):
        self.db = db

        self.vals = (None, None, False, False, None, None, False, None, False, False, False)


    def delete_wiretype(self, type_id):
        '''
        Deletes the wiretype information from the database.
        '''
        self.vals = (None, None, False, False, None, None, False, None, False, False, False)
        self.db.delete_row('[Wire Types]', row_val1=type_id)


    def create_wiretype(self, type_id, vals):
        '''
        Creates a new wiretype information entry in the database.

        updated_vals is a tuple of the form (Type_ID (int),	CrtklBond (int), Straight (Bool), Parallel (Bool), XOffset (float), PrlelType (int), SnapAngle (Bool), TailModifier (float), SecurityBond (Bool), NoTableTear (Bool), StitchOnBall (Bool))
        ex: (type_id, None, False, False, None, None, False, None, False, False, False)
        '''
        self.vals = vals
        self.db.insert_row('[Wire Types]', vals, row_val1=type_id)


    def update_wiretype(self, type_id, updated_vals, column=None):
        '''
        Updates the wiretype information in the database.

        column determines if a specific cell at the column is being updated or if the entire row is being updated
        
        updated_vals is a tuple of the form (Type_ID (int), CrtklBond (int), Straight (Bool), Parallel (Bool), XOffset (float), PrlelType (int), SnapAngle (Bool), TailModifier (float), SecurityBond (Bool), NoTableTear (Bool), StitchOnBall (Bool))
        ex: (type_id, None, False, False, None, None, False, None, False, False, False)
        '''
        if column:
            match column:
                case "xoffset":
                    self.vals[4] = updated_vals[0]
            self.db.update_cell('[Wire Types]', column, updated_vals[0], row_val1=type_id)
        else:
            self.vals = updated_vals
            self.db.update_row('[Wire Types]', updated_vals, row_val1=type_id)