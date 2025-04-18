from gds_search import gdsSearch
from ref_coord import refCoord
from bond_obj import Bond

class syncChips():
    def __init__(self, chips_fp_dict, chips_origin_dict):
        '''
        Inputs:
            chips_fp_dict - maps chip_name to a dictionary mapping to the gds_file_path, the reference_pad_file_path(s), and the bond_pad_file_path
                {base_chip:{gds_fp, rf_fp, bp_fp}, chip1:{gds_fp, rf_fp, bp_fp}, chip2:{gds_fp, rf_fp, bp_fp}}

            chips_origin_dict - maps chip_name to the shift between its rightmost corner of its reference_pad to that of the rightmost corner of
            the base_chip reference pad, in dbu: 
                {chip1:(shift_x, shift_y), chip2:(shift_x, shift_y)}
        '''
        self.chips_fp_dict = chips_fp_dict
        self.chips_origin_dict = chips_origin_dict

        # Define the base_chip or 'Chip 0' which is typically the PCB/substrate
        self.base_chip_fp_dict = self.chips_fp_dict["base_chip"]
            
        self.base_chip_gds_fp = self.base_chip_fp_dict["gds"]
        self.base_chip_ref_fp = self.base_chip_fp_dict["ref"]
        self.base_chip_bp_fp = self.base_chip_fp_dict["bp"]
        
        self.base_chip_system = refCoord(self.base_chip_gds_fp, self.base_chip_ref_fp)

        # Define a dictionary to map each chip to its bond pad locations relative to the base_chip ref_coord_system
        self.chips_dict = {}

        base_chip_bps = gdsSearch(self.base_chip_gds_fp, self.base_chip_bp_fp).query_target()
        self.chips_dict["base_chip"] = base_chip_bps


    def define_chip(self, chip_name):
        chips_fp_dict = self.chips_fp_dict[chip_name]
        chip_gds_fp = chips_fp_dict["gds"]
        chip_ref_fp = chips_fp_dict["ref"]
        chip_bp_fp = chips_fp_dict["bp"]
        base_shift_x, base_shift_y = self.chips_origin_dict[chip_name]

        chip_system = refCoord(chip_gds_fp, chip_ref_fp)
        _, virt_x_or, virt_y_or = chip_system.def_virt_origin()
        chip_bps = gdsSearch(chip_gds_fp, chip_bp_fp).query_target()

        chip_shifted_bps = {}
        print(chip_bps)
        for shape in chip_bps:
            print(shape)
            # Vertex points defined with reference to gds file coord_system, in dbu
            vertices = chip_bps[shape]
            print(vertices)
            
            # Shift points to be defined with reference to the chip ref_coord_system, in dbu
            chip_shift_vertices = [chip_system.gds_point_to_virt_point(virt_x_or, virt_y_or, x, y) for x,y in vertices]

            # Shift points to be defined with reference to the base_chip ref_coord_system, in dbu
            base_shift_vertices = [(x + base_shift_x, y + base_shift_y) for x,y in chip_shift_vertices]
            chip_shifted_bps[shape] = base_shift_vertices

        self.chips_dict[chip_name] = chip_shifted_bps


    def overlay_chips(self):
        for chip in self.chips_origin_dict:
            self.define_chip(chip)
        
        return self.chips_dict


together_fp = "C:\\Users\\kyleh\\Downloads\\kh_practice_export_v2.gds"

base_fp = "C:\\Users\\kyleh\\Downloads\\kh_practice_export_v1.gds"
mini_fp = "C:\\Users\\kyleh\\Downloads\\kh_test_mini_v0.gds"
rp1_fp = "C:\\Users\\kyleh\\Downloads\\kh_intel22_ref_pad1_v0.gds"
rp2_fp = "C:\\Users\\kyleh\\Downloads\\kh_intel22_ref_pad2_v0.gds"
bp1_fp = "C:\\Users\\kyleh\\Downloads\\kh_bond_pad_v0.gds"
bp2_fp = "C:\\Users\\kyleh\\Downloads\\kh_bond_pad_v1.gds"

chips_fp_dict = {"base_chip":{"gds":base_fp, "ref":rp1_fp, "bp":bp1_fp}, "mini":{"gds":mini_fp, "ref":rp2_fp, "bp":bp2_fp}}
x_base_ref = 113530
y_base_ref = 113100
x_mini_ref = 114420
y_mini_ref = 113840
chips_origin_dict = {"mini":(x_mini_ref - x_base_ref, y_mini_ref - y_base_ref)}
sync = syncChips(chips_fp_dict, chips_origin_dict)
print(sync.overlay_chips())
