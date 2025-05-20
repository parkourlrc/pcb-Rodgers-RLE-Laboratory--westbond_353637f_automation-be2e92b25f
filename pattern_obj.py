"""
As part of the effort to automate the "Westbond MODEL 353637F Automatic Gantry Large Area, Triple - Convertible, Wire Bonder"
in the 5th-floor packaging lab in MIT.nano, this pattern object file serves to create and update the pattern table.
"""
from db_access import dBAccess

class Pattern(dBAccess):
    def __init__(self, db):
        self.db = db

        self.vals =  (None, None, None, None, None, None, None, None, None)


    def delete_pattern(self, pattern_id):
        '''
        Deletes the pattern information from the database.
        '''
        self.vals = (None, None, None, None, None, None, None, None, None)
        self.db.delete_row("Patterns", row_val1=pattern_id)


    def create_pattern(self, pattern_id, vals):
        '''
        Creates a new pattern information entry in the database.

        updated_vals is a tuple of the form (Pattern_ID (int), Height (int), Width (int), ToleranceX (int), ToleranceY (int), Threshold (int), InnerIntensity (int), OuterIntensity (int), Image (BLOB))
        ex: (pattern_id, 50, 50, 100, 100, 500, 15, 15, None)
        '''
        self.vals = vals
        self.db.insert_row("Patterns", vals, row_val1=pattern_id)


    def update_pattern(self, pattern_id, updated_vals, column=None):
        '''
        Updates the pattern information in the database.

        column determines if a specific cell at the column is being updated or if the entire row is being updated
        
        updated_vals is a tuple of the form  (Pattern_ID (int), Height (int), Width (int), ToleranceX (int), ToleranceY (int), Threshold (int), InnerIntensity (int), OuterIntensity (int), Image (BLOB))
        ex: (pattern_id, 50, 50, 100, 100, 500, 15, 15, None)
        '''
        if column:
            match column:
                case "height":
                    self.vals[1] = updated_vals[0]
                case "width":
                    self.vals[2] = updated_vals[0]
                case "toleranceX":
                    self.vals[3] = updated_vals[0]
                case "toleranceY":
                    self.vals[4] = updated_vals[0]
                case "threshold":
                    self.vals[5] = updated_vals[0]
                case "innerIntensity":
                    self.vals[6] = updated_vals[0]
                case "outerIntensity":
                    self.vals[7] = updated_vals[0]
            self.db.update_cell("Patterns", column, updated_vals[0], row_val1=pattern_id)
        else:
            self.vals = updated_vals
            self.db.update_row("Patterns", updated_vals, row_val1=pattern_id)