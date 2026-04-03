import os
from basin_manager.basins import BasinFile, ObjectType

def modify_instructions(basin_file: BasinFile):

    #Read basin data
    basin_file.read()

    # Replace a junction's metadata
    new_metadata = """
    Last Modified Date: 25 February 2026
    Last Modified Time: 19:14:18
    Canvas X: 3033538.8435209105
    Canvas Y: 1.0064852669203032E7
    Downstream: Div_BAR0120_LON0460
    """
    basin_file.replace_object('J_BAR0110', new_metadata)

    # Add a new junction after an existing one
    new_diversion_metadata = """    
    Last Modified Date: 25 February 2026
    Last Modified Time: 19:28:58
    Canvas X: 3033715.8645366607
    Canvas Y: 1.006514960768106E7
    From Canvas X: 3033881.0875054537
    From Canvas Y: 1.0065204304667741E7
    Downstream: R_BAR0120
    Divert To: J_LON0460

    Diverter: Inflow-Diversion Table
    Inflow Diversion Table Name: Div_BAR0120_LON0460
    """
    basin_file.add_object(ObjectType.DIVERSION, 'Div_BAR0117_LON0460', new_diversion_metadata, 'J_BAR0110')

    new_metadata = """
    Last Modified Date: 25 February 2026
    Last Modified Time: 19:14:22
    Canvas X: 3034601.016046593
    Canvas Y: 1.006668146426432E7
    From Canvas X: 3033715.8645366607
    From Canvas Y: 1.006514960768106E7
    Downstream: J_BAR0120

    Route: Modified Puls
    Initial Variable: Combined Inflow
    Number of Reaches: 8
    Storage Outflow Table Name: R_BAR0120
    Channel Loss: None
    """

    basin_file.replace_object('R_BAR0120', new_metadata)


    new_metadata = """
    Last Modified Date: 25 February 2026
    Last Modified Time: 19:14:01
    Canvas X: 3035257.024432669
    Canvas Y: 1.0065564686057582E7
    Downstream: J_LON0460_LON0470
    """
    basin_file.replace_object('J_LON0460', new_metadata)

    new_metadata = """
    Last Modified Date: 25 February 2026
    Last Modified Time: 17:56:54
    Canvas X: 3035648.452650034
    Canvas Y: 1.0065874275044607E7
    From Canvas X: 3035763.818751491
    From Canvas Y: 1.0065794453133056E7
    Downstream: R_LON0480
    """

    basin_file.add_object(ObjectType.JUNCTION, 'J_LON0460_LON0470', new_metadata, 'J_LON0460')

    new_metadata = """
    Last Modified Date: 25 February 2026
    Last Modified Time: 17:55:26
    Canvas X: 3036958.541582994
    Canvas Y: 1.0065550814262165E7
    Downstream: J_LON0460_LON0470
    """

    basin_file.replace_object('J_LON0470', new_metadata)

    # Write changes back to file
    basin_file.write()

def main():
    # Reading and modifying a basin file
    base_path = r"T:\SW\7-Hydrology\Milestone 3\_Submittal\Archive\Working_Basins"
    basin_list = ["Existing_Conditions_002_", "Existing_Conditions_02_"]

    for basin_name in basin_list:
        input_file = os.path.join(base_path, f"{basin_name}.basin")
        basin_file = BasinFile(input_file)
        print(f"Reading and modifying {input_file}...")
        modify_instructions(basin_file)
        print(f"Finished modifying {input_file}.")

if __name__ == "__main__":
    main()