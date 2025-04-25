"""
As part of the effort to automate the "Westbond MODEL 353637F Automatic Gantry Large Area, Triple - Convertible, Wire Bonder"
in the 5th-floor packaging lab in MIT.nano, this chip object file serves to create a datatype object for each chip with the
appropriate information stored.
"""
from ref_coord import refCoord
from db_access import dBAccess

class Chip(refCoord, dBAccess):
    # define chip based on imported gds, store origin created by reference pad
    def __init__(self, chip_file_path, ref_file_path, bp_type_file_paths):
        self.chip_file_path = chip_file_path
        self.ref_file_path = ref_file_path
        self.bp_type_file_paths = bp_type_file_paths

        super(self, dBAccess).__init__(self.chip_file_path, self.ref_file_path)

        _, self.virt_gl_x, self.virt_gl_y = super(self, dBAccess).def_virt_origin()

        self.bond_pad_center_locations = {}
    
    # store bond pad locations
    def bond_pad_center_locations(self, bp_type):
        '''
        Returns a dictionary mapping bond pads as integers to their center locations as tuples of (x, y) coordinates
        in the virtual, NOT original flattened GDS, coordinate system.
        '''
        bp_file_path = self.bp_type_file_paths[bp_type]
        bp_shapes = super(self, dBAccess).query_target(self.chip_file_path, bp_file_path)

        for ind, bp_shape in enumerate(bp_shapes.keys()):
            center_x, center_y = bp_shapes[bp_shape]["center"]
            virt_center_x, virt_center_y = super(self, dBAccess).gds_point_to_virt_point(self.virt_gl_x, self.virt_gl_y, center_x, center_y)
            self.bond_pad_center_locations[ind] = (virt_center_x, virt_center_y)

    # update database with chip information: search for chip and update/delete--> if not found, create new entry

    # should be based on an outside coordinate system given by sync_chips