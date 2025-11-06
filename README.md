# BGC-Argo Float Data Visualization Project 
## Overview 
This Python script is designed for the bulk loading, processing, and visualization of data from multiple BGC-Argo floats. 
The main script Core_Vis_Project.py is also available as a Jupyter Notebook, and utilizes the following scripts:
- bgcargo_color_functions.py
- bgcargo_conversion_maps.py
- data_tools.py
- DMQC_Status.py
- GDAC_file_info.py
- make_map.py
- make_profile_plots.py

This code employs Plotly and Cartopy for high-quality, exportable visualizations as static images or interactive HTML.

## 💻 Project Structure and Workflow
The script executes a series of sequential steps to process and visualize data:
1) Setup & Configuration: Imports necessary libraries (netCDF4, pandas, plotly) and defines global variables, including
   - WMO IDs (active/inactive),
   - export paths (export_path), and the
   - primary analysis parameters (e.g., DOXY, CHLA, NITRATE).
2) Float Data Loading:
   Data for specified WMO IDs are loaded and organized into the central float_map dictionary.
4) Data Enrichment:
   Utility scripts bgcargo_color_functions, bgcargo_conversion_maps, and data_tools calculate and append derived fields, such as time differences (JULD_delta), data mode status (data_mode), float activity status, and color schemes used in plotting.
   Color Schemes for legends, qc flags, maps, and N_Prof colors can be modified in bgcargo_conversion_maps. 
5) Visualization Generation:
   Functions for plot generation and exports are called. Note the (relative) export_path, and export_figs variables.
   Plots available are:
   -  DMQC Status,
   -  Multi Profile plots
       - Standard
       - QC
       - Anomaly (Adjusted-Raw) 
   -   Maps
       -  all floats
       -  regionally specific
       -  single floats
   -   T-S diagrams (reference pressure for 0, 1000, 2000 dbar)
   -   GDAC file info plots
## 💾 "Float_map" Data Schema:
    The float_map is the central storage container, indexed by the WMO ID (e.g., "4903622").
   Each float ID maps to a comprehensive data dictionary (data_map).
   | Component | Content Type | Purpose| 
   |-----------|--------------|--------|
   |"wmoID_str"| str | The unique float identifier.|
   |"NPROF_df" | DataFrame | Profile-level metadata (latitude, longitude, time).|
   |"NPROF_NLEVEL_df"|DataFrame|All measured data at each depth level.|
   |"NPROF_NPARAM_df"| DataFrame| Param-level metadata | 
   |"SCI_CALIB_df"| DataFrame| SCI_CALIB metadata| 
   |"NPROF_list"| list | all profiles| 
   |"param_list"| list | list of parameters|
   |"Lat_np"| list | Latituides per profile|
   |"Lon_np"| list | Longitudes per profile|
   |"JULD_list"| list | JULIAN Days | 
   |"activity_status"| String | "Inactive", "Active", or "Overdue"| 
   |"PDM_best_map"| Dict | Highest level of DMQC for each Parameter|
   |"PDM_MAP"| Dict | indexed by param then profile |
   |"colors"| Dict | indexed by Plotly string color scheme (i.e "rainbow"), then by "hex_colors", and "rgb_colors" |
   

   ## 📊 Generated Visualizations
   The script generates multiple Plotly figures and exports them as PNG images, targeting a directory structure based on the export_path setting.
   |Plot Type|Function Export| Filename Format|
   |-----------|--------------|--------|
   |DMQC Status|DMQC.make_DMQC_STATUS_fig|[WMO_ID]_DMQC_status|
   |Profile (Multi-cycle)|prof_plots.make_PARAM_PRES_fig|[WMO_ID]_[PARAM]_multi_prof|
   |Profile Anomaly|prof_plots.make_PARAM_Anomoly_fig|[WMO_ID]_[PARAM]_multi_anomoly|
   |Profile QC|prof_plots.make_PARAM_QC_fig|[WMO_ID]_[PARAM]_qc|
   |T-S Diagram|make_T_S.make_Temp_PSAL_fig|[WMO_ID]_t_s_[DENSITY]_plot|
   |Geographical Maps|make_map.make_max_map| /Maps/max_map.png|
   | |make_map.make_gulf_caribbean_maps| /Maps/gulf_map.png, /Maps/caribbean_map.png|
   | |make_map.make_all_single_maps| /Maps/[wmoID]_map |
   | GDAC File info|make_GDAC.make_GDAC_file_info_fig| [WMO_ID]_DMQC_status.png |
