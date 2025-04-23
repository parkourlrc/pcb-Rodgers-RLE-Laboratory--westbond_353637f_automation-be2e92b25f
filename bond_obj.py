"""
As part of the effort to automate the "Westbond MODEL 353637F Automatic Gantry Large Area, Triple - Convertible, Wire Bonder"
in the 5th-floor packaging lab in MIT.nano, this bond object file serves to create a datatype object for each bond with the
appropriate information stored.
"""
from ref_coord import refCoord

class Bond(refCoord):
    pass
    # define bond characteristics: location, bondpad connections, order of placement, between which chips, etc.

    # update, create, delete bond object in database

    # 