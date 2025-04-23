"""
As part of the effort to automate the "Westbond MODEL 353637F Automatic Gantry Large Area, Triple - Convertible, Wire Bonder"
in the 5th-floor packaging lab in MIT.nano, this chip object file serves to create a datatype object for each chip with the
appropriate information stored.
"""
from ref_coord import refCoord

class Chip(refCoord):
    pass
    # define chip based on imported gds

    # store reference pad locations
    
    # create own reference coordinate system

    # store bond pad locations

    # update database with chip information: search for chip and update/delete--> if not found, create new entry
    # should be based on an outside coordinate system given by sync_chips