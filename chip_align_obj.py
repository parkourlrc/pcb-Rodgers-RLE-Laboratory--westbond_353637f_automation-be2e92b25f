"""
As part of the effort to automate the "Westbond MODEL 353637F Automatic Gantry Large Area, Triple - Convertible, Wire Bonder"
in the 5th-floor packaging lab in MIT.nano, this bond type object file serves to create and update the chip align table.
"""
from db_access import dBAccess

class chipAlign(dBAccess):
    def __init__(self, db):
        self.db = db

        self.vals =  (None, None, None, None, None, None, None, None, None, None)


    def delete_chipalign(self, chip_id, chipalign_id):
        '''
        Deletes the chip align information from the database.
        '''
        self.vals = (None, None, None, None, None, None, None, None, None, None)
        self.db.delete_row("[Chip Aligns]", row_val1=chip_id, row_val2=chipalign_id)


    def create_chipalign(self, chip_id, chipalign_id, vals):
        '''
        Creates a new chip align information entry in the database.

        updated_vals is a tuple of the form  (Chip_ID (int), ChipAlign_ID (int), XAlign (float), YAlign (float), Focus (float), Pattern_ID (int), AltCP1_ID (int), AltCP2_ID (int), InnerIntensity (int), OuterIntensity (int))
        ex: (chip_id, chipalign_id, xalign, yalign, 0.35, pattern_id, None, None, 15, 15)
        '''
        self.vals = vals
        self.db.insert_row("[Chip Aligns]", vals, row_val1=chip_id, row_val2=chipalign_id)


    def update_chipalign(self, chip_id, chipalign_id, updated_vals, column=None):
        '''
        Updates the chip align information in the database.

        column determines if a specific cell at the column is being updated or if the entire row is being updated
        
        updated_vals is a tuple of the form  (Chip_ID (int), ChipAlign_ID (int), XAlign (float), YAlign (float), Focus (float), Pattern_ID (int), AltCP1_ID (int), AltCP2_ID (int), InnerIntensity (int), OuterIntensity (int))
        ex: (chip_id, chipalign_id, xalign, yalign, 0.35, pattern_id, None, None, 15, 15)
        '''
        if column:
            match column:
                case "xalign":
                    self.vals[2] = updated_vals[0]
                case "yalign":
                    self.vals[3] = updated_vals[0]
                case "focus":
                    self.vals[4] = updated_vals[0]
                case "pattern_id":
                    self.vals[5] = updated_vals[0]
                case "inner_intensity":
                    self.vals[8] = updated_vals[0]
                case "outer_intensity":
                    self.vals[9] = updated_vals[0]
            self.db.update_cell("[Chip Aligns]", column, updated_vals[0], row_val1=chip_id, row_val2=chipalign_id)
        else:
            self.vals = updated_vals
            self.db.update_row("[Chip Aligns]", updated_vals, row_val1=chip_id, row_val2=chipalign_id)