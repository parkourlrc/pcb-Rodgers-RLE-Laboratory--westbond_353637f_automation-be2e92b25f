from db_access import dBAccess
from ref_coord import refCoord
from chip_obj import Chip

# class syncChipsImage(refCoord, dBAccess):
#     def __init__(self, db_file_path, top_level_file_path, chips_dict):
#         self.db = dBAccess(db_file_path)

#         self.chip_fp_dict = chips_dict
#         self.top_level_file_path = top_level_file_path
#         self.chip_objs = {}

#         for chip in self.chip_fp_dict.keys():
#             self.chip_objs[chip] = Chip(self.db, self.chip_fp_dict[chip]["gds"], self.chip_fp_dict[chip]["ref"], self.chip_fp_dict[chip]["bp"])

#         self.chip0 = self.chip_objs[0]
#         self.virt_gl_or_x, self.virt_gl_or_y = self.chip0.virt_or_x, self.chip0.virt_or_y

#         self.wiretypes = {}
#         self.define_wiretypes()

#         self.overlay_chips()


from klayout import db
from klayout import lay

input_file = "C:\\Users\\kyleh\\Downloads\\kh_intel22_ref_pad3_v0.gds"
layout = db.Layout()
layout.read(input_file)
layout_view = lay.LayoutView()
layout_view.set_config("background-color", "#FFFFFF")
layout_view.set_config("grid-visible", "false")
layout_view.show_layout(layout, False)
layout_view.max_hier()
top_cell = layout.top_cell()
layout_view.active_cellview().cell = top_cell
for lyp in layout_view.each_layer():
    if lyp.layer_index() == 1:
        lyp.fill_color = 4294967295  
        lyp.frame_color = 4294967295  
        lyp.dither_pattern = 0
        lyp.transparent = True
    if lyp.layer_index() == 0:
        lyp.fill_color = 4279966491  
        lyp.frame_color = 4279966491  
        lyp.dither_pattern = 0
        lyp.transparent = True
