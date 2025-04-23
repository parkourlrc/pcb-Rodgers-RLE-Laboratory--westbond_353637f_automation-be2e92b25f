"""
As part of the effort to automate the "Westbond MODEL 353637F Automatic Gantry Large Area, Triple - Convertible, Wire Bonder"
in the 5th-floor packaging lab in MIT.nano, this file allows users to query a GDSII file using another GDSII file and returns
any overlapping shapes/their points. It uses klayout 0.29.0.
"""
import klayout.db as pya

class gdsSearch():
    def __init__(self, queried_file_path, query_file_path):
        self.queried_file_path = queried_file_path
        self.query_file_path = query_file_path

        # Load the first GDSII file (the layout to be queried)
        self.queried_layout = pya.Layout()
        self.queried_layout.read(queried_file_path)

        # Load the second GDSII file (the query layout)
        self.query_layout = pya.Layout()
        self.query_layout.read(query_file_path)

        # Flatten the queried GDSII file
        self.flat_queried_layout_fp = self.flatten_cell(self.queried_layout, self.queried_file_path)
        self.flat_queried_layout = pya.Layout()
        self.flat_queried_layout.read(self.flat_queried_layout_fp) 


    def layout_info(self):
        print("------Layer 1------")
        for layer_info in self.queried_layout.layer_infos():
            print(f"Layer Index (in list): {self.queried_layout.layer_infos().index(layer_info)}, Layer Number: {layer_info.layer}, Data Type: {layer_info.datatype}, Layer Name: {layer_info.name}")

        print("------Layer 2------")
        for layer_info in self.query_layout.layer_infos():
            print(f"Layer Index (in list): {self.query_layout.layer_infos().index(layer_info)}, Layer Number: {layer_info.layer}, Data Type: {layer_info.datatype}, Layer Name: {layer_info.name}")    


    def klayout_dbu(self):
        '''
        Klayout Database Unit (dbu) represents the conversion factor between the units the GDSII is described with in Klayout (um) to their database representation.
        described_units = dbu * database_units
        '''
        return self.queried_layout.dbu


    def flatten_cell(self, input_layout, fp):
        def get_transform_tuple(trans):
            return (trans.mirror, trans.angle, (trans.disp.x, trans.disp.y))

        def flatten_cell_content(cell, target_cell, transform, visited, flattened_layout):
            transform_tuple = get_transform_tuple(transform)
            cell_key = (cell.name, transform_tuple)
            
            if cell_key in visited:
                # print(f"    Skipping visited cell: {cell.name} with transform: {transform_tuple}")
                return

            visited.add(cell_key)
            # print(f"\n=== Processing cell: {cell.name} ===")
            # print(f"Input transform - angle: {transform.angle}, mirror: {transform.mirror}, disp: ({transform.disp.x}, {transform.disp.y})")

            layout = cell.layout()
            layer_infos = layout.layer_infos()
            
            for layer_info in layer_infos:
                layer_index = layout.layer(layer_info)
                if layer_index != -1:
                    shapes_collection = cell.shapes(layer_index)
                    for shape in shapes_collection.each():
                        # print(f"\nShape transformation details:")
                        # print(f"    Layer: {layer_info.name}")
                        
                        # Get the shape's type and handle accordingly
                        if shape.is_box():
                            # Handle Box shapes
                            box = shape.box
                            # print(f"    Before (Box) - Box: {box.p1.x},{box.p1.y} to {box.p2.x},{box.p2.y}")
                            
                            # Create a new box with transformed coordinates
                            p1_trans = pya.Point(box.p1.x + transform.disp.x, box.p1.y + transform.disp.y)
                            p2_trans = pya.Point(box.p2.x + transform.disp.x, box.p2.y + transform.disp.y)
                            transformed_shape = pya.Box(p1_trans, p2_trans)
                            
                            # print(f"    After (Box) - Box: {transformed_shape.p1.x},{transformed_shape.p1.y} to {transformed_shape.p2.x},{transformed_shape.p2.y}")
                        elif shape.is_polygon():
                            # Handle Polygon shapes
                            polygon = shape.polygon
                            hull_points = list(polygon.each_point_hull())
                            # print(f"    Before (Polygon) - Points: {len(hull_points)} vertices")
                            # Create a new polygon with transformed points
                            transformed_points = []
                            for point in hull_points:
                                trans_x = point.x + transform.disp.x
                                trans_y = point.y + transform.disp.y
                                transformed_points.append(pya.Point(trans_x, trans_y))
                            
                            transformed_shape = pya.Polygon(transformed_points)
                            # print(f"    After (Polygon) - Points: {len(transformed_points)} vertices")
                        elif shape.is_path():
                            # Handle Path shapes
                            path = shape.path
                            path_points = list(path.each_point())
                            # print(f"    Before (Path) - Points: {len(path_points)} points")
                            
                            # Create a new path with transformed points
                            transformed_points = []
                            for point in path_points:
                                trans_x = point.x + transform.disp.x
                                trans_y = point.y + transform.disp.y
                                transformed_points.append(pya.Point(trans_x, trans_y))
                            
                            transformed_shape = pya.Path(transformed_points, path.width)
                            # print(f"    After (Path) - Points: {len(transformed_points)} points")
                        elif shape.is_text():
                            # Handle Text shapes
                            text = shape.text
                            # print(f"    Before (Text) - At: {text.x},{text.y}")
                            
                            # Create a new text with transformed position
                            trans_x = text.x + transform.disp.x
                            trans_y = text.y + transform.disp.y
                            transformed_shape = pya.Text(text.string, pya.Trans(trans_x, trans_y))
                            # print(f"    After (Text) - At: {trans_x},{trans_y}")
                        else:
                            # print(f"    Skipping unknown shape type")
                            continue
                        # print(f"    Applied transform - angle: {transform.angle}, mirror: {transform.mirror}, disp: ({transform.disp.x}, {transform.disp.y})")
                        
                        target_layer_index = target_cell.layout().layer(layer_info)
                        if target_layer_index != -1:
                            target_shapes = target_cell.shapes(target_layer_index)
                            if target_shapes is not None:
                                target_shapes.insert(transformed_shape)

            for inst in cell.each_inst():
                inst_cell = inst.cell
                inst_transform = inst.trans
                # print(f"\n--- Instance '{inst_cell.name}' details ---")
                # print(f"Instance transform - angle: {inst_transform.angle}, mirror: {inst_transform.mirror}, disp: ({inst_transform.disp.x}, {inst_transform.disp.y})")
                # print(f"Current transform - angle: {transform.angle}, mirror: {transform.mirror}, disp: ({transform.disp.x}, {transform.disp.y})")
                
                # Combine the transformations
                new_trans = pya.Trans(
                    transform.angle + inst_transform.angle,
                    transform.mirror ^ inst_transform.mirror,
                    pya.Vector(transform.disp.x + inst_transform.disp.x, transform.disp.y + inst_transform.disp.y)
                )
                
                # print(f"Combined transform - angle: {new_trans.angle}, mirror: {new_trans.mirror}, disp: ({new_trans.disp.x}, {new_trans.disp.y})")
                
                # Create a new visited set for each instance
                new_visited = set()
                flatten_cell_content(inst_cell, target_cell, new_trans, new_visited, flattened_layout)

        # Find the top cell
        top_cells = list(input_layout.top_cells())
        if not top_cells:
            print("Error: No cells found in the GDS file.")
            exit()
        elif len(top_cells) > 1:
            print("Warning: Multiple top cells found. Using the first one.")
            for i, cell in enumerate(top_cells):
                print(f"  {i+1}. {cell.name}")
        
        top_cell = top_cells[0]
        top_cell_name = top_cell.name
        # print(f"Using top cell: {top_cell_name}")

        # Create a new layout for the flattened result
        flattened_layout = pya.Layout()
        flattened_cell = flattened_layout.create_cell(f"FLATTENED_{top_cell_name}")

        # Flatten the top cell content
        visited = set()
        flatten_cell_content(top_cell, flattened_cell, pya.Trans(), visited, flattened_layout)

        dirs = fp.split("\\")
        output_gds = "\\".join(dirs[:-1]) + "\\" + f"FLATTENED_{dirs[-1]}"

        # Write the flattened layout to a new GDS file
        flattened_layout.write(output_gds)
        # print(f"Layout flattened to cell '{flattened_cell.name}' in '{output_gds}'")
        return output_gds


    def query_target(self):
        '''
        Searches a queried layout with a query layout. Returns a dictionary mapping tuples of points to their corresponding shape objects
        from the queried layout where there is an exact match with shapes in the query layout based on dimensions and orientation.
        '''
        shapes = {}
        
        # Get the top cell of each layout
        top_cell1 = self.flat_queried_layout.top_cell()
        top_cell2 = self.query_layout.top_cell()

        # Iterate through layers in queried_layout
        for layer1_info in self.flat_queried_layout.layer_infos():
            # Find matching layer in query_layout
            for layer2_info in self.query_layout.layer_infos():
                if (layer1_info.layer == layer2_info.layer) and (layer1_info.datatype == layer2_info.datatype):
                    idx1 = self.flat_queried_layout.layer_infos().index(layer1_info)
                    idx2 = self.query_layout.layer_infos().index(layer1_info)

                    # First, get all shapes from the query layout
                    query_shapes = []
                    for shape2 in top_cell2.shapes(idx2):
                        if shape2.layer_info.datatype != layer2_info.datatype:
                            continue

                        if shape2.is_polygon():
                            bbox2 = shape2.polygon.bbox()
                        elif shape2.is_box():
                            bbox2 = shape2.box.bbox()
                        else:
                            continue

                        width2 = bbox2.width()
                        height2 = bbox2.height()
                        center2 = bbox2.center()
                        query_shapes.append({
                            'shape': shape2,
                            'width': width2,
                            'height': height2,
                            'center': center2
                        })

                    # Then check each shape in the queried layout
                    for shape1 in top_cell1.shapes(idx1):
                        if shape1.layer_info.datatype != layer1_info.datatype:
                            continue
                            
                        # Get properties of the queried shape
                        if shape1.is_polygon():
                            bbox1 = shape1.polygon.bbox()
                        elif shape1.is_box():
                            bbox1 = shape1.box.bbox()
                        else:
                            continue

                        width1 = bbox1.width()
                        height1 = bbox1.height()
                        center1 = bbox1.center()
                        points1 = tuple([(bbox1.p1.x, bbox1.p1.y), (bbox1.p1.x, bbox1.p2.y), 
                                       (bbox1.p2.x, bbox1.p2.y), (bbox1.p2.x, bbox1.p1.y)])

                        # Check against each query shape
                        for query_shape in query_shapes:
                            # Check dimensions
                            if width1 == query_shape['width'] and height1 == query_shape['height']:
                                # Store the location of the match
                                shapes[points1] = {
                                    'shape': shape1,
                                    'center': (center1.x, center1.y),
                                    'width': width1,
                                    'height': height1
                                }
                                break
        
        return shapes



fp1 = "C:\\Users\\kyleh\\Downloads\\kh_practice_export_v2.gds"
# fp2 = "C:\\Users\\kyleh\\Downloads\\kh_intel22_ref_pad1_v0.gds"
# fp3 = "C:\\Users\\kyleh\\Downloads\\kh_intel22_ref_pad2_v0.gds"
fp2 = "C:\\Users\\kyleh\\Downloads\\kh_bond_pad_v0.gds"
search = gdsSearch(fp1, fp2)
# search.layout_info()
shapes = search.query_target()
print(shapes.values())

# # search = gdsSearch(fp1, fp3)
# # # print(search.klayout_dbu())
# # # search.layout_info()
# # print(search.query_target())