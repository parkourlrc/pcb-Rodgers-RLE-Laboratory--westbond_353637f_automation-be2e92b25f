import pandas as pd
from ast import literal_eval

from db_access import dBAccess
from ref_coord import refCoord
from chip_obj import Chip


class syncChips(refCoord, dBAccess):
    def __init__(self, db_file_path, top_level_file_path=None, chips_dict=None, input_csv_file_path=None):
        self.db = dBAccess(db_file_path)

        self.chip_objs = {}
        self.shifts = {}
        self.rots = {}

        if top_level_file_path and chips_dict:
            self.chip_fp_dict = chips_dict
            self.top_level_file_path = top_level_file_path

            for chip in self.chip_fp_dict.keys():
                self.chip_objs[chip] = Chip(self.db, chip_file_path=self.chip_fp_dict[chip]["gds"], ref_file_path=self.chip_fp_dict[chip]["ref"], bp_file_path=self.chip_fp_dict[chip]["bp"])

            self.shifts = self.find_shift()
            self.rots = self.find_rot()
        elif input_csv_file_path:
            self.csv_input_vals = self.parse_csv(input_csv_file_path)

            for chip in self.csv_input_vals.keys():
                self.chip_objs[chip] = Chip(self.db, input_vals=self.csv_input_vals[chip])

                self.shifts[chip] = self.csv_input_vals[chip]["shifts"]
                self.rots[chip] = self.csv_input_vals[chip]["rotation"]
        else:
            raise Exception("No inputs detected.")

        self.chip1 = self.chip_objs[1]
        self.virt_gl_or_x, self.virt_gl_or_y = self.chip1.virt_or_x, self.chip1.virt_or_y

        self.overlay_chips()


    def parse_csv(self, csv_fp):
        df = pd.read_csv(csv_fp)

        input_vals = {}

        for _, row in df.iterrows():
            chip = row["Chip"]
            shifts = literal_eval(row["Shift"])
            rot = row["Rotation"]
            origin = literal_eval(row["Origin"])
            initial_vals = literal_eval(row["Initial Values"])

            bps = {}
            for i, val in enumerate(row[5:]):
                try:
                    bps[i+1] = literal_eval(val)
                except:
                    break
            # bps = {i+1:literal_eval(val) for i, val in enumerate(row[5:])}
            input_vals[chip] = {'bond_pad_centers':bps, 'shifts':shifts, 'rotation':rot, 'origin':origin, 'initial_vals':initial_vals}

        return input_vals


    def find_shift(self):
        '''
        Searches the top level file for all of the chip instances. Once it finds a chip instance, it outputs the points of the lower left corner.
        From there, the virtual origin difference is added, and the total shift from the chip0 virtual origin to each of the other chip virtual origins is calculated.

        IMPORTANTLY: this requires the chips to be defined with their reference pad's lower left corner anchored at the origin of the original chip gds file.
        '''
        shifts = {}

        for chip in self.chip_objs.keys():
            if chip != 0 and chip != 1:
                chip_fp = self.chip_fp_dict[chip]["gds"]
                ref_coord_obj = refCoord(self.top_level_file_path, chip_fp)

                bottom_left_x, bottom_left_y, _, _ = ref_coord_obj.def_virt_origin()
                x_shift = bottom_left_x + self.chip_objs[chip].virt_or_x - self.virt_gl_or_x
                y_shift = bottom_left_y + self.chip_objs[chip].virt_or_y - self.virt_gl_or_y

                shifts[chip] = (x_shift, y_shift)

        return shifts
    

    def find_rot(self):
        '''
        TO-DO
        '''
        rots = {}

        for chip in self.chip_fp_dict.keys():
            if chip != 0 and chip != 1:
                rots[chip] = 0

        return rots


    def overlay_chips(self):
        '''
        Calculates the initial shifts of the chips, updates their virtual origins, and then computes their bond pad locations on the whole top level.
        '''
        chips = self.chip_objs.keys()

        for chip in chips:
            if chip != 0 and chip != 1:
                x_shift, y_shift = self.shifts[chip]
                rot = self.rots[chip]
                self.chip_objs[chip].x_shift, self.chip_objs[chip].y_shift = x_shift, y_shift
                self.chip_objs[chip].theta_rot = rot
            self.chip_objs[chip].bond_pad_center_locations()


    # def define_wiretypes(self):
    #     '''
    #     Defines all of the possible wire types, mapping from chip to chip.
    #     Ex: wiretype 0 represents a possible wire from chip 0 to chip 1
    #     '''
    #     chips = list(self.chip_objs.keys())
    #     pairs = []

    #     for ind, chip in enumerate(chips):
    #         pairs = pairs + [(chip, c) for c in chips[ind+1:]]

    #     self.wiretypes = {i: pair for i, pair in enumerate(pairs)}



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


# csv_fp = "C:\\Users\\kyleh\\Downloads\\bp_input.csv"
# sync = syncChips(db_fp, input_csv_file_path=csv_fp)

# sync.db.close()
