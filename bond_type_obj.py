"""
As part of the effort to automate the "Westbond MODEL 353637F Automatic Gantry Large Area, Triple - Convertible, Wire Bonder"
in the 5th-floor packaging lab in MIT.nano, this bond type object file serves to create and update the bond type table.
"""
from db_access import dBAccess

class bondType(dBAccess):
    def __init__(self, db):
        self.db = db

        self.vals =  (None, None, None, None, None, None, None, None, None, None, None, None, None, None, None)


    def delete_bondtype(self, type_id, bond_id):
        '''
        Deletes the bond type information from the database.
        '''
        self.vals = (None, None, None, None, None, None, None, None, None, None, None, None, None, None, None)
        self.db.delete_row("[Type Bond Data]", row_val1=type_id, row_val2=bond_id)


    def create_bondtype(self, type_id, bond_id, vals):
        '''
        Creates a new bond type information entry in the database.

        updated_vals is a tuple of the form  (Type_ID (int), Bond_ID (int), Chip_ID (int), Channel_ID (int), Search (float), ZbeforeY (float), BackBend (float), Loop (float), ClampCode (int), ApproachSpeed (float), LiftOffSpeed (float), LoopingSpeed (float), SettlingTime (float), LoopFactor (float), YOffset (float)
        ex: (type_id, bond_id, chip_id, channel_id, 0.01, 0, 0, 0, 1, 0, None, None, 5, None, 0)
        '''
        self.vals = vals
        self.db.insert_row("[Type Bond Data]", vals, row_val1=type_id, row_val2=bond_id)


    def update_bondtype(self, type_id, bond_id, updated_vals, column=None):
        '''
        Updates the bond type information in the database.

        column determines if a specific cell at the column is being updated or if the entire row is being updated
        
        updated_vals is a tuple of the form  (Type_ID (int), Bond_ID (int), Chip_ID (int), Channel_ID (int), Search (float), ZbeforeY (float), BackBend (float), Loop (float), ClampCode (int), ApproachSpeed (float), LiftOffSpeed (float), LoopingSpeed (float), SettlingTime (float), LoopFactor (float), YOffset (float)
        ex: (type_id, bond_id, chip_id, channel_id, 0.01, 0, 0, 0, 1, 0, None, None, 5, None, 0)
        '''
        if column:
            match column:
                case "chip_id":
                    self.vals[2] = updated_vals[0]
                case "channel_id":
                    self.vals[3] = updated_vals[0]
                case "search":
                    self.vals[4] = updated_vals[0]
                case "zbeforey":
                    self.vals[5] = updated_vals[0]
                case "backbend":
                    self.vals[6] = updated_vals[0]
                case "loop":
                    self.vals[7] = updated_vals[0]
                case "clampcode":
                    self.vals[8] = updated_vals[0]
                case "approachspeed":
                    self.vals[9] = updated_vals[0]
                case "liftoffspeed":
                    self.vals[10] = updated_vals[0]   
                case "loopingspeed":
                    self.vals[11] = updated_vals[0]
                case "settlingtime":
                    self.vals[12] = updated_vals[0]
                case "loopfactor":
                    self.vals[13] = updated_vals[0]
                case "yoffset":
                    self.vals[14] = updated_vals[0]
            self.db.update_cell("[Type Bond Data]", column, updated_vals[0], row_val1=type_id, row_val2=bond_id)
        else:
            self.vals = updated_vals
            self.db.update_row("[Type Bond Data]", updated_vals, row_val1=type_id, row_val2=bond_id)