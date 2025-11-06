#Various map Declarations (mostly units/column headers and flag/colors) 
param_units_map = {
    'PRES': "dbar",
    'TEMP': "°C",
    'PSAL': "psu",
    'DOXY': "µmol/kg",
    'BBP700': "1/m",
    'CHLA': "mg/m3", 
    'PH_IN_SITU_TOTAL': " ",
    'NITRATE': "µmol/kg",
    'CDOM': "ppb",
}

position_qc_color_map = {
    '1': "#147629",  # 1
    '2': "#fdfe00",  # 2
    '3': "#fe9d0d",  # 3
    '4': "#fa0226",  # 4
    '5': "#404040",  # 5
    '8': "#7eb972",  # 8
    '9': "#808080",  # 9
}

position_system_color_map ={
    'GPS':     "#A240E8",#"#7018d3", # "#fdb540", 
    'ARGOS':   "#EC3E7B",# "#680000", #"#ffcf27",
    'IRIDIUM': "#20CFE1", #"#00603d", #"#ffe80c",
    'ORBCOMM': "#FA8C00", #"#002f64", #"#fdfe7f",
}

label_qc_color_map = {
    '1 - Good data':     "#147629",
    '2 - Probably good': "#fdfe00",
    '3 - Probably bad':  "#fe9d0d",
    '4 - Bad data':      "#fa0226",
    '5 - Value changed': "#404040",
    '8 - Interpolated':  "#7eb972",
    '9 - Missing':       "#808080",
}

param_qc_color_map = {
    'A': "#147628",  # A
    'B': "#BCDBAE",  # B
    'C': "#FEFE00",  # C
    'D': "#FE9D11",  # D
    'E': "#FDCE7A",  # E
    'F': "#FA0126",  # F
}

label_param_qc_color_map = {
    'A - 100% good data'   : "#147628",  # A       
    'B - 75-99%  good data': "#BCDBAE",  # B    
    'C - 50-75% good data' : "#FEFE00",  # C    
    'D - 25-50% good data' : "#FE9D11",  # D    
    'E - 0-25% good data'  : "#FDCE7A",  # E    
    'F - 0% good data'     : "#FA0126",  # F    
}    

data_mode_rank_map = {'D': 1, 'A': 2, 'R': 3}

"""
n Meaning
“ “  No QC performed
A N = 100%; All profile levels contain good data.
B 75% <= N < 100%
C 50% <= N < 75%
D 25% <= N < 50%
E 0% < N < 25%
F N = 0%; No profile levels have good data. 


- QC flag values of 1, 2, 5, or 8 are GOOD data
- QC flag values of 9 (missing) are NOT USED in the computation 
"""

label_data_type_color_map = {
    'Delayed Mode': "#687fd9", #"#9C3A98",  # D
    'Adjusted Mode': "#c173d1", #"#DBB6D8",  # A
    'Real Time Mode': "#f27d8f" #"#DBB6D8",  # R
}

data_type_color_map = {
    'D': "#687fd9", #"#9C3A98",  # D
    'A': "#c173d1", #"#DBB6D8",  # A
    'R': "#f27d8f" #"#DBB6D8",  # R
}