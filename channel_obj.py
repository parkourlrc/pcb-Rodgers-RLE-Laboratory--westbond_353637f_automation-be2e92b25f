"""
As part of the effort to automate the "Westbond MODEL 353637F Automatic Gantry Large Area, Triple - Convertible, Wire Bonder"
in the 5th-floor packaging lab in MIT.nano, this channel object file serves to create and update the channel table.
"""
from db_access import dBAccess

class Channel(dBAccess):
    def __init__(self, db):
        self.db = db

        self.vals =  (None, None, None, None)


    def delete_channel(self, channel_id):
        '''
        Deletes the channel information from the database.
        '''
        self.vals = (None, None, None, None)
        self.db.delete_row("Channels", row_val1=channel_id)


    def create_channel(self, channel_id, vals):
        '''
        Creates a new channel information entry in the database.

        updated_vals is a tuple of the form (Channel_ID (int), USPower (int), USTime (int), Force (int))
        ex: (channel_id, 3, 30, 30)
        '''
        self.vals = vals
        self.db.insert_row("Channels", vals, row_val1=channel_id)


    def update_channel(self, channel_id, updated_vals, column=None):
        '''
        Updates the channel information in the database.

        column determines if a specific cell at the column is being updated or if the entire row is being updated
        
        updated_vals is a tuple of the form (Channel_ID (int), USPower (int), USTime (int), Force (int))
        ex: (channel_id, 3, 30, 30)
        '''
        if column:
            match column:
                case "us_power":
                    self.vals[1] = updated_vals[0]
                case "us_time":
                    self.vals[2] = updated_vals[0]
                case "force":
                    self.vals[3] = updated_vals[0]
            self.db.update_cell("Channels", column, updated_vals[0], row_val1=channel_id)
        else:
            self.vals = updated_vals
            self.db.update_row("Channels", updated_vals, row_val1=channel_id)