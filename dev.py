# we are going to parse a text file for an HMS basin and get all the subbasins and their Canvas X, Y coordinates along with the downstream junction's name.
# Then get the downstream junction's Canvas X, Y coordinates.
# Then update the subbasin's Canvas X, Y coordinates to be the Canvas X, Y coordinates of the downstream junction plus a small offset.
# Then output an updated text file with the new coordinates.

# %%
# open the basin text file
with open('Ark_Tribs_Existing.basin', 'r') as file:
    lines = file.readlines()
# lines = [line.strip() for line in lines if line.strip()]  # Remove empty lines
# %%
lines
# %%
# iterate through the lines and find the subbasins and their coordinates 
# a subbasin line starts with 'Subbasin:'  and will end with End:
# so lets start by finding the index range of each subbasin by creating a dictionary of subbasin names and their index ranges
subbasin_ranges = {}
start_index = None
for i, line in enumerate(lines):
    if line.startswith('Subbasin:'):
        subbasin_name = line.split(':')[1].strip()
        start_index = i
    elif line.startswith('End:') and start_index is not None:
        subbasin_ranges[subbasin_name] = {"range": (start_index, i)}
        subbasin_ranges[subbasin_name]["orig_coordinates"] = {"x": None, "y": None}
        subbasin_ranges[subbasin_name]["downstream"] = None
        start_index = None
subbasin_ranges
# %%
# now we can iterate through the subbasin ranges and get the coordinates and downstream junction's name
# coordinates will be labeled as 'Canvas X:' and 'Canvas Y:'
# downstream junction's name will be labeled as 'Downstream:'
for subbasin_name, info in subbasin_ranges.items():
    start, end = info["range"]
    for line in lines[start:end + 1]:
        if line.startswith('     Canvas X:'):
            info["orig_coordinates"]["x"] = float(line.split(':')[1].strip())
        elif line.startswith('     Canvas Y:'):
            info["orig_coordinates"]["y"] = float(line.split(':')[1].strip())
        elif line.startswith('     Downstream:'):
            info["downstream"] = line.split(':')[1].strip()
subbasin_ranges

# %%
# now we can get the downstream junction's Canvas X, Y coordinates
# we will create a dictionary of junctions and their coordinates
junctions = {}
# iterate through the lines and find the junctions
# a junction line starts with 'Junction:' and will end with End:
for i, line in enumerate(lines):
    if line.startswith('Junction:'):
        junction_name = line.split(':')[1].strip()
        start_index = i
    elif line.startswith('End:') and start_index is not None:
        junctions[junction_name] = {"range": (start_index, i), "coordinates": {"x": None, "y": None}}
        start_index = None 
junctions
# %%
# now we can iterate through the junctions and get the coordinates
# coordinates will be labeled as 'Canvas X:' and 'Canvas Y:'
for junction_name, info in junctions.items():
    start, end = info["range"]
    for line in lines[start:end + 1]:
        if line.startswith('     Canvas X:'):
            info["coordinates"]["x"] = float(line.split(':')[1].strip())
        elif line.startswith('     Canvas Y:'):
            info["coordinates"]["y"] = float(line.split(':')[1].strip())
junctions
# %%
# now we can update the subbasin's Canvas X, Y coordinates with the downstream junction's coordinates plus a small offset
offset = 100  # small offset to avoid overlap
# lets puts the new coordinates in a key called 'updated_coordinates'
for subbasin_name, info in subbasin_ranges.items():
    if info["downstream"] in junctions:
        downstream_info = junctions[info["downstream"]]
        info["updated_coordinates"] = {
            "x": downstream_info["coordinates"]["x"] + offset,
            "y": downstream_info["coordinates"]["y"] + offset
        }
subbasin_ranges

# %%
# how many subbasins were updated?
updated_count = sum(1 for info in subbasin_ranges.values() if "updated_coordinates" in info)
print(f"Number of subbasins updated: {updated_count}")
# how many subbasins were not updated?
not_updated_count = sum(1 for info in subbasin_ranges.values() if "updated_coordinates" not in info)
print(f"Number of subbasins not updated: {not_updated_count}")
# %%
# which subbasins were not updated?
not_updated_subbasins = [name for name, info in subbasin_ranges.items() if "updated_coordinates" not in info]
print("Subbasins not updated:", not_updated_subbasins)


# %%
# write the updated subbasin information to a new text file that contains all the original information plus the updated coordinates
# make a copy of the original lines to modify
updated_lines = lines.copy()
# iterate through the subbasin ranges and update only the Canvas X and Canvas Y lines
for subbasin_name, info in subbasin_ranges.items():
    if "updated_coordinates" in info:
        start, end = info["range"]
        for i in range(start, end + 1):
            if updated_lines[i].startswith('     Canvas X:'):
                updated_lines[i] = f"     Canvas X: {info['updated_coordinates']['x']}\n"
            elif updated_lines[i].startswith('     Canvas Y:'):
                updated_lines[i] = f"     Canvas Y: {info['updated_coordinates']['y']}\n"
    else:
        print(f"Subbasin {subbasin_name} was not updated, skipping.")
        # if the subbasin was not updated, we can keep the original coordinates
        start, end = info["range"]
        for i in range(start, end + 1):
            if updated_lines[i].startswith('     Canvas X:'):
                updated_lines[i] = f"     Canvas X: {info['orig_coordinates']['x']}\n"
            elif updated_lines[i].startswith('     Canvas Y:'):
                updated_lines[i] = f"     Canvas Y: {info['orig_coordinates']['y']}\n"

# write the updated lines to a new file
with open('Updated_Ark_Tribs_Existing.basin', 'w') as file:
    for line in updated_lines:
        file.write(line)
# %%