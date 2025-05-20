"""
As part of the effort to automate the "Westbond MODEL 353637F Automatic Gantry Large Area, Triple - Convertible, Wire Bonder"
in the 5th-floor packaging lab in MIT.nano, this bond align object file serves to create and update the bond align table.
"""
from db_access import dBAccess

class bondAlign(dBAccess):
    def __init__(self, db):
        self.db = db

        self.vals =  (None, None, None, None, None)


    def delete_bondalign(self, bondalign_id):
        '''
        Deletes the bond align information from the database.
        '''
        self.vals = (None, None, None, None, None)
        self.db.delete_row("[Bond Aligns]", row_val1=bondalign_id)


    def create_bondalign(self, bondalign_id, vals):
        '''
        Creates a new bond align information entry in the database.

        updated_vals is a tuple of the form  (BondAlign_ID (int), Focus (int), Pattern_ID (int), AltBP1_ID (int), AltBP2_ID (int))
        ex: (bondalign_id, None, pattern_id, None, None)
        '''
        self.vals = vals
        self.db.insert_row("[Bond Aligns]", vals, row_val1=bondalign_id)


    def update_bondalign(self, bondalign_id, updated_vals, column=None):
        '''
        Updates the bond align information in the database.

        column determines if a specific cell at the column is being updated or if the entire row is being updated
        
        updated_vals is a tuple of the form  (BondAlign_ID (int), Focus (int), Pattern_ID (int), AltBP1_ID (int), AltBP2_ID (int))
        ex: (bondalign_id, None, pattern_id, None, None)
        '''
        if column:
            match column:
                case "pattern_id":
                    self.vals[2] = updated_vals[0]
            self.db.update_cell("[Bond Aligns]", column, updated_vals[0], row_val1=bondalign_id)
        else:
            self.vals = updated_vals
            self.db.update_row("[Bond Aligns]", updated_vals, row_val1=bondalign_id)