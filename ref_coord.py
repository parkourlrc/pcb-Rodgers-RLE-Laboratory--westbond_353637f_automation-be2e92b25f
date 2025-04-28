"""
As part of the effort to automate the "Westbond MODEL 353637F Automatic Gantry Large Area, Triple - Convertible, Wire Bonder"
in the 5th-floor packaging lab in MIT.nano, this reference chip file serves to act as a translator between reference chip
coordinates and machine-readable coordinates (mils).
"""
from gds_search import gdsSearch

class refCoord(gdsSearch):
    def __init__(self, chip_file_path, ref_file_path):
        self.chip_file_path = chip_file_path
        self.ref_file_path = ref_file_path

        super().__init__(self.chip_file_path, self.ref_file_path)


    def def_virt_origin(self):
        '''
        Returns the top rightmost shape and its top rightmost corner points describing the reference pad in dbu. 
        Works for both polygons and boxes.
        '''
        matches = super().query_target()
        boundary_points = matches[1]['extent']
        min_x, max_x, min_y, max_y = boundary_points['min_x'], boundary_points['max_x'], boundary_points['min_y'], boundary_points['max_y']

        # gl_x = 0
        # gl_y = 0
        # top_shape = None

        # for shape in shapes:
        #     for point_pair in shapes[shape]:
        #         if point_pair[0] >= gl_x and point_pair[1] >= gl_y:
        #             gl_x = point_pair[0]
        #             gl_y = point_pair[1]
        #             top_shape = shape

        return min_x, min_y, max_x, max_y


    def gds_point_to_virt_point(self, virt_x_or, virt_y_or, gds_x, gds_y):
        '''
        Converts a point defined on the gds file's reference coordinate system (dbu) to a point on the virtual coordinate
        system (dbu).
        '''
        virt_x = gds_x - virt_x_or
        virt_y = gds_y - virt_y_or
        return virt_x, virt_y


    def virt_point_to_mach_point(self, virt_x, virt_y):
        '''
        Converts a virtual x, y pair (in the coordinate system defined by the virtual origin defined by the reference 
        pad in the queried gds file) to a machine x, y pair (in the machine coordinate system).

        Input:
        virt_x, virt_y (dbu)
        Output:
        mach_x, mach_y (mils)
        '''
        # convert from dbu to um
        dbu_conv = super().klayout_dbu()
        int_x = dbu_conv * virt_x
        int_y = dbu_conv * virt_y

        #convert from um to mils
        int_x = self.um_to_mils(int_x)
        int_y = self.um_to_mils(int_y)

        # apply virt to mach origin shift
        mach_x_or, mach_y_or = (0,0) # defined as pair at top rightmost corner of reference pad, in mils
        mach_x = int_x + mach_x_or
        mach_y = int_y + mach_y_or

        return mach_x, mach_y
    

    def mils_to_um(self, mils):
        """Converts mils (thousandths of an inch) to micrometers (um)."""
        um = mils * 25.4
        return um


    def um_to_mils(self, um):
        """Converts micrometers (um) to mils (thousandths of an inch)."""
        mils = um / 25.4
        return mils


# fp1 = "C:\\Users\\kyleh\\Downloads\\kh_practice_export_v0.gds"
# fp2 = "C:\\Users\\kyleh\\Downloads\\kh_intel22_ref_pad1_v0.gds"
# r = refCoord(fp1, fp2)
# _, _, or_x, or_y = r.def_virt_origin()
# print("origin: ", or_x, or_y)
# x, y = r.gds_point_to_virt_point(or_x, or_y, 114420, 113840)
# print("virt: ", x, y)
# print(r.virt_point_to_mach_point(x,y))