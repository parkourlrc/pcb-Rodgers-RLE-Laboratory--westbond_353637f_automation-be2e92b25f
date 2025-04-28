from db_access import dBAccess
from ref_coord import refCoord
from chip_obj import Chip


class syncChips(refCoord, dBAccess):
    def __init__(self, db_file_path, top_level_file_path, chips_dict):
        self.db = dBAccess(db_file_path)

        self.chip_fp_dict = chips_dict
        self.top_level_file_path = top_level_file_path
        self.chip_objs = {}

        for chip in self.chip_fp_dict.keys():
            self.chip_objs[chip] = Chip(self.db, self.chip_fp_dict[chip]["gds"], self.chip_fp_dict[chip]["ref"], self.chip_fp_dict[chip]["bp"])

        self.chip0 = self.chip_objs[0]
        self.virt_gl_or_x, self.virt_gl_or_y = self.chip0.virt_or_x, self.chip0.virt_or_y

        self.wiretypes = {}
        self.define_wiretypes()

        self.overlay_chips()


    def find_shift(self):
        '''
        Searches the top level file for all of the chip instances. Once it finds a chip instance, it outputs the points of the lower left corner.
        From there, the virtual origin difference is added, and the total shift from the chip0 virtual origin to each of the other chip virtual origins is calculated.

        IMPORTANTLY: this requires the chips to be defined with their reference pad's lower left corner anchored at the origin of the original chip gds file.
        '''
        shifts = {}

        for chip in self.chip_fp_dict.keys():
            if chip != 0:
                chip_fp = self.chip_fp_dict[chip]["gds"]
                ref_coord_obj = refCoord(self.top_level_file_path, chip_fp)

                bottom_left_x, bottom_left_y, _, _ = ref_coord_obj.def_virt_origin()
                x_shift = bottom_left_x + self.chip_objs[chip].virt_or_x - self.virt_gl_or_x
                y_shift = bottom_left_y + self.chip_objs[chip].virt_or_y - self.virt_gl_or_y

                shifts[chip] = (x_shift, y_shift)

        return shifts


    def overlay_chips(self):
        '''
        Calculates the initial shifts of the chips, updates their virtual origins, and then computes their bond pad locations on the whole top level.
        '''
        shifts = self.find_shift()
        chips = self.chip_objs.keys()

        for chip in chips:
            if chip != 0:
                x_shift, y_shift = shifts[chip]
                self.chip_objs[chip].x_shift, self.chip_objs[chip].y_shift = x_shift, y_shift
            self.chip_objs[chip].bond_pad_center_locations()


    def define_wiretypes(self):
        '''
        Defines all of the possible wire types, mapping from chip to chip.
        Ex: wiretype 0 represents a possible wire from chip 0 to chip 1
        '''
        chips = list(self.chip_objs.keys())
        pairs = []

        for ind, chip in enumerate(chips):
            pairs = pairs + [(chip, c) for c in chips[ind+1:]]

        self.wiretypes = {i: pair for i, pair in enumerate(pairs)}




# db_fp = "C:\\Users\\kyleh\\Downloads\\JPELLE_TEST.mdb"
# together_fp = "C:\\Users\\kyleh\\Downloads\\kh_practice_export_v2.gds"

# base_fp = "C:\\Users\\kyleh\\Downloads\\kh_practice_export_v1.gds"
# mini_fp = "C:\\Users\\kyleh\\Downloads\\kh_test_mini_v0.gds"
# rp1_fp = "C:\\Users\\kyleh\\Downloads\\kh_intel22_ref_pad1_v0.gds"
# rp2_fp = "C:\\Users\\kyleh\\Downloads\\kh_intel22_ref_pad2_v0.gds"
# bp1_fp = "C:\\Users\\kyleh\\Downloads\\kh_bond_pad_v0.gds"
# bp2_fp = "C:\\Users\\kyleh\\Downloads\\kh_bond_pad_v1.gds"

# chips_fp_dict = {0:{"gds":base_fp, "ref":rp1_fp, "bp":bp1_fp}, 1:{"gds":mini_fp, "ref":rp2_fp, "bp":bp2_fp}}
# sync = syncChips(db_fp, together_fp, chips_fp_dict)
# print(sync.chip_objs)
# print(sync.chip_objs[0].bond_pad_centers)
# print(sync.chip_objs[1].bond_pad_centers)
# sync.db.close()
