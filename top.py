"""
As part of the effort to automate the "Westbond MODEL 353637F Automatic Gantry Large Area, Triple - Convertible, Wire Bonder"
in the 5th-floor packaging lab in MIT.nano, this file serves as the main file to run the automation.
"""
from db_access import dBAccess
from bond_obj import Bond
from chip_obj import Chip
from wire_type_obj import wireType
from wires_obj import Wires
from sync_chips import syncChips

def top():
    def __init__(self, db_file_path):
        pass

"""
TO-DO: 
- WRITE SCRIPT TO UPDATE DB + CHECK IF CORRECT
- MAKE PCB
- MEASURE SHIFT + ROTATION OF REF PAD
- TEST IN LAB

"""

db_fp = "C:\\Users\\kyleh\\Downloads\\JPELLE_TEST.mdb"
csv_fp = "C:\\Users\\kyleh\\Downloads\\bp_input.csv"

sync = syncChips(db_fp, input_csv_file_path=csv_fp)
print(sync.chip_objs)
for chip in sync.chip_objs:
    print("Chip: ", chip)
    print("Properties: ", sync.chip_objs[chip].bond_pad_centers)


sync.db.close()