"""
As part of the effort to automate the "Westbond MODEL 353637F Automatic Gantry Large Area, Triple - Convertible, Wire Bonder"
in the 5th-floor packaging lab in MIT.nano, this chip object file serves to create a datatype object for each chip with the
appropriate information stored.
"""
from math import cos, sin, asin

from ref_coord import refCoord
from db_access import dBAccess

class Chip(refCoord, dBAccess):
    # define chip based on imported gds, store origin created by reference pad
    def __init__(self, db, chip_file_path=None, ref_file_path=None, bp_file_path=None, input_vals=None):
        '''
        input_vals = {"bond_pad_centers":{...}, "shifts":(x,y), "rotation":theta (rad), "origin":(x,y), "initial_vals":(...)}
        '''
        # Load all file paths
        self.chip_file_path = chip_file_path
        self.ref_file_path = ref_file_path
        self.bp_file_path = bp_file_path

        self.db = db

        if input_vals:
            self.csv_check = True
        else:
            self.csv_check = False


        if self.csv_check:
            self.virt_or_x, self.virt_or_y = input_vals["origin"][0], input_vals["origin"][1]

            self.bond_pad_centers = input_vals["bond_pad_centers"]

            self.x_shift, self.y_shift = input_vals["shifts"][0], input_vals["shifts"][1]
            self.theta_rot = input_vals["rotation"]

            self.vals = input_vals["initial_vals"]
        else:
            # Initialize the reference coordinate system object   
            self.ref_coord = refCoord(self.chip_file_path, self.ref_file_path)
            _, _, self.virt_or_x, self.virt_or_y = self.ref_coord.def_virt_origin()

            # Initialize the bond pad search object
            self.bond_pad_search = refCoord(self.chip_file_path, self.bp_file_path)

            self.bond_pad_centers = {}

            self.x_shift, self.y_shift = 0, 0
            self.theta_rot = 0

            self.vals = (None, None, None, None, None, None, False, False, False)


    def rotated_pos(self, x, y, theta_rot):
        x_n, y_n = (0,0)
        if (x,y) != (0,0):
            r = (x**2 + y**2)**(1/2)
            theta = asin(y/r)
            x_n = r * cos(theta_rot + theta)
            y_n = r * sin(theta_rot + theta)
        return x_n, y_n


    def bond_pad_center_locations(self):
        '''
        Returns a dictionary mapping bond pads as integers to their center locations as tuples of (x, y) coordinates
        in the chip's virtual, NOT original flattened GDS, coordinate system.
        '''
        if not self.csv_check:
            bp_matches = self.bond_pad_search.query_target()

            for ind in bp_matches.keys():
                center_x, center_y = bp_matches[ind]["center"]
                virt_center_x, virt_center_y = self.ref_coord.gds_point_to_virt_point(self.virt_or_x, self.virt_or_y, center_x, center_y)
                rot_x, rot_y = self.rotated_pos(virt_center_x, virt_center_y, self.theta_rot)
                self.bond_pad_centers[ind] = (rot_x + self.x_shift, rot_y + self.y_shift)
        else:
            for ind in self.bond_pad_centers.keys():
                center_x, center_y = self.bond_pad_centers[ind]
                virt_center_x, virt_center_y = center_x - self.virt_or_x, center_y - self.virt_or_y
                rot_x, rot_y = self.rotated_pos(virt_center_x, virt_center_y, self.theta_rot)
                self.bond_pad_centers[ind] = (rot_x + self.x_shift, rot_y + self.y_shift)
                

    def delete_chip(self, chip_id):
        '''
        Deletes the chip information from the database.
        '''
        self.vals = (None, None, None, None, None, None, False, False, False)
        self.db.delete_row("Chips", row_val1=chip_id)


    def create_chip(self, chip_id, vals):
        '''
        Creates a new chip information entry in the database.

        updated_vals is a tuple of the form (chip_id (int), description (str), surface (float), xcorrect (float), ycorrect (float), errangle (float), nox (bool), noy (bool), skipalign (bool))
        ex: (chip_id, None, surface, xcorrect, ycorrect, errangle, False, False, False)
        '''
        self.vals = vals
        self.db.insert_row("Chips", vals, row_val1=chip_id)


    def update_chip(self, chip_id, updated_vals, column=None):
        '''
        Updates the chip information in the database.

        column determines if a specific cell at the column is being updated or if the entire row is being updated
        
        updated_vals is a tuple of the form (chip_id (int), description (str), surface (float), xcorrect (float), ycorrect (float), errangle (float), nox (bool), noy (bool), skipalign (bool))
        ex: (chip_id, None, surface, xcorrect, ycorrect, errangle, False, False, False)
        '''
        if column:
            match column:
                case "description":
                    self.vals[1] = updated_vals[0]
                case "surface":
                    self.vals[2] = updated_vals[0]
                case "xcorrect":
                    self.vals[3] = updated_vals[0]
                case "ycorrect":
                    self.vals[4] = updated_vals[0]
                case "errangle":
                    self.vals[5] = updated_vals[0]
            self.db.update_cell("Chips", column, updated_vals[0], row_val1=chip_id)
        else:
            self.db.update_row("Chips", updated_vals, row_val1=chip_id)
