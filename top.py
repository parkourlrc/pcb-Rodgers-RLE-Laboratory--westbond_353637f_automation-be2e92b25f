"""
As part of the effort to automate the "Westbond MODEL 353637F Automatic Gantry Large Area, Triple - Convertible, Wire Bonder"
in the 5th-floor packaging lab in MIT.nano, this file serves as the main file to run the automation.
"""
from db_access import dBAccess
from pattern_obj import Pattern
from channel_obj import Channel
from bond_obj import Bond
from bond_align_obj import bondAlign
from bond_type_obj import bondType
from chip_align_obj import chipAlign
from chip_obj import Chip
from wire_type_obj import wireType
from wires_obj import Wires
from sync_chips import syncChips


class Top(syncChips):
    def __init__(self, db_file_path, top_level_file_path=None, chips_dict=None, input_csv_file_path=None):
        super().__init__(db_file_path, top_level_file_path, chips_dict, input_csv_file_path)
        
        self.chipaligns = {}
        self.patterns = {}
        self.channels = {}
        self.wiretypes = {}
        self.wires = {}
        self.bondaligns = {}
        self.bondtypes = {}
        self.bonds = {}

        # Load in the shift between the machine origin and the global virtual coordinate system origin; in inches
        self.mach_or_x, self.mach_or_y = self.chip_objs[0].x_shift, self.chip_objs[0].y_shift

        for table in self.db.tables:
            self.db.clear_table(table)

        self.make_connection(0, (0,0))
        self.init_chips()

        # Create the Channel
        self.channel_id = 1
        self.channels[self.channel_id] = Channel(self.db)
        channel_vals = (self.channel_id, 3, 30, 30)
        self.channels[self.channel_id].create_channel(channel_vals)


    def init_chips(self):
        for chip_id in self.chip_objs:
            chip_obj = self.chip_objs[chip_id]
            chip_obj.create_chip(chip_obj.vals)

            # Create the Pattern and Chip Align
            pattern_id = len(self.patterns)
            self.patterns[pattern_id] = Pattern(self.db)
            pattern_vals = (pattern_id, 100, 100, 300, 300, 300, 500, 15, 15)
            self.patterns[pattern_id].create_pattern(pattern_vals)

            xalign1, yalign1 = chip_obj.bond_pad_centers[1]
            mach_xalign1, mach_yalign1 = self.virt_point_to_mach_point(xalign1, yalign1, self.mach_or_x, self.mach_or_y)

            chipalign_id = 1
            self.chipaligns[(chip_id, chipalign_id)] = chipAlign(self.db)
            chipalign_vals = (chip_id, chipalign_id, mach_xalign1, mach_yalign1, 0.35, pattern_id, None, None, 15, 15)
            try:
                self.chipaligns[(chip_id, chipalign_id)].create_chipalign(chipalign_vals)
            except:
                self.chipaligns[(chip_id, chipalign_id)].update_chipalign(chip_id, chipalign_id, chipalign_vals)

            if chip_id != 0:
                pattern_id = len(self.patterns)
                self.patterns[pattern_id] = Pattern(self.db)
                pattern_vals = (pattern_id, 100, 100, 300, 300, 300, 500, 15, 15)
                self.patterns[pattern_id].create_pattern(pattern_vals)

                xalign2, yalign2 = chip_obj.bond_pad_centers[max(chip_obj.bond_pad_centers.keys())]
                mach_xalign2, mach_yalign2 = self.virt_point_to_mach_point(xalign2, yalign2, self.mach_or_x, self.mach_or_y)

                chipalign_id = 2
                self.chipaligns[(chip_id, chipalign_id)] = chipAlign(self.db)
                chipalign_vals = (chip_id, chipalign_id, mach_xalign2, mach_yalign2, 0.35, pattern_id, None, None, 15, 15)
                try:
                    self.chipaligns[(chip_id, chipalign_id)].create_chipalign(chipalign_vals)
                except:
                    self.chipaligns[(chip_id, chipalign_id)].update_chipalign(chip_id, chipalign_id, chipalign_vals)
            else:
                continue


    def make_connection(self, chip_a, bp_a, chip_b=None, bp_b=None):
        '''
        chip_a, chip_b - ids of chip to form a wire bond (int)
        bp_a, bp_b - center location of one bond pad on chip_a and one on chip_b (float); in global_virt_or coordinates (um / klayout.dbu)
        '''
        if not chip_b:
            wiretype_id = 0
            wire_id = 0
            bond_id = 1

            # Create new Wire Type
            self.wiretypes[wiretype_id] = wireType(self.db)
            wiretype_vals = (wiretype_id, None, False, False, None, None, False, None, False, False, False)
            try:
                self.wiretypes[wiretype_id].create_wiretype(wiretype_vals)
            except:
                self.wiretypes[wiretype_id].update_wiretype(wiretype_id, wiretype_vals)

            # Create new Wire
            self.wires[wire_id] = Wires(self.db)
            wire_vals = (wire_id, wiretype_id, True)
            try:
                self.wires[wire_id].create_wire(wire_vals)
            except:
                self.wires[wire_id].update_wire(wire_id, wiretype_id, wire_vals)

            # Create the Pattern
            pattern_id = 0
            self.patterns[pattern_id] = Pattern(self.db)
            pattern_vals = (pattern_id, 0, 0, 0, 0, 0, 0, 0, None)
            try:
                self.patterns[pattern_id].create_pattern(pattern_vals)
            except:
                self.patterns[pattern_id].update_pattern(pattern_id, pattern_vals)

            # Create the Bond Align
            bondalign_id = 0
            self.bondaligns[bondalign_id] = bondAlign(self.db)
            bondalign_vals = (bondalign_id, 0, pattern_id, 0, 0)
            try:
                self.bondaligns[bondalign_id].create_bondalign(bondalign_vals)
            except:
                self.bondaligns[bondalign_id].update_bondalign(bondalign_id, bondalign_vals)

            # Create the Bond
            self.bonds[(wire_id, bond_id)] = Bond(self.db)
            bond_vals =  (wire_id, bond_id, bp_a[0], bp_a[1], bondalign_id)
            try:
                self.bonds[(wire_id, bond_id)].create_bond(bond_vals)
            except:
                self.bonds[(wire_id, bond_id)].update_bond(wire_id, bond_id, bond_vals)

            # Create the Bond Type
            self.bondtypes[(wiretype_id, bond_id)] = bondType(self.db)
            bondtype_vals = (wiretype_id, bond_id, 0, 1, 0.006, 0.35, 0, 0, 1, 0.05, 0, 0, 0, None, None)
            try:
                self.bondtypes[(wiretype_id, bond_id)].create_bondtype(bondtype_vals)
            except:
                self.bondtypes[(wiretype_id, bond_id)].update_bondtype(wiretype_id, bond_id, bondtype_vals)
            
        else:
            mach_bp_a = self.virt_point_to_mach_point(bp_a[0], bp_a[1], self.mach_or_x, self.mach_or_y)
            mach_bp_b = self.virt_point_to_mach_point(bp_b[0], bp_b[1], self.mach_or_x, self.mach_or_y)
            chip_pair = (chip_a, chip_b)

            # Find Wiretype ID; create if not there
            if (chip_pair not in self.wiretypes.keys()):
                wiretype_id = len(self.wiretypes)
                self.wiretypes[chip_pair] = wireType(self.db)              
                wiretype_vals = (wiretype_id, None, False, False, None, None, False, None, False, False, False)
                try:
                    self.wiretypes[chip_pair].create_wiretype(wiretype_vals)
                except:
                    self.wiretypes[chip_pair].update_wiretype(wiretype_id, wiretype_vals) 

            wiretype_id = self.wiretypes[chip_pair].vals[0]

            # Create new Wire
            wire_id = len(self.wires)
            self.wires[wire_id] = Wires(self.db)
            wire_vals = (wire_id, wiretype_id, True)
            try:
                self.wires[wire_id].create_wire(wire_vals)
            except:
                self.wires[wire_id].update_wire(wire_id, wiretype_id, wire_vals)

            # Create the Pattern, Bond Align, Bond, Bond Type, and Bond Align
            for i in range(0,2):
                match i:
                    case 0:
                        mach_bp = mach_bp_a
                    case 1:
                        mach_bp = mach_bp_b

                pattern_id = len(self.patterns)
                self.patterns[pattern_id] = Pattern(self.db)
                pattern_vals = (pattern_id, 50, 50, 100, 100, 500, 15, 15, None)
                try:
                    self.patterns[pattern_id].create_pattern(pattern_vals)
                except:
                    self.patterns[pattern_id].update_pattern(pattern_id, pattern_vals) 

                bondalign_id = len(self.bondaligns)
                self.bondaligns[bondalign_id] = bondAlign(self.db)
                bondalign_vals = (bondalign_id, 0, pattern_id, 0, 0)
                try:
                    self.bondaligns[bondalign_id].create_bondalign(bondalign_vals)
                except:
                    self.bondaligns[bondalign_id].update_bondalign(bondalign_id, bondalign_vals)

                bond_id = 1 + i
                self.bonds[(wire_id, bond_id)] = Bond(self.db)
                bond_vals =  (wire_id, bond_id, mach_bp[0], mach_bp[1], bondalign_id)
                try:
                    self.bonds[(wire_id, bond_id)].create_bond(bond_vals)
                except:
                    self.bonds[(wire_id, bond_id)].update_bond(wire_id, bond_id, bond_vals)

                self.bondtypes[(wiretype_id, bond_id)] = bondType(self.db)
                bondtype_vals = (wiretype_id, bond_id, chip_a, self.channel_id, 0.006, 0.02, 0, 0.03, None, None, None, None, None, 90, 0)
                try:
                    self.bondtypes[(wiretype_id, bond_id)].create_bondtype(bondtype_vals)
                except:
                    self.bondtypes[(wiretype_id, bond_id)].update_bondtype(wiretype_id, bond_id, bondtype_vals)

        print("Chips: ", self.chip_objs)
        print("Chip Aligns: ", self.chipaligns)
        print("Patterns: ", self.patterns)
        print("Channels: ", self.channels)
        print("Wiretypes: ", self.wiretypes)
        print("Wires: ", self.wires)
        print("Bond Aligns: ", self.bondaligns)
        print("Bond Types: ", self.bondtypes)
        print("Bonds: ", self.bonds)


db_fp = "C:\\Users\\kyleh\\Downloads\\KH_TEST_2.mdb"
csv_fp = "C:\\Users\\kyleh\\Downloads\\bp_input_v2.csv"

top = Top(db_fp, input_csv_file_path=csv_fp)
bp_a = top.chip_objs[1].bond_pad_centers[1]
bp_b = top.chip_objs[2].bond_pad_centers[1]
bp_c = top.chip_objs[1].bond_pad_centers[2]
bp_d = top.chip_objs[2].bond_pad_centers[2]
top.make_connection(chip_a=1, bp_a=bp_a, chip_b=2, bp_b=bp_b)
top.make_connection(chip_a=1, bp_a=bp_c, chip_b=2, bp_b=bp_d)


top.db.close()