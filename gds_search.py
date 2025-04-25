"""
As part of the effort to automate the "Westbond MODEL 353637F Automatic Gantry Large Area, Triple - Convertible, Wire Bonder"
in the 5th-floor packaging lab in MIT.nano, this file allows users to query a GDSII file using another GDSII file and returns
any overlapping shapes/their points. It uses klayout 0.29.0.
"""
import klayout.db as pya

import time

class gdsSearch():
    def __init__(self, queried_file_path, query_file_path):
        self.queried_file_path = queried_file_path
        self.query_file_path = query_file_path

        # Load the query layout first
        self.query_layout = pya.Layout()
        self.query_layout.read(query_file_path)
        print(f"\nQuery layout DBU: {self.query_layout.dbu}")

        # Load the layout to be queried
        self.queried_layout = pya.Layout()
        self.queried_layout.read(queried_file_path)
        print(f"Target layout DBU: {self.queried_layout.dbu}")

        # Ensure both layouts use the same database units
        if self.query_layout.dbu != self.queried_layout.dbu:
            print(f"Warning: Different database units detected. Converting query layout to match target.")
            scale_factor = self.queried_layout.dbu / self.query_layout.dbu
            
            # Create a new layout with target's database units
            converted_layout = pya.Layout()
            converted_layout.dbu = self.queried_layout.dbu
            
            # Copy all layers
            for layer_info in self.query_layout.layer_infos():
                converted_layout.layer(layer_info)
            
            # Create a new top cell
            new_top = converted_layout.create_cell(self.query_layout.top_cell().name)
            
            # Copy with transformation to account for DBU difference
            new_top.copy_tree(self.query_layout.top_cell(), pya.Trans(pya.Point(0, 0)))
            
            # Replace the query layout
            self.query_layout = converted_layout

        # Cache query shapes and required layers
        self.query_shapes = None  # Will be cached on first use
        self.required_layers = set()  # Will be populated during caching

        # Results will be populated during flattening
        self.matches = {}

    def _debug_layout_info(self):
        """Print detailed information about both layouts"""
        print("\n=== Query Layout Info ===")
        query_top = self.query_layout.top_cell()
        print(f"Top cell: {query_top.name}")
        
        for layer_info in self.query_layout.layer_infos():
            layer_idx = self.query_layout.layer(layer_info)
            shape_count = len([s for s in query_top.shapes(layer_idx).each()])
            print(f"Layer {(layer_info.layer, layer_info.datatype)}: {shape_count} shapes")
            
            # Print details of each shape
            for shape in query_top.shapes(layer_idx).each():
                if shape.is_polygon() or shape.is_box():
                    bbox = shape.bbox()
                    print(f"  Shape: width={bbox.width()}, height={bbox.height()}, center={bbox.center()}")
        
        print("\n=== Target Layout Info ===")
        target_top = self.queried_layout.top_cell()
        print(f"Top cell: {target_top.name}")
        
        for layer_info in self.queried_layout.layer_infos():
            layer_idx = self.queried_layout.layer(layer_info)
            shape_count = len([s for s in target_top.shapes(layer_idx).each()])
            print(f"Layer {(layer_info.layer, layer_info.datatype)}: {shape_count} shapes")
            
            # Print a few example shapes
            for i, shape in enumerate(target_top.shapes(layer_idx).each()):
                if i >= 3:  # Only print first 3 shapes
                    break
                if shape.is_polygon() or shape.is_box():
                    bbox = shape.bbox()
                    print(f"  Shape: width={bbox.width()}, height={bbox.height()}, center={bbox.center()}")

    def _cache_query_shapes(self):
        """Cache query layout shapes and track required layers"""
        print("\n=== Query Pattern Details ===")
        
        # Flatten the query layout first
        flattened_query = self.flatten_cell(self.query_layout)
        top_cell = flattened_query.top_cell()
        
        query_shapes = {}
        largest_shape = None
        largest_area = 0
        largest_layer = None
        
        # First pass: collect all shapes by layer
        for layer_info in flattened_query.layer_infos():
            layer_key = (layer_info.layer, layer_info.datatype)
            layer_idx = flattened_query.layer(layer_info)
            
            shapes = []
            for shape in top_cell.shapes(layer_idx).each():
                if shape.is_polygon() or shape.is_box():
                    bbox = shape.bbox()
                    shape_data = {
                        'width': bbox.width(),
                        'height': bbox.height(),
                        'center': bbox.center(),
                        'layer': layer_key
                    }
                    shapes.append(shape_data)
                    print(f"Found shape on layer {layer_key}: {bbox.width()}x{bbox.height()} at {bbox.center()}")
                    
                    # Track the largest shape across all layers as reference
                    area = bbox.width() * bbox.height()
                    if area > largest_area:
                        largest_area = area
                        largest_shape = shape_data
                        largest_layer = layer_key
            
            if shapes:
                self.required_layers.add(layer_key)
                # Sort shapes by size for consistent ordering
                shapes.sort(key=lambda x: (x['width'] * x['height'], x['width'], x['height']), reverse=True)
                print(f"\nLayer {layer_key} has {len(shapes)} shapes:")
                for i, shape in enumerate(shapes):
                    print(f"  Shape {i}: {shape['width']}x{shape['height']} at {shape['center']}")
                query_shapes[layer_key] = shapes
        
        print(f"\nRequired layers: {self.required_layers}")
        
        # Calculate relative positions from the largest shape
        if largest_shape:
            print(f"\nUsing largest shape as reference (on layer {largest_layer})")
            for layer_key, layer_shapes in query_shapes.items():
                print(f"\nCalculating relative positions for layer {layer_key}:")
                for shape in layer_shapes:
                    shape['rel_x'] = shape['center'].x - largest_shape['center'].x
                    shape['rel_y'] = shape['center'].y - largest_shape['center'].y
                    print(f"  {shape['width']}x{shape['height']} at ({shape['rel_x']}, {shape['rel_y']})")
        
        return query_shapes

    def _check_instance_match(self, cell, trans):
        """Check if an instance matches the query pattern"""
        matches = []
        
        # Get all shapes in this instance with the current transformation
        instance_shapes = {}
        for layer_info in self.queried_layout.layer_infos():
            layer_key = (layer_info.layer, layer_info.datatype)
            layer_idx = self.queried_layout.layer(layer_info)
            
            shapes = []
            for shape in cell.shapes(layer_idx).each():
                if shape.is_polygon() or shape.is_box():
                    transformed_shape = shape.dup()
                    transformed_shape.transform(trans)
                    bbox = transformed_shape.bbox()
                    shapes.append({
                        'width': bbox.width(),
                        'height': bbox.height(),
                        'center': bbox.center()
                    })
            
            if shapes:
                # Sort shapes by size
                shapes.sort(key=lambda x: x['width'] * x['height'], reverse=True)
                instance_shapes[layer_key] = shapes
                print(f"Found {len(shapes)} shapes in cell {cell.name} on layer {layer_key}")
        
        # For each layer in query pattern
        for layer_key, query_shapes in self.query_shapes.items():
            if layer_key not in instance_shapes:
                continue
            
            target_shapes = instance_shapes[layer_key]
            
            # Try each shape as potential reference
            for ref_idx, ref_shape in enumerate(target_shapes):
                print(f"\nTrying shape {ref_idx + 1} as reference: {ref_shape['width']}x{ref_shape['height']}")
                
                # Get reference shape from query pattern
                query_ref = query_shapes[0]  # Already sorted by size
                
                # Check if dimensions match exactly
                if (abs(ref_shape['width'] - query_ref['width']) > 1 or 
                    abs(ref_shape['height'] - query_ref['height']) > 1):
                    continue
                
                # Try different rotations
                for angle in [0, 90, 180, 270]:
                    matched_shapes = [ref_shape]
                    pattern_matched = True
                    remaining_shapes = [s for s in target_shapes if s != ref_shape]
                    
                    # Try to match each query shape
                    for query_shape in query_shapes[1:]:
                        found_match = False
                        
                        # Expected position relative to reference
                        expected_x = query_shape['rel_x']
                        expected_y = query_shape['rel_y']
                        
                        # Transform expected position based on rotation
                        if angle == 90:
                            expected_x, expected_y = -expected_y, expected_x
                        elif angle == 180:
                            expected_x, expected_y = -expected_x, -expected_y
                        elif angle == 270:
                            expected_x, expected_y = expected_y, -expected_x
                        
                        # Try each remaining shape
                        for shape in remaining_shapes:
                            # Check dimensions match exactly
                            if (abs(shape['width'] - query_shape['width']) > 1 or 
                                abs(shape['height'] - query_shape['height']) > 1):
                                continue
                            
                            # Calculate relative position
                            rel_x = shape['center'].x - ref_shape['center'].x
                            rel_y = shape['center'].y - ref_shape['center'].y
                            
                            # Check if position matches
                            if (abs(rel_x - expected_x) < 1 and abs(rel_y - expected_y) < 1):
                                matched_shapes.append(shape)
                                remaining_shapes.remove(shape)
                                found_match = True
                                break
                        
                        if not found_match:
                            pattern_matched = False
                            break
                    
                    if pattern_matched:
                        print(f"Found match at {ref_shape['center']} with rotation {angle}")
                        matches.append({
                            'center': ref_shape['center'],
                            'rotation': angle
                        })
        
        return matches

    def check_pattern_at_point(self, shapes_by_layer, ref_point, rotation):
        """Check if pattern exists at given reference point with rotation"""
        print(f"\nChecking pattern at {ref_point} with rotation {rotation}°")
        
        # First verify we have all required layers
        missing_layers = self.required_layers - set(shapes_by_layer.keys())
        if missing_layers:
            print(f"Missing required layers: {missing_layers}")
            return False
        
        # Track used shapes to avoid double-counting
        used_shapes = {layer: set() for layer in self.required_layers}
        
        # Store matched shapes for relative position verification
        matched_shapes = []
        
        # Get reference shape dimensions and position
        ref_layer = next(iter(self.query_shapes))  # First layer
        ref_query_shape = self.query_shapes[ref_layer][0]  # First shape
        
        # Track pattern extent
        min_x = float('inf')
        max_x = float('-inf')
        min_y = float('inf')
        max_y = float('-inf')
        
        # Check each layer in order
        for layer_key in sorted(self.required_layers):
            query_shapes = self.query_shapes[layer_key]
            target_shapes = shapes_by_layer[layer_key]
            print(f"Checking layer {layer_key}")
            
            # Try to find all shapes in this layer
            for i, query_shape in enumerate(query_shapes):
                # Calculate expected position and dimensions based on rotation
                if rotation == 0:
                    expected_x = ref_point.x + query_shape['rel_x']
                    expected_y = ref_point.y + query_shape['rel_y']
                    expected_width = query_shape['width']
                    expected_height = query_shape['height']
                elif rotation == 90:
                    expected_x = ref_point.x - query_shape['rel_y']
                    expected_y = ref_point.y + query_shape['rel_x']
                    expected_width = query_shape['height']
                    expected_height = query_shape['width']
                else:  # We only allow 0° and 90° rotations
                    return False
                
                expected_center = pya.Point(expected_x, expected_y)
                print(f"  Looking for shape {i} on layer {layer_key}:")
                print(f"    Expected: {expected_width}x{expected_height} at {expected_center}")
                
                # Look for matching shape with strict tolerance
                found_match = False
                tolerance = 1  # Strict tolerance
                
                for idx, target_shape in enumerate(target_shapes):
                    if idx in used_shapes[layer_key]:
                        continue
                    
                    # Check dimensions exactly
                    width_matches = abs(target_shape['width'] - expected_width) <= tolerance
                    height_matches = abs(target_shape['height'] - expected_height) <= tolerance
                    
                    # Check position exactly
                    pos_matches = (
                        abs(target_shape['center'].x - expected_center.x) <= tolerance and
                        abs(target_shape['center'].y - expected_center.y) <= tolerance
                    )
                    
                    if width_matches and height_matches and pos_matches:
                        found_match = True
                        used_shapes[layer_key].add(idx)
                        
                        # Update pattern extent
                        shape_left = target_shape['center'].x - target_shape['width'] // 2
                        shape_right = target_shape['center'].x + target_shape['width'] // 2
                        shape_bottom = target_shape['center'].y - target_shape['height'] // 2
                        shape_top = target_shape['center'].y + target_shape['height'] // 2
                        
                        min_x = min(min_x, shape_left)
                        max_x = max(max_x, shape_right)
                        min_y = min(min_y, shape_bottom)
                        max_y = max(max_y, shape_top)
                        
                        matched_shapes.append({
                            'center': target_shape['center'],
                            'width': target_shape['width'],
                            'height': target_shape['height'],
                            'layer': layer_key
                        })
                        print(f"    Found match: {target_shape['width']}x{target_shape['height']} at {target_shape['center']}")
                        break
                
                if not found_match:
                    print(f"    No match found")
                    return False
            
            print(f"  All shapes matched on layer {layer_key}")
        
        # Calculate true pattern center from extent
        pattern_center = pya.Point(
            (min_x + max_x) // 2,
            (min_y + max_y) // 2
        )
        
        # Return the pattern center and rotation
        return {'center': pattern_center, 'rotation': rotation}

    def query_target(self):
        """Query target layout for matching shapes"""
        matches = []
        print("\n=== Target Layout Search ===")
        
        # Cache query shapes if not already cached
        if self.query_shapes is None:
            self.query_shapes = self._cache_query_shapes()
        
        # Flatten the target layout
        flattened_target = self.flatten_cell(self.queried_layout)
        top_cell = flattened_target.top_cell()
        
        # Collect all shapes by layer
        all_shapes_by_layer = {}
        for layer_key in self.required_layers:
            layer_info = pya.LayerInfo(layer_key[0], layer_key[1])
            layer_idx = flattened_target.layer(layer_info)
            shapes = []
            
            # Process all shapes in the flattened layout
            for shape in top_cell.shapes(layer_idx).each():
                if shape.is_polygon() or shape.is_box():
                    bbox = shape.bbox()
                    shapes.append({
                        'width': bbox.width(),
                        'height': bbox.height(),
                        'center': bbox.center(),
                        'layer': layer_key
                    })
            
            if shapes:
                all_shapes_by_layer[layer_key] = shapes
                print(f"Found {len(shapes)} shapes on layer {layer_key}")
        
        # Try each shape as a potential reference point
        for layer_key, query_shapes in self.query_shapes.items():
            if layer_key not in all_shapes_by_layer:
                continue
                
            target_shapes = all_shapes_by_layer[layer_key]
            ref_shape = query_shapes[0]  # First shape in each layer
            
            for target_shape in target_shapes:
                # Try only 0° and 90° rotations
                for rotation in [0, 90]:
                    # Check if dimensions match for this rotation
                    tolerance = 1  # Strict tolerance
                    if rotation == 0:
                        width_ok = abs(target_shape['width'] - ref_shape['width']) <= tolerance
                        height_ok = abs(target_shape['height'] - ref_shape['height']) <= tolerance
                    else:  # rotation == 90
                        width_ok = abs(target_shape['width'] - ref_shape['height']) <= tolerance
                        height_ok = abs(target_shape['height'] - ref_shape['width']) <= tolerance
                    
                    if not (width_ok and height_ok):
                        continue
                    
                    # Check if complete pattern exists at this point
                    result = self.check_pattern_at_point(all_shapes_by_layer, target_shape['center'], rotation)
                    if result:
                        # Only add if not already found at this location
                        if not any(
                            abs(m['center'].x - result['center'].x) <= tolerance and
                            abs(m['center'].y - result['center'].y) <= tolerance
                            for m in matches
                        ):
                            matches.append(result)
                            print(f"Found complete match at {result['center']} with rotation {rotation}°")
        
        # Sort matches by position
        matches.sort(key=lambda m: (m['center'].y, m['center'].x))
        return matches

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


    def flatten_cell(self, input_layout):
        # Find the top cell
        top_cells = list(input_layout.top_cells())
        if not top_cells:
            print("Error: No cells found in the GDS file.")
            exit()
        elif len(top_cells) > 1:
            print("Warning: Multiple top cells found. Using the first one.")
        
        top_cell = top_cells[0]

        # Create a new layout for the flattened result
        flattened_layout = pya.Layout()
        
        # Set the DBU of the flattened layout to match the input layout
        flattened_layout.dbu = input_layout.dbu  # Ensure DBU matches the original layout

        # Copy all layers from input layout to flattened layout
        for layer_info in input_layout.layer_infos():
            flattened_layout.layer(layer_info)

        # Create a single target cell and copy+flatten in one step
        flattened_cell = flattened_layout.create_cell(f"FLATTENED_{top_cell.name}")
        flattened_cell.copy_tree(top_cell)
        flattened_cell.flatten(True)

        return flattened_layout



# fp1 = "C:\\Users\\kyleh\\Downloads\\kh_practice_export_v2.gds"
# fp2 = "C:\\Users\\kyleh\\Downloads\\kh_intel22_ref_pad1_v0.gds"
# fp3 = "C:\\Users\\kyleh\\Downloads\\kh_intel22_ref_pad2_v0.gds"
# fp2 = "C:\\Users\\kyleh\\Downloads\\kh_bond_pad_v0.gds"

fp1= "C:\\Users\\kyleh\\Downloads\\8suw22y_tma2_0a_v_EDIT_1.gds"
fp2 = "C:\\Users\\kyleh\\Downloads\\c4bx85mgb.gds"
search = gdsSearch(fp1, fp2)
# search.layout_info()
matches = search.query_target()
print(f"Found {len(matches)} matches")
for match in matches:
    print(f"Match at {match['center']} with rotation {match['rotation']} degrees")

# # search = gdsSearch(fp1, fp3)
# # # print(search.klayout_dbu())
# # # search.layout_info()
# # print(search.query_target())