box = top_cell.bbox()
print(box.width()//100, box.height()//100)
layout_view.save_image_with_options("C:\\Users\\kyleh\\Downloads\\test.png", box.width()//100, box.height()//100)



import cv2
import numpy as np
import os
import logging

# Setup logging
logging.basicConfig(
    level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s'
)

# --- OpenCV Template Matching Function ---
def find_template_in_image(search_image_path, template_image_path, threshold=0.8):
    """
    Finds occurrences of a template image within a search image using template matching.

    Args:
        search_image_path (str): Path to the larger image to search within.
        template_image_path (str): Path to the smaller template image (PNG).
        threshold (float): The correlation coefficient threshold to consider a match.

    Returns:
        tuple: A tuple containing:
               - list: A list of (x, y) tuples representing the top-left corners of matches
                       that exceed the threshold.
               - tuple: The dimensions (width, height) of the template image.
    """
    try:
        logging.info(f"Loading search image: {search_image_path}")
        search_image = cv2.imread(search_image_path, cv2.IMREAD_GRAYSCALE) # Load as grayscale

        logging.info(f"Loading template image: {template_image_path}")
        template_image = cv2.imread(template_image_path, cv2.IMREAD_GRAYSCALE) # Load as grayscale

        if search_image is None:
            logging.error(f"Error: Could not load search image from '{search_image_path}'")
            return [], (0,0)
        if template_image is None:
            logging.error(f"Error: Could not load template image from '{template_image_path}'")
            return [], (0,0)

        # Ensure images are grayscale (matchTemplate works best with single channel)
        # Although loaded as GRAYSCALE, an extra check is safe
        if len(search_image.shape) == 3:
             search_image = cv2.cvtColor(search_image, cv2.COLOR_BGR2GRAY)
        if len(template_image.shape) == 3:
             template_image = cv2.cvtColor(template_image, cv2.COLOR_BGR2GRAY)


        # Get dimensions of the template
        w, h = template_image.shape[::-1] # shape is (height, width), we need (width, height)

        if w <= 0 or h <= 0:
             logging.warning("Template image has zero or negative dimensions.")
             return [], (0,0)
        if search_image.shape[0] < h or search_image.shape[1] < w:
             logging.warning("Search image is smaller than template image. Template matching is not possible.")
             return [], (0,0)


        # Perform template matching
        # TM_CCOEFF_NORMED is generally a robust method
        logging.info("Performing template matching...")
        result = cv2.matchTemplate(search_image, template_image, cv2.TM_CCOEFF_NORMED)
        logging.info("Template matching complete.")

        # Find locations where the match exceeds the threshold
        # np.where returns a tuple of arrays (y_coords, x_coords)
        locations = np.where(result >= threshold)

        # Zip coordinates and reverse to get (x, y) tuples
        match_locations = list(zip(*locations[::-1]))

        logging.info(f"Found {len(match_locations)} potential matches with threshold {threshold}")

        # Optional: Non-Maximum Suppression to filter overlapping matches
        # Requires converting locations to a list of rectangles and applying cv2.dnn.NMSBoxes
        # This can be added if you get many overlapping detection boxes for the same feature.
        # For simplicity here, we'll work with the raw matches, assuming find_closest_match handles proximity.

        return match_locations, (w, h)

    except FileNotFoundError:
        logging.error(f"Error loading image file(s) for template matching.")
        return [], (0,0)
    except Exception as e:
        logging.error(f"An error occurred during template matching with OpenCV: {e}", exc_info=True)
        return [], (0,0)


# --- Helper function to find closest match ---
def find_closest_match(match_locations, expected_pos, max_distance=50):
    """
    Finds the match location closest to an expected position within a maximum distance.

    Args:
        match_locations (list): A list of (x, y) tuples of template match top-left corners.
        expected_pos (tuple): The expected (x, y) pixel position.
        max_distance (float): The maximum allowed distance between the match and expected position.

    Returns:
        tuple or None: The (x, y) tuple of the closest match location, or None if no match
                       is found within the maximum distance.
    """
    closest_match = None
    min_dist = float('inf')
    logging.info(f"Searching for closest match to expected position {expected_pos} within {max_distance} pixels.")
    for (x, y) in match_locations:
        dist = np.sqrt((x - expected_pos[0])**2 + (y - expected_pos[1])**2)
        if dist < min_dist and dist < max_distance:
            min_dist = dist
            closest_match = (x, y)

    if closest_match:
        logging.info(f"Found closest match at {closest_match} (Distance: {min_dist:.2f} px)")
    else:
        logging.warning("No match found within the specified maximum distance.")

    return closest_match


# --- Main execution ---
if __name__ == '__main__':
    # --- Configuration ---
    SEARCH_IMAGE_FILE = 'large_chip_image.png' # <<< REPLACE with the path to your large search image
    TEMPLATE_IMAGE_FILE = 'small_template_pad.png' # <<< REPLACE with the path to your small PNG template image

    # You need to determine the approximate pixel locations for your reference pads
    # in the SEARCH_IMAGE_FILE. These would likely come from your layout
    # scaled to the image resolution, or estimated manually.
    EXPECTED_CHIP0_POS_PX = (500, 600)      # <<< REPLACE with approximate (x, y) pixel position of Chip 0 pad
    EXPECTED_OTHER_CHIP_POS_PX = (1500, 1600) # <<< REPLACE with approximate (x, y) pixel position of Other Chip pad

    TEMPLATE_MATCH_THRESHOLD = 0.85          # Correlation threshold (adjust as needed, 0.8 to 0.95 is common)
    MAX_MATCH_DISTANCE = 100                 # Maximum distance in pixels from expected position to consider a match


    logging.info("--- Starting Image Search and Alignment ---")

    # --- Step 1 & 2: Search image for small template using cv2.matchTemplate ---
    # The template is already a PNG, so no conversion needed.
    logging.info(f"Searching for template '{TEMPLATE_IMAGE_FILE}' in search image '{SEARCH_IMAGE_FILE}'")
    found_matches, template_dims = find_template_in_image(
        SEARCH_IMAGE_FILE,
        TEMPLATE_IMAGE_FILE,
        threshold=TEMPLATE_MATCH_THRESHOLD
    )

    if not found_matches:
        logging.error("No matches found for the template in the search image. Cannot proceed with alignment.")
        exit()

    logging.info(f"Template dimensions: {template_dims} px")

    # --- Step 3: Identify Chip 0 and Other Chip pads from matches ---
    logging.info("--- Step 3: Identifying Chip Pads ---")

    # Find the match location closest to the expected position for Chip 0
    chip0_pad_location_px = find_closest_match(found_matches, EXPECTED_CHIP0_POS_PX, MAX_MATCH_DISTANCE)

    # Find the match location closest to the expected position for the Other Chip
    other_chip_pad_location_px = find_closest_match(found_matches, EXPECTED_OTHER_CHIP_POS_PX, MAX_MATCH_DISTANCE)

    if not chip0_pad_location_px:
        logging.error(f"Chip 0 pad location not identified from matches based on expected position {EXPECTED_CHIP0_POS_PX} and max distance {MAX_MATCH_DISTANCE}. Cannot proceed.")
        exit()

    if not other_chip_pad_location_px:
        logging.error(f"Other Chip pad location not identified from matches based on expected position {EXPECTED_OTHER_CHIP_POS_PX} and max distance {MAX_MATCH_DISTANCE}. Cannot proceed.")
        exit()

    logging.info(f"Identified Chip 0 Pad at pixel location (top-left corner of match): {chip0_pad_location_px}")
    logging.info(f"Identified Other Chip Pad at pixel location (top-left corner of match): {other_chip_pad_location_px}")


    # --- Step 4: Calculate Global Shift and Rotation ---

    # Calculate the translational shift (in pixels) of the "Other Chip" pad relative to the "Chip 0" pad.
    # This is the vector from the Chip 0 pad location to the Other Chip pad location.
    pixel_shift_x = other_chip_pad_location_px[0] - chip0_pad_location_px[0]
    pixel_shift_y = other_chip_pad_location_px[1] - chip0_pad_location_px[1]

    logging.info(f"Calculated Pixel Shift (Other Chip relative to Chip 0): ({pixel_shift_x} px, {pixel_shift_y} px)")

    # --- Rotation Calculation ---
    # IMPORTANT: cv2.matchTemplate finds the best translational match regardless of rotation.
    # It DOES NOT calculate the rotation angle.
    # To find the rotation, you need more advanced techniques:
    # 1. Feature Detection and Matching (e.g., SIFT, ORB, matching keypoints and calculating a transformation matrix)
    # 2. Using a template matching method that specifically handles rotation (less common and often slower than feature matching)
    # 3. If your pads have distinctive asymmetrical features, you can analyze those features after finding the pad location.

    logging.warning("\n--- IMPORTANT NOTE ON ROTATION ---")
    logging.warning("Simple template matching (cv2.matchTemplate) finds translational shift only.")
    logging.warning("It DOES NOT calculate the rotation angle between the template and the matched area.")
    logging.warning("To calculate rotation, you will need to implement feature detection and matching (e.g., using OpenCV's SIFT or ORB features) or another image registration technique.")
    logging.warning("----------------------------------\n")

    # You would need to implement rotation calculation here using a different method if required.
    rotation_degrees = 0 # Placeholder: Assume no rotation or calculated separately.

    # --- Using Shift and Rotation ---
    # The calculated pixel_shift_x and pixel_shift_y represent the translation needed
    # to move a feature at the Chip 0 pad location to the Other Chip pad location
    # in the search image.

    # To use this for aligning GDS layouts, you would:
    # 1. Determine the real-world scale of your search image (e.g., how many microns per pixel).
    #    This depends on your imaging setup.
    # 2. Convert the pixel_shift (and rotation, if calculated) to your GDS layout's DBU units.
    # 3. Apply this transformation to the relevant parts of your GDS layout using a library like klayout.db or gdspy.


    logging.info("--- Image Search and Alignment Calculation Complete ---")
    logging.info("Translational shift calculated.")
    logging.info("Rotation calculation requires additional steps (e.g., feature matching).